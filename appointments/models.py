from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class Profile(models.Model):
    class Role(models.TextChoices):
        DOCTOR = "DOCTOR", "Doctor"
        PATIENT = "PATIENT", "Patient"
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=Role.choices)
    google_refresh_token = models.TextField(blank=True)
    # Full OAuth credential payload includes client metadata required to refresh a token.
    # Encrypt this field with an application-managed key before any real deployment.
    google_credentials_json = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"

class AvailabilitySlot(models.Model):
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="availability_slots")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    is_booked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["doctor", "starts_at", "ends_at"], name="unique_doctor_slot")]
        ordering = ["starts_at"]

    def clean(self):
        if self.starts_at >= self.ends_at:
            raise ValidationError("End time must be after start time.")
        if self.starts_at <= timezone.now():
            raise ValidationError("Availability must be in the future.")

class Booking(models.Model):
    slot = models.OneToOneField(AvailabilitySlot, on_delete=models.PROTECT, related_name="booking")
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookings")
    created_at = models.DateTimeField(auto_now_add=True)
    doctor_calendar_event_id = models.CharField(max_length=255, blank=True)
    patient_calendar_event_id = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]
