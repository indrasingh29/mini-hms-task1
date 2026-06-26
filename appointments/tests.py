from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import AvailabilitySlot, Profile

class BookingTests(TestCase):
    def setUp(self):
        self.doctor = User.objects.create_user("doctor", password="safe-password")
        Profile.objects.create(user=self.doctor, role=Profile.Role.DOCTOR)
        self.patient = User.objects.create_user("patient", password="safe-password")
        Profile.objects.create(user=self.patient, role=Profile.Role.PATIENT)
        now = timezone.now() + timedelta(days=1)
        self.slot = AvailabilitySlot.objects.create(doctor=self.doctor, starts_at=now, ends_at=now + timedelta(minutes=30))

    def test_patient_booking_blocks_slot(self):
        self.client.login(username="patient", password="safe-password")
        response = self.client.post(reverse("book_slot", args=[self.slot.id]))
        self.assertRedirects(response, reverse("patient_dashboard"))
        self.slot.refresh_from_db()
        self.assertTrue(self.slot.is_booked)
        self.assertTrue(hasattr(self.slot, "booking"))

    def test_patient_cannot_open_doctor_dashboard(self):
        self.client.login(username="patient", password="safe-password")
        response = self.client.get(reverse("doctor_dashboard"))
        self.assertRedirects(response, reverse("dashboard"), fetch_redirect_response=False)
