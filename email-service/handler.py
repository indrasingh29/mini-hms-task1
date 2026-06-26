import json
import os
import smtplib
from email.message import EmailMessage

WELCOME = "Welcome to Mini HMS, {name}! Your account is ready."
CONFIRMATION = "Appointment confirmed: {patient} with Dr. {doctor} at {starts_at}."

def response(status_code, body):
    return {"statusCode": status_code, "headers": {"Content-Type": "application/json"}, "body": json.dumps(body)}

def send_email(event, context):
    """HTTP handler: validates trigger, renders the message and delivers it over SMTP."""
    headers = {key.lower(): value for key, value in (event.get("headers") or {}).items()}
    if headers.get("x-hms-secret") != os.getenv("HMS_SHARED_SECRET", "change-this-local-secret"):
        return response(401, {"error": "Unauthorized"})
    try:
        payload = json.loads(event.get("body") or "{}")
        trigger, recipient, data = payload["trigger"], payload["recipient"], payload.get("context", {})
    except (KeyError, json.JSONDecodeError):
        return response(400, {"error": "Expected trigger, recipient and context"})
    if trigger == "SIGNUP_WELCOME":
        subject, text = "Welcome to Mini HMS", WELCOME.format(name=data.get("name", "there"))
    elif trigger == "BOOKING_CONFIRMATION":
        subject, text = "Your Mini HMS appointment", CONFIRMATION.format(patient=data.get("patient", "Patient"), doctor=data.get("doctor", "Doctor"), starts_at=data.get("starts_at", "scheduled time"))
    else:
        return response(400, {"error": "Unsupported trigger"})
    message = EmailMessage(); message["Subject"] = subject; message["From"] = os.getenv("SMTP_FROM"); message["To"] = recipient; message.set_content(text)
    try:
        with smtplib.SMTP(os.getenv("SMTP_HOST", "smtp.gmail.com"), int(os.getenv("SMTP_PORT", "587"))) as smtp:
            smtp.starttls(); smtp.login(os.environ["SMTP_USERNAME"], os.environ["SMTP_PASSWORD"]); smtp.send_message(message)
    except (OSError, smtplib.SMTPException, KeyError) as exc:
        return response(502, {"error": "SMTP delivery failed", "detail": str(exc)})
    return response(200, {"status": "sent", "trigger": trigger, "recipient": recipient})
