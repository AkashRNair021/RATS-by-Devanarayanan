from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError


class User(AbstractUser):
    """Custom user with a role that drives access control across RATS."""

    class Role(models.TextChoices):
        HR = 'hr', 'HR / Recruiter'
        APPLICANT = 'applicant', 'Applicant'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.APPLICANT)
    phone = models.CharField(max_length=20, blank=True)
    headline = models.CharField(max_length=150, blank=True, help_text="e.g. Senior Backend Engineer")
    location = models.CharField(max_length=120, blank=True)
    avatar_initials_color = models.CharField(max_length=7, default='#8e2de2')
    date_joined_display = models.DateTimeField(auto_now_add=True, null=True)

    def clean(self):
        """Enforce the single‑HR invariant.
        Raises ValidationError if another HR user exists.
        """
        super().clean()
        if self.role == self.Role.HR:
            existing = User.objects.exclude(pk=self.pk).filter(role=self.Role.HR)
            if existing.exists():
                raise ValidationError('Only one HR user is allowed.')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_hr(self):
        return self.role == self.Role.HR

    @property
    def is_applicant(self):
        return self.role == self.Role.APPLICANT

    def initials(self):
        first = self.first_name[:1] if self.first_name else self.username[:1]
        last = self.last_name[:1] if self.last_name else ''
        return (first + last).upper()

    def __str__(self):
        return self.get_full_name() or self.username


class ApplicantProfile(models.Model):
    """Extended profile info for applicants (resume kept on the Application itself)."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='applicant_profile')
    bio = models.TextField(blank=True)
    education = models.CharField(max_length=120, blank=True, help_text="e.g. B.Tech Computer Science")
    experience_years = models.PositiveSmallIntegerField(default=0, help_text="Total years of professional experience")
    skills = models.CharField(max_length=400, blank=True, help_text="Comma-separated, e.g. Python, Django, SQL")
    skill_set = models.ManyToManyField('jobs.Skill', blank=True, related_name='applicants')
    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    resume = models.FileField(upload_to='profile_resumes/', blank=True, null=True)

    def skill_list(self):
        return [s.strip() for s in self.skills.split(',') if s.strip()]

    def __str__(self):
        return f"Profile: {self.user}"
