from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import applicant_required, hr_required
from jobs.models import JobPosting
from .forms import ApplicationForm, StatusUpdateForm
from .models import Application, StatusHistory


@applicant_required
def apply_to_job(request, job_pk):
    job = get_object_or_404(JobPosting, pk=job_pk, status=JobPosting.Status.OPEN)

    if Application.objects.filter(job=job, applicant=request.user).exists():
        messages.info(request, "You've already applied to this role.")
        return redirect('jobs:detail', pk=job.pk)

    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.applicant = request.user
            application.save()
            StatusHistory.objects.create(
                application=application, status=Application.Status.SUBMITTED,
                note="Application submitted.", changed_by=request.user,
            )
            messages.success(request, f'Your application for "{job.title}" has been submitted!')
            return redirect('applications:my_applications')
    else:
        form = ApplicationForm()

    return render(request, 'applications/apply.html', {'form': form, 'job': job})


@applicant_required
def my_applications(request):
    applications = Application.objects.filter(applicant=request.user).select_related('job')
    return render(request, 'applications/my_applications.html', {'applications': applications})


@login_required
def application_detail(request, pk):
    application = get_object_or_404(Application, pk=pk)
    is_owner = application.applicant_id == request.user.id
    is_recruiter = request.user.is_hr and application.job.created_by_id == request.user.id
    if not (is_owner or is_recruiter):
        raise PermissionDenied

    status_form = None
    if is_recruiter and request.method == 'POST':
        status_form = StatusUpdateForm(request.POST, instance=application)
        if status_form.is_valid():
            status_form.save()
            StatusHistory.objects.create(
                application=application,
                status=application.status,
                note=status_form.cleaned_data.get('note', ''),
                changed_by=request.user,
            )
            messages.success(request, "Application status updated.")
            return redirect('applications:detail', pk=pk)
    elif is_recruiter:
        status_form = StatusUpdateForm(instance=application)

    return render(request, 'applications/application_detail.html', {
        'application': application,
        'status_form': status_form,
        'is_recruiter': is_recruiter,
        'history': application.history.all(),
    })


@applicant_required
def withdraw_application(request, pk):
    application = get_object_or_404(Application, pk=pk, applicant=request.user)
    if request.method == 'POST':
        application.status = Application.Status.WITHDRAWN
        application.save()
        StatusHistory.objects.create(
            application=application, status=Application.Status.WITHDRAWN,
            note="Withdrawn by applicant.", changed_by=request.user,
        )
        messages.info(request, "Your application has been withdrawn.")
    return redirect('applications:my_applications')


@hr_required
def job_applicants(request, job_pk):
    job = get_object_or_404(JobPosting, pk=job_pk, created_by=request.user)
    applications = job.applications.select_related('applicant').all()

    status_filter = request.GET.get('status', '')
    if status_filter:
        applications = applications.filter(status=status_filter)

    return render(request, 'applications/applicants_list.html', {
        'job': job,
        'applications': applications,
        'status_filter': status_filter,
        'status_choices': Application.Status.choices,
    })
