
from celery import Celery
import os
from dotenv import load_dotenv
load_dotenv()
broker = os.getenv('CELERY_BROKER_URL','redis://localhost:6379/0')
backend = os.getenv('CELERY_RESULT_BACKEND','redis://localhost:6379/0')
celery = Celery('backend.tasks', broker=broker, backend=backend)
# Import the tasks module
from tasks import send_sms, send_email, send_webpush

@celery.task(name='send_notification_task')
def send_notification_task(methods, payload):
    results = {}
    if 'sms' in methods:
        to = methods['sms'].get('to')
        results['sms'] = send_sms(to, payload.get('body',''))
    if 'email' in methods:
        to = methods['email'].get('to')
        results['email'] = send_email(to, payload.get('title',''), payload.get('body',''))
    if 'webpush' in methods:
        sub = methods['webpush'].get('subscription')
        results['webpush'] = send_webpush(sub, payload.get('body',''))
    return results
