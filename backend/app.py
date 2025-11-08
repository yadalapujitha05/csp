
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os, uuid, base64, json, sqlite3
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__, static_folder='../frontend', static_url_path='/')
CORS(app)

DB = 'app.db'

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, role TEXT, language TEXT, phone TEXT, email TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS schedules (id TEXT PRIMARY KEY, user_id INTEGER, time_iso TEXT, message TEXT, sent INTEGER DEFAULT 0)''')
    conn.commit()
    conn.close()

init_db()

# Seed a sample farmer & officer if not exists
def seed_users():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username='farmer1'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, role, language, phone, email) VALUES (?,?,?,?,?)", ('farmer1','farmer','en', os.getenv('FARMER_PHONE_NUMBER','+910000000000'), os.getenv('FARMER_EMAIL','farmer@example.com')))
    c.execute("SELECT id FROM users WHERE username='officer1'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, role, language, phone, email) VALUES (?,?,?,?,?)", ('officer1','officer','en', os.getenv('OFFICER_PHONE_NUMBER','+910000000001'), os.getenv('OFFICER_EMAIL','officer@example.com')))
    conn.commit()
    conn.close()

seed_users()

# Simple in-memory doubts store (for prototype)
doubts = []

@app.route('/')
def root():
    return send_from_directory('../frontend','index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT username, role, language FROM users WHERE username=?", (username,))
    row = c.fetchone()
    conn.close()
    if row:
        token = f"token::{username}"
        return jsonify({'ok':True, 'token':token, 'user':{'username':row[0],'role':row[1],'language':row[2]}})
    return jsonify({'ok':False,'error':'unknown user'}), 401

@app.route('/api/set_language', methods=['POST'])
def set_language():
    data = request.json
    token = data.get('token')
    lang = data.get('language','en')
    username = token.split('::')[-1] if token else None
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE users SET language=? WHERE username=?", (lang, username))
    conn.commit()
    conn.close()
    return jsonify({'ok':True})

@app.route('/api/upload_history', methods=['POST'])
def upload_history():
    data = request.json
    history = data.get('history', [])
    # For compatibility, reuse previous simple suggestor logic from utils
    from utils.feed_suggester import suggest_feed_from_history
    suggestion = suggest_feed_from_history(history)
    return jsonify({'ok':True, 'suggestion': suggestion})

@app.route('/api/schedule_notification', methods=['POST'])
def schedule_notification():
    data = request.json
    token = data.get('token')
    username = token.split('::')[-1] if token else 'unknown'
    time_iso = data.get('time_iso')
    message = data.get('message','Scheduled notification')
    # find user id
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE username=?", (username,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({'ok':False,'error':'user not found'}), 400
    user_id = row[0]
    sid = str(uuid.uuid4())
    c.execute("INSERT INTO schedules (id, user_id, time_iso, message) VALUES (?,?,?,?)", (sid, user_id, time_iso, message))
    conn.commit()
    conn.close()
    return jsonify({'ok':True, 'scheduled':{'id':sid,'user':username,'time_iso':time_iso,'message':message}})

@app.route('/api/send_doubt', methods=['POST'])
def send_doubt():
    data = request.json
    token = data.get('token')
    username = token.split('::')[-1] if token else 'anonymous'
    text = data.get('text')
    voice_b64 = data.get('voice_b64')
    voice_path = None
    if voice_b64:
        filename = f"voice_{uuid.uuid4()}.wav"
        folder = os.path.join('uploads','voices')
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, filename)
        with open(path,'wb') as f:
            f.write(base64.b64decode(voice_b64))
        voice_path = path
    doubt = {'id':str(uuid.uuid4()), 'from':username, 'to_officer':'officer1', 'text':text, 'voice_path':voice_path, 'response_text':None, 'response_voice_path':None, 'created_at':datetime.utcnow().isoformat()}
    doubts.append(doubt)
    return jsonify({'ok':True, 'doubt':doubt})

@app.route('/api/list_doubts', methods=['GET'])
def list_doubts():
    return jsonify({'ok':True, 'doubts':doubts})

@app.route('/api/respond_doubt', methods=['POST'])
def respond_doubt():
    data = request.json
    doubt_id = data.get('doubt_id')
    response_text = data.get('response_text')
    response_voice_b64 = data.get('response_voice_b64')
    for d in doubts:
        if d['id'] == doubt_id:
            d['response_text'] = response_text
            if response_voice_b64:
                filename = f"resp_{uuid.uuid4()}.wav"
                folder = os.path.join('uploads','voices')
                os.makedirs(folder, exist_ok=True)
                path = os.path.join(folder, filename)
                with open(path,'wb') as f:
                    f.write(base64.b64decode(response_voice_b64))
                d['response_voice_path'] = path
            return jsonify({'ok':True,'doubt':d})
    return jsonify({'ok':False,'error':'not found'}), 404

@app.route('/api/analyze_water', methods=['POST'])
def analyze_water():
    data = request.json
    report = data.get('report',{})
    from utils.water_report_analyzer import analyze_water_report
    analysis = analyze_water_report(report)
    return jsonify({'ok':True, 'analysis':analysis})

# Endpoint to trigger scheduler check (can be invoked manually)
@app.route('/api/check_schedules', methods=['POST'])
def check_schedules_route():
    from celery_worker import send_notification_task
    # find due schedules
    now = datetime.utcnow().isoformat()
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT s.id, u.phone, u.email, s.message FROM schedules s JOIN users u ON s.user_id = u.id WHERE s.time_iso <= ? AND s.sent = 0", (now,))
    rows = c.fetchall()
    results = []
    for row in rows:
        sid, phone, email, message = row
        methods = {}
        if phone:
            methods['sms'] = {'to': phone}
        if email:
            methods['email'] = {'to': email}
        payload = {'title':'Scheduled Notification', 'body': message}
        # enqueue Celery task
        task = send_notification_task.delay(methods, payload)
        results.append({'schedule_id': sid, 'task_id': task.id})
        # mark as sent (optimistic)
        c.execute("UPDATE schedules SET sent = 1 WHERE id=?", (sid,))
    conn.commit()
    conn.close()
    return jsonify({'ok':True, 'enqueued':results})

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
