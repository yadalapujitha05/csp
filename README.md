# AquaFeedAdvisor - Prototype Project
This prototype implements the features you requested:
1. Scheduled notifications (SMS placeholders) to farmers at scheduled times.
2. Bilingual website (English & Telugu) with language selection.
3. Feed suggestions based on previous feed history.
4. Two login types: Farmer and Officer. Doubts can be sent as text or voice; officers reply with text/voice.
5. Suggestions to avoid overfeeding/underfeeding.
6. Voice option for communication (record & playback in browser).
7. Water report upload + analyzer that returns water quality status, recommended feed type, and safe feed quantity.

**What you get**
- `backend/` Flask server with endpoints.
- `frontend/` simple HTML + JS UI (no build tools).
- `utils/` feed suggestion and water analyzer.
- `db_schema.sql` for a simple SQLite schema.
- `sample_data/` example CSVs.
- `run_dev.sh` script to run the backend locally.
- This zip file.

**Notes**
- SMS/voice sending is implemented as placeholders using Twilio-style code. To enable real SMS/voice, set environment variables (see backend/README_BACKEND.md).
- This is a working prototype. For production, add authentication hardening, secure file storage, background job scheduler (e.g., Celery), deployment settings, SSL, and real SMS/telephony accounts.

## Quick start (development)
1. Install python 3.10+ and pip.
2. `cd backend` then `pip install -r requirements.txt`
3. `export FLASK_APP=app.py` and `export FLASK_ENV=development` (on Windows use set)
4. `python app.py`
5. Open `frontend/index.html` in your browser.



## Scheduler & real SMS sending
This updated prototype includes a simple background scheduler (APScheduler) that checks stored schedules
every 30 seconds and attempts to deliver notifications. For real SMS delivery configure these environment variables:

- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `TWILIO_FROM_NUMBER`
- `FARMER_PHONE_NUMBER` (prototype uses single env var for farmer destination)

If Twilio credentials are not set, notifications are simulated and written to `backend/uploads/sent_notifications.log`.


## Docker & docker-compose (backend + redis + worker)
A docker-compose is provided. To build and run:
1. Copy `.env.example` to `.env` and fill values (Twilio, SMTP, VAPID keys).
2. Run `docker-compose up --build`
3. This starts:
   - Redis on port 6379
   - Backend Flask app on port 5000
   - Worker running Celery to process notification tasks

## Notification methods
- SMS via Twilio (requires TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER)
- Email via SMTP (requires SMTP_HOST, SMTP_USER, SMTP_PASS)
- Web Push via pywebpush (requires VAPID keys and subscription data from client)
