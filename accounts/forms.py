from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from .models import User, ApplicantProfile


class StyledFormMixin:
    """Adds the Bootstrap + glossy-theme CSS class to every visible field."""

    def style_fields(self):
        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            base = 'form-select' if isinstance(field.widget, forms.Select) else 'form-control'
            field.widget.attrs['class'] = (existing + ' ' + base).strip()


class RegisterForm(StyledFormMixin, UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)


    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = User.Role.APPLICANT
        if commit:
            user.save()
            if user.is_applicant:
                ApplicantProfile.objects.get_or_create(user=user)
        return user


class StyledAuthenticationForm(StyledFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class ProfileForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone', 'headline', 'location')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class ApplicantProfileForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = ApplicantProfile
        fields = ('bio', 'skills', 'linkedin_url', 'portfolio_url', 'resume')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()
        self.fields['bio'].widget.attrs['rows'] = 4
