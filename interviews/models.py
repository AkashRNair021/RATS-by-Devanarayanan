from django.conf import settings
from django.db import models


class Interview(models.Model):
    class Mode(models.TextChoices):
        ONSITE = 'onsite', 'On-site'
        VIDEO = 'video', 'Video Call'
        PHONE = 'phone', 'Phone'

    class Outcome(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PASSED = 'passed', 'Passed'
        FAILED = 'failed', 'Not Selected'

    application = models.ForeignKey('applications.Application', on_delete=models.CASCADE, related_name='interviews')
    scheduled_for = models.DateTimeField()
    mode = models.CharField(max_length=10, choices=Mode.choices, default=Mode.VIDEO)
    location_or_link = models.CharField(max_length=255, blank=True, help_text="Meeting link or on-site address")
    interviewer = models.CharField(max_length=150, blank=True)
    notes = models.TextField(blank=True)
    outcome = models.CharField(max_length=10, choices=Outcome.choices, default=Outcome.PENDING)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['scheduled_for']

    def __str__(self):
        return f"Interview: {self.application.applicant} for {self.application.job}"
