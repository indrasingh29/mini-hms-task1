from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db import IntegrityError, transaction
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.conf import settings
from .decorators import role_required
from .forms import SignUpForm, SlotForm
from .models import AvailabilitySlot, Booking, Profile
from .services import create_calendar_events, send_email

def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            send_email("SIGNUP_WELCOME", user.email, {"name": user.username})
            return redirect("dashboard")
    else: form = SignUpForm()
    return render(request, "appointments/signup.html", {"form": form})

class HMSLoginView(LoginView):
    template_name = "appointments/login.html"

@login_required
def dashboard(request):
    return redirect("doctor_dashboard" if request.user.profile.role == Profile.Role.DOCTOR else "patient_dashboard")

@login_required
def connect_google_calendar(request):
    """Starts per-user OAuth2 consent; credentials are collected in the callback."""
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_secrets_file(settings.GOOGLE_CLIENT_SECRETS_FILE,
        scopes=["https://www.googleapis.com/auth/calendar.events"], redirect_uri=settings.GOOGLE_OAUTH_REDIRECT_URI)
    authorization_url, state = flow.authorization_url(access_type="offline", include_granted_scopes="true", prompt="consent")
    request.session["google_oauth_state"] = state
    return redirect(authorization_url)

@login_required
def google_calendar_callback(request):
    from google_auth_oauthlib.flow import Flow
    state = request.session.pop("google_oauth_state", None)
    if not state:
        return HttpResponseBadRequest("Missing OAuth state.")
    flow = Flow.from_client_secrets_file(settings.GOOGLE_CLIENT_SECRETS_FILE,
        scopes=["https://www.googleapis.com/auth/calendar.events"], state=state, redirect_uri=settings.GOOGLE_OAUTH_REDIRECT_URI)
    flow.fetch_token(authorization_response=request.build_absolute_uri())
    credentials = flow.credentials
    request.user.profile.google_refresh_token = credentials.refresh_token or request.user.profile.google_refresh_token
    request.user.profile.google_credentials_json = credentials.to_json()
    request.user.profile.save(update_fields=["google_refresh_token", "google_credentials_json"])
    messages.success(request, "Google Calendar connected.")
    return redirect("dashboard")

@role_required(Profile.Role.DOCTOR)
def doctor_dashboard(request):
    slots = request.user.availability_slots.select_related("booking__patient").filter(starts_at__gt=timezone.now())
    return render(request, "appointments/doctor_dashboard.html", {"slots": slots, "form": SlotForm()})

@role_required(Profile.Role.DOCTOR)
def create_slot(request):
    if request.method != "POST": return HttpResponseBadRequest("POST required")
    form = SlotForm(request.POST)
    if form.is_valid():
        slot = form.save(commit=False); slot.doctor = request.user
        try:
            slot.full_clean(); slot.save(); messages.success(request, "Availability slot created.")
        except Exception as exc:
            messages.error(request, f"Could not create slot: {exc}")
    else: messages.error(request, "Invalid slot details.")
    return redirect("doctor_dashboard")

@role_required(Profile.Role.DOCTOR)
def delete_slot(request, slot_id):
    if request.method == "POST":
        slot = get_object_or_404(AvailabilitySlot, id=slot_id, doctor=request.user, is_booked=False)
        slot.delete(); messages.success(request, "Slot removed.")
    return redirect("doctor_dashboard")

@role_required(Profile.Role.DOCTOR)
def edit_slot(request, slot_id):
    slot = get_object_or_404(AvailabilitySlot, id=slot_id, doctor=request.user, is_booked=False)
    if request.method == "POST":
        form = SlotForm(request.POST, instance=slot)
        if form.is_valid():
            try:
                edited = form.save(commit=False)
                edited.full_clean(); edited.save()
                messages.success(request, "Availability slot updated.")
                return redirect("doctor_dashboard")
            except Exception as exc:
                messages.error(request, f"Could not update slot: {exc}")
    else:
        form = SlotForm(instance=slot)
    return render(request, "appointments/edit_slot.html", {"form": form, "slot": slot})

@role_required(Profile.Role.PATIENT)
def patient_dashboard(request):
    slots = AvailabilitySlot.objects.select_related("doctor").filter(starts_at__gt=timezone.now(), is_booked=False)
    return render(request, "appointments/patient_dashboard.html", {"slots": slots})

@role_required(Profile.Role.PATIENT)
def book_slot(request, slot_id):
    if request.method != "POST": return HttpResponseBadRequest("POST required")
    try:
        with transaction.atomic():
            # PostgreSQL locks this row until the transaction commits: only one patient can win.
            slot = AvailabilitySlot.objects.select_for_update().select_related("doctor").get(id=slot_id)
            if slot.is_booked or slot.starts_at <= timezone.now():
                messages.error(request, "Sorry, this slot was just taken or expired.")
                return redirect("patient_dashboard")
            slot.is_booked = True; slot.save(update_fields=["is_booked"])
            booking = Booking.objects.create(slot=slot, patient=request.user)
        # External API calls occur after DB commit, so a slow provider doesn't hold a database lock.
        try:
            create_calendar_events(booking)
        except Exception:
            # The appointment is already durable; calendar delivery can be retried without double-booking.
            messages.warning(request, "Appointment confirmed, but Calendar sync needs retry.")
        send_email("BOOKING_CONFIRMATION", request.user.email, {"patient": request.user.username, "doctor": slot.doctor.username, "starts_at": slot.starts_at.isoformat()})
        send_email("BOOKING_CONFIRMATION", slot.doctor.email, {"patient": request.user.username, "doctor": slot.doctor.username, "starts_at": slot.starts_at.isoformat()})
        messages.success(request, "Appointment confirmed.")
    except AvailabilitySlot.DoesNotExist:
        messages.error(request, "Slot not found.")
    return redirect("patient_dashboard")
