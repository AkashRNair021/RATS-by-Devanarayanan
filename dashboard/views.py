import json
from collections import Counter

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils import timezone

from accounts.decorators import hr_required, applicant_required
from applications.models import Application
from interviews.models import Interview
from jobs.models import JobPosting


@login_required
def redirect_by_role(request):
    if request.user.is_hr:
        return redirect('dashboard:hr')
    return redirect('dashboard:applicant')


@hr_required
def hr_dashboard(request):
    jobs = JobPosting.objects.filter(created_by=request.user)
    applications = Application.objects.filter(job__created_by=request.user)

    status_counts = Counter(applications.values_list('status', flat=True))
    status_labels = [label for _, label in Application.Status.choices]
    status_keys = [key for key, _ in Application.Status.choices]
    status_data = [status_counts.get(key, 0) for key in status_keys]

    jobs_with_counts = (
        jobs.prefetch_related('applications')
        .order_by('-created_at')[:8]
    )
    job_labels = [j.title for j in jobs_with_counts]
    job_data = [j.applicant_count for j in jobs_with_counts]

    upcoming_interviews = Interview.objects.filter(
        application__job__created_by=request.user,
        scheduled_for__gte=timezone.now(),
        outcome=Interview.Outcome.PENDING,
    ).select_related('application', 'application__job')[:5]

    context = {
        'total_jobs': jobs.count(),
        'open_jobs': jobs.filter(status=JobPosting.Status.OPEN).count(),
        'total_applications': applications.count(),
        'shortlisted': applications.filter(status=Application.Status.SHORTLISTED).count(),
        'upcoming_interviews': upcoming_interviews,
        'recent_applications': applications.select_related('applicant', 'job')[:6],
        'status_chart': json.dumps({'labels': status_labels, 'data': status_data}),
        'job_chart': json.dumps({'labels': job_labels, 'data': job_data}),
    }
    return render(request, 'dashboard/hr_dashboard.html', context)


@applicant_required
def applicant_dashboard(request):
    applications = Application.objects.filter(applicant=request.user).select_related('job')
    status_counts = Counter(applications.values_list('status', flat=True))
    status_labels = [label for _, label in Application.Status.choices]
    status_keys = [key for key, _ in Application.Status.choices]
    status_data = [status_counts.get(key, 0) for key in status_keys]

    upcoming_interviews = Interview.objects.filter(
        application__applicant=request.user,
        scheduled_for__gte=timezone.now(),
    ).select_related('application__job')[:5]

    recommended_jobs = JobPosting.objects.filter(status=JobPosting.Status.OPEN).exclude(
        applications__applicant=request.user
    )[:4]

    context = {
        'applications': applications[:6],
        'total_applications': applications.count(),
        'active_applications': applications.exclude(
            status__in=[Application.Status.REJECTED, Application.Status.WITHDRAWN]
        ).count(),
        'upcoming_interviews': upcoming_interviews,
        'recommended_jobs': recommended_jobs,
        'status_chart': json.dumps({'labels': status_labels, 'data': status_data}),
    }
    return render(request, 'dashboard/applicant_dashboard.html', context)
