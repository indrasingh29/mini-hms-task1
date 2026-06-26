from django import forms
from django.contrib.auth.models import User
from .models import AvailabilitySlot, Profile

class SignUpForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=Profile.Role.choices)
    class Meta:
        model = User
        fields = ("username", "email", "password", "role")
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            Profile.objects.create(user=user, role=self.cleaned_data["role"])
        return user

class SlotForm(forms.ModelForm):
    class Meta:
        model = AvailabilitySlot
        fields = ("starts_at", "ends_at")
        widgets = {"starts_at": forms.DateTimeInput(attrs={"type": "datetime-local"}), "ends_at": forms.DateTimeInput(attrs={"type": "datetime-local"})}
