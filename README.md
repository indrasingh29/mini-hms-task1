# Mini Hospital Management System

## Setup and Run

Prerequisites: Python 3.11+, Node.js 18+, npm, and PostgreSQL 15+.

1. Create a database: `createdb hms_db`.
2. Copy `.env.example` to `.env` and set `DATABASE_URL` and a unique `EMAIL_SERVICE_SHARED_SECRET`. For an instant no-PostgreSQL demo only, set `USE_SQLITE=True`.
3. Create and activate a virtual environment, then install dependencies: `python -m venv .venv`, `.venv\\Scripts\\activate`, `pip install -r requirements.txt`.
4. Apply schema and start Django: `python manage.py migrate` then `python manage.py runserver`.
5. In a second terminal: `cd email-service`, `npm install`, copy `.env.example` to `.env` and fill Gmail SMTP credentials (Gmail App Password), then run `npx serverless offline`.
6. Browse `http://127.0.0.1:8000`. Create a Doctor account, add a future slot, create a Patient account in an incognito window, and book the slot.

For the required screen recording, follow [`docs/VIDEO_DEMO_SCRIPT.md`](docs/VIDEO_DEMO_SCRIPT.md).

### Google Calendar local setup

Create an OAuth Web client in Google Cloud, enable the Google Calendar API, add `http://127.0.0.1:8000/calendar/oauth/callback/` as an authorised redirect URI, and save the client JSON as `client_secret.json` (never commit it). Each user clicks **Connect Google Calendar** once; the OAuth callback stores their credentials on `Profile`. The booking service refreshes those credentials and creates an event in both primary calendars.

## System Architecture

The `hms/` Django project contains the UI, session authentication and PostgreSQL persistence. `Profile` extends Django `User` with a `DOCTOR` or `PATIENT` role. `AvailabilitySlot` belongs to one doctor, and `Booking` has a one-to-one relationship with a slot, which makes the data model state explicit and protects booking history.

Every role-specific endpoint uses `role_required`; a patient cannot create or delete a doctor's slots, and availability queries never reveal booked/past slots. Passwords use Django's secure password hashing.

At signup and after a confirmed booking, Django makes a short HTTP POST to the independent `email-service/` endpoint, authenticated with a shared local secret. The serverless handler only accepts the two required trigger names and sends SMTP mail. The Calendar integration is isolated in `appointments/services.py`: it refreshes each user's OAuth2 credential and creates an event in both calendars only after the database transaction commits.

## The Design Decision

**Problem: preventing two patients from booking one slot at the same time.** I considered (1) an optimistic approach: attempt a `Booking` insert protected by the one-to-one constraint and catch an `IntegrityError`; and (2) a pessimistic approach: lock the selected availability row with PostgreSQL `SELECT ... FOR UPDATE`, re-check it, then mark it booked and create the booking in one atomic transaction.

I chose pessimistic row locking. The system already needs to update `is_booked`, and this approach makes the winner/loser outcome easy to reason about: a second request waits, sees `is_booked=True`, and gets a clear unavailable response. It also avoids treating an expected double-click or race as an exception-driven business flow. The lock is held only for local database writes; Google Calendar and SMTP calls happen after commit, so slow external services never hold database locks.

## Limitations

For production I would encrypt OAuth refresh tokens at rest, add a durable job queue/outbox with retry for calendar and email failures, use structured logging/monitoring, rate limiting, CSRF/security hardening, and proper secrets management. Calendar creation is currently best-effort after confirmation: a provider outage can leave a confirmed appointment without events. I would fix that first through a transactional outbox and idempotent background workers. The app intentionally keeps a compact UI and does not support cancellations, timezone selection, or email templates.
