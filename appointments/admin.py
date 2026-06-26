from django.contrib import admin
from .models import Profile, AvailabilitySlot, Booking
admin.site.register([Profile, AvailabilitySlot, Booking])
