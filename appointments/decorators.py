from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

def role_required(role):
    def decorator(view):
        @login_required
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if not hasattr(request.user, "profile") or request.user.profile.role != role:
                messages.error(request, "You do not have access to that page.")
                return redirect("dashboard")
            return view(request, *args, **kwargs)
        return wrapped
    return decorator
