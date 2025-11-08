
import os
from twilio.rest import Client as TwilioClient
import smtplib
from email.message import EmailMessage
from pywebpush import webpush, WebPushException
from dotenv import load_dotenv
load_dotenv()

# Celery will import this module to perform sends
def send_sms(to_number, body):
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    from_num = os.getenv('TWILIO_FROM_NUMBER')
    if account_sid and auth_token and from_num:
        client = TwilioClient(account_sid, auth_token)
        msg = client.messages.create(body=body, from_=from_num, to=to_number)
        return {'status':'sent', 'provider':'twilio', 'sid': msg.sid}
    return {'status':'failed', 'reason':'missing_twilio_env'}

def send_email(to_email, subject, body):
    smtp_host = os.getenv('SMTP_HOST')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))
    smtp_user = os.getenv('SMTP_USER')
    smtp_pass = os.getenv('SMTP_PASS')
    if smtp_host and smtp_user:
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = smtp_user
        msg['To'] = to_email
        msg.set_content(body)
        try:
            with smtplib.SMTP(smtp_host, smtp_port) as s:
                s.starttls()
                s.login(smtp_user, smtp_pass)
                s.send_message(msg)
            return {'status':'sent','provider':'smtp'}
        except Exception as e:
            return {'status':'failed','reason':str(e)}
    return {'status':'failed','reason':'missing_smtp_env'}

def send_webpush(subscription_info, payload):
    # subscription_info should be a dict containing endpoint, keys{p256dh/auth}
    vapid_private = os.getenv('VAPID_PRIVATE_KEY')
    vapid_public = os.getenv('VAPID_PUBLIC_KEY')
    vapid_claims = {"sub": os.getenv('VAPID_SUB') or "mailto:admin@example.com"}
    try:
        webpush(
            subscription_info=subscription_info,
            data=payload,
            vapid_private_key=vapid_private,
            vapid_claims=vapid_claims
        )
        return {'status':'sent','provider':'webpush'}
    except WebPushException as ex:
        return {'status':'failed','reason':str(ex)}
