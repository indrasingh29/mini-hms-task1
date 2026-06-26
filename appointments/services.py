import logging
import json
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

def send_email(trigger, recipient, context):
    """Best-effort notification. A mail outage never rolls back a confirmed appointment."""
    try:
        response = requests.post(settings.EMAIL_SERVICE_URL, json={"trigger": trigger, "recipient": recipient, "context": context},
                                 headers={"X-HMS-Secret": settings.EMAIL_SERVICE_SHARED_SECRET}, timeout=5)
        response.raise_for_status()
    except requests.RequestException as exc:
        logger.warning("Email service request failed: %s", exc)

def create_calendar_events(booking):
    """Creates events when OAuth credentials are configured; safe no-op during local demo setup."""
    doctor, patient, slot = booking.slot.doctor, booking.patient, booking.slot
    if not doctor.profile.google_credentials_json or not patient.profile.google_credentials_json:
        logger.info("Skipping calendar events: one or both users have not connected Google Calendar.")
        return
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    for user, title, field in ((patient, f"Appointment with Dr. {doctor.get_full_name() or doctor.username}", "patient_calendar_event_id"),
                               (doctor, f"Appointment with {patient.get_full_name() or patient.username}", "doctor_calendar_event_id")):
        creds = Credentials.from_authorized_user_info(json.loads(user.profile.google_credentials_json))
        creds.refresh(Request())
        event = build("calendar", "v3", credentials=creds).events().insert(calendarId="primary", body={"summary": title,
            "start": {"dateTime": slot.starts_at.isoformat()}, "end": {"dateTime": slot.ends_at.isoformat()}}).execute()
        setattr(booking, field, event["id"])
    booking.save(update_fields=["doctor_calendar_event_id", "patient_calendar_event_id"])
