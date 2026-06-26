# Generated manually for the assignment's initial schema.
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="Profile", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("role", models.CharField(choices=[("DOCTOR", "Doctor"), ("PATIENT", "Patient")], max_length=10)),
            ("google_refresh_token", models.TextField(blank=True)),
            ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="profile", to=settings.AUTH_USER_MODEL)),
        ]),
        migrations.CreateModel(name="AvailabilitySlot", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("starts_at", models.DateTimeField()), ("ends_at", models.DateTimeField()),
            ("is_booked", models.BooleanField(default=False)), ("created_at", models.DateTimeField(auto_now_add=True)),
            ("doctor", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="availability_slots", to=settings.AUTH_USER_MODEL)),
        ], options={"ordering": ["starts_at"]}),
        migrations.CreateModel(name="Booking", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("doctor_calendar_event_id", models.CharField(blank=True, max_length=255)),
            ("patient_calendar_event_id", models.CharField(blank=True, max_length=255)),
            ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="bookings", to=settings.AUTH_USER_MODEL)),
            ("slot", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="booking", to="appointments.availabilityslot")),
        ], options={"ordering": ["-created_at"]}),
        migrations.AddConstraint(model_name="availabilityslot", constraint=models.UniqueConstraint(fields=("doctor", "starts_at", "ends_at"), name="unique_doctor_slot")),
    ]
