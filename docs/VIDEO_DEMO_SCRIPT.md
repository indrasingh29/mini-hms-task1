# 10-minute demo script

1. Show the public GitHub repository and README headings (30 seconds).
2. Start PostgreSQL/Django and `npx serverless offline` in separate terminals (30 seconds).
3. As Doctor: sign up, connect Google Calendar, create a future availability slot, then edit it (2 minutes).
4. In an incognito window as Patient: sign up, connect Google Calendar, view the doctor and book the slot (2 minutes).
5. Show the slot is marked booked on the doctor dashboard. Log in as another patient and show it is no longer selectable (1 minute).
6. Show both Google Calendars contain the event, then show SMTP inboxes for `SIGNUP_WELCOME` and `BOOKING_CONFIRMATION` (2 minutes).
7. Show `email-service/serverless.yml`, `appointments/views.py` booking transaction and `README.md` design decision (2 minutes).

Before recording, use real Google OAuth and Gmail App Password credentials and verify that the Google Drive share setting is **Anyone with the link can view**.
