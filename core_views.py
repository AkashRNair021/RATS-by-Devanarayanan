from django.shortcuts import render
from django.utils import timezone

from jobs.models import JobPosting


def home(request):
    """Public landing page showing open positions."""
    featured_jobs = (
        JobPosting.objects.filter(status='open')
        .order_by('-created_at')[:6]
    )
    stats = {
        'open_roles': JobPosting.objects.filter(status='open').count(),
        'total_jobs': JobPosting.objects.count(),
    }
    return render(request, 'home.html', {
        'featured_jobs': featured_jobs,
        'stats': stats,
        'now': timezone.now(),
    })
