from django.conf import settings
from django.db import models
from django.urls import reverse


def resume_upload_path(instance, filename):
    return f"resumes/{instance.applicant_id}/{instance.job_id}/{filename}"


class Application(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = 'submitted', 'Submitted'
        SHORTLISTED = 'shortlisted', 'Shortlisted'
        INTERVIEW = 'interview', 'Interview Scheduled'
        OFFERED = 'offered', 'Offered'
        REJECTED = 'rejected', 'Rejected'
        WITHDRAWN = 'withdrawn', 'Withdrawn'

    job = models.ForeignKey('jobs.JobPosting', on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to=resume_upload_path)
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-applied_at']
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f"{self.applicant} → {self.job}"

    def get_absolute_url(self):
        return reverse('applications:detail', args=[self.pk])

    STATUS_COLORS = {
        'submitted': 'info',
        'shortlisted': 'violet',
        'interview': 'warning',
        'offered': 'success',
        'rejected': 'danger',
        'withdrawn': 'muted',
    }

    @property
    def status_color(self):
        return self.STATUS_COLORS.get(self.status, 'muted')

    STATUS_PROGRESS = {
        'submitted': 20,
        'shortlisted': 45,
        'interview': 70,
        'offered': 100,
        'rejected': 100,
        'withdrawn': 100,
    }

    @property
    def progress_percent(self):
        return self.STATUS_PROGRESS.get(self.status, 10)


class StatusHistory(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='history')
    status = models.CharField(max_length=20, choices=Application.Status.choices)
    note = models.CharField(max_length=255, blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-changed_at']
        verbose_name_plural = 'Status histories'

    def __str__(self):
        return f"{self.application} → {self.status}"
