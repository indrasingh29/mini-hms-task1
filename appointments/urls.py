from django.contrib.auth.views import LogoutView
from django.urls import path
from .views import *

urlpatterns = [
 path("", dashboard, name="dashboard"), path("signup/", signup, name="signup"), path("login/", HMSLoginView.as_view(), name="login"), path("logout/", LogoutView.as_view(next_page="login"), name="logout"),
 path("doctor/", doctor_dashboard, name="doctor_dashboard"), path("doctor/slots/", create_slot, name="create_slot"), path("doctor/slots/<int:slot_id>/edit/", edit_slot, name="edit_slot"), path("doctor/slots/<int:slot_id>/delete/", delete_slot, name="delete_slot"),
 path("patient/", patient_dashboard, name="patient_dashboard"), path("patient/slots/<int:slot_id>/book/", book_slot, name="book_slot"),
 path("calendar/connect/", connect_google_calendar, name="connect_google_calendar"), path("calendar/oauth/callback/", google_calendar_callback, name="google_calendar_callback"),
]
