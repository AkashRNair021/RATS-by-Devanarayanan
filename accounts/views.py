from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect, get_object_or_404

from .forms import RegisterForm, StyledAuthenticationForm, ProfileForm, ApplicantProfileForm
from .models import ApplicantProfile


class StyledLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = StyledAuthenticationForm
    redirect_authenticated_user = True


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:redirect')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome aboard, {user.first_name}! Your account is ready.")
            return redirect('dashboard:redirect')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You've been signed out. See you soon.")
    return redirect('home')


@login_required
def profile_view(request):
    user = request.user
    profile_form = None
    applicant_profile = None

    if request.method == 'POST':
        user_form = ProfileForm(request.POST, instance=user)
        if user.is_applicant:
            applicant_profile, _ = ApplicantProfile.objects.get_or_create(user=user)
            profile_form = ApplicantProfileForm(request.POST, request.FILES, instance=applicant_profile)
            valid = user_form.is_valid() and profile_form.is_valid()
        else:
            valid = user_form.is_valid()

        if valid:
            user_form.save()
            if profile_form:
                profile_form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('accounts:profile')
    else:
        user_form = ProfileForm(instance=user)
        if user.is_applicant:
            applicant_profile, _ = ApplicantProfile.objects.get_or_create(user=user)
            profile_form = ApplicantProfileForm(instance=applicant_profile)

    return render(request, 'accounts/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })
