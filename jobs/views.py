from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import hr_required
from applications.models import Application
from .forms import JobPostingForm
from .models import JobPosting


def job_list(request):
    jobs = JobPosting.objects.filter(status=JobPosting.Status.OPEN)

    query = request.GET.get('q', '').strip()
    department = request.GET.get('department', '').strip()
    location = request.GET.get('location', '').strip()

    if query:
        jobs = jobs.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if department:
        jobs = jobs.filter(department__iexact=department)
    if location:
        jobs = jobs.filter(location__icontains=location)

    departments = (
        JobPosting.objects.filter(status=JobPosting.Status.OPEN)
        .values_list('department', flat=True)
        .distinct()
        .order_by('department')
    )

    paginator = Paginator(jobs, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    already_applied_ids = set()
    if request.user.is_authenticated and request.user.is_applicant:
        already_applied_ids = set(
            Application.objects.filter(applicant=request.user).values_list('job_id', flat=True)
        )

    return render(request, 'jobs/job_list.html', {
        'page_obj': page_obj,
        'departments': departments,
        'query': query,
        'department': department,
        'location': location,
        'already_applied_ids': already_applied_ids,
    })


def job_detail(request, pk):
    job = get_object_or_404(JobPosting, pk=pk)
    has_applied = False
    if request.user.is_authenticated and request.user.is_applicant:
        has_applied = Application.objects.filter(job=job, applicant=request.user).exists()
    return render(request, 'jobs/job_detail.html', {'job': job, 'has_applied': has_applied})


@hr_required
def job_manage_list(request):
    jobs = JobPosting.objects.filter(created_by=request.user)
    return render(request, 'jobs/job_manage_list.html', {'jobs': jobs})


@hr_required
def job_create(request):
    if request.method == 'POST':
        form = JobPostingForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.created_by = request.user
            job.save()
            messages.success(request, f'"{job.title}" has been posted.')
            return redirect('jobs:manage_list')
    else:
        form = JobPostingForm()
    return render(request, 'jobs/job_form.html', {'form': form, 'mode': 'create'})


@hr_required
def job_update(request, pk):
    job = get_object_or_404(JobPosting, pk=pk, created_by=request.user)
    if request.method == 'POST':
        form = JobPostingForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{job.title}" has been updated.')
            return redirect('jobs:manage_list')
    else:
        form = JobPostingForm(instance=job)
    return render(request, 'jobs/job_form.html', {'form': form, 'mode': 'edit', 'job': job})


@hr_required
def job_delete(request, pk):
    job = get_object_or_404(JobPosting, pk=pk, created_by=request.user)
    if request.method == 'POST':
        title = job.title
        job.delete()
        messages.info(request, f'"{title}" has been removed.')
        return redirect('jobs:manage_list')
    return render(request, 'jobs/job_confirm_delete.html', {'job': job})
