from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def hr_required(view_func):
    """Only HR/recruiter accounts may access the wrapped view."""

    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not (request.user.is_hr and request.user.is_staff):
            messages.error(request, "That area is reserved for HR accounts.")
            return redirect('dashboard:redirect')
        return view_func(request, *args, **kwargs)

    return _wrapped


def applicant_required(view_func):
    """Only applicant accounts may access the wrapped view."""

    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_applicant:
            messages.error(request, "That area is reserved for applicant accounts.")
            return redirect('dashboard:redirect')
        return view_func(request, *args, **kwargs)

    return _wrapped
