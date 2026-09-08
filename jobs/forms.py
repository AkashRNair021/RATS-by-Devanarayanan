from django import forms

from .models import JobPosting


class JobPostingForm(forms.ModelForm):
    class Meta:
        model = JobPosting
        fields = (
            'title', 'department', 'location', 'employment_type', 'description',
            'requirements', 'salary_min', 'salary_max', 'vacancies', 'status', 'closing_date',
        )
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'requirements': forms.Textarea(attrs={'rows': 5, 'placeholder': 'One requirement per line, e.g.\n3+ years Python\nExperience with Django\nStrong SQL fundamentals'}),
            'closing_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            base = 'form-select' if isinstance(field.widget, forms.Select) else 'form-control'
            field.widget.attrs['class'] = base
