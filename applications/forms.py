from django import forms
from django.conf import settings

from .models import Application


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ('resume', 'cover_letter')
        widgets = {
            'cover_letter': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': 'Tell us why you are a great fit for this role...',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['resume'].widget.attrs['class'] = 'form-control'
        self.fields['cover_letter'].widget.attrs['class'] = 'form-control'
        self.fields['resume'].help_text = f"PDF or Word document, max {settings.MAX_RESUME_SIZE_MB}MB."

    def clean_resume(self):
        resume = self.cleaned_data['resume']
        max_bytes = settings.MAX_RESUME_SIZE_MB * 1024 * 1024
        if resume.size > max_bytes:
            raise forms.ValidationError(f"File too large. Keep it under {settings.MAX_RESUME_SIZE_MB}MB.")
        allowed_ext = ('.pdf', '.doc', '.docx')
        if not resume.name.lower().endswith(allowed_ext):
            raise forms.ValidationError("Please upload a PDF or Word document.")
        return resume


class StatusUpdateForm(forms.ModelForm):
    note = forms.CharField(
        required=False, max_length=255,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional note for this update'})
    )

    class Meta:
        model = Application
        fields = ('status',)
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
