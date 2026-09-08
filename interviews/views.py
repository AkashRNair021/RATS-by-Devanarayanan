from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from accounts.decorators import hr_required
from applications.models import Application, StatusHistory
from .forms import InterviewForm, OutcomeForm
from .models import Interview


@hr_required
def schedule_interview(request, application_pk):
    application = get_object_or_404(
        Application, pk=application_pk, job__created_by=request.user
    )
    if request.method == 'POST':
        form = InterviewForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.created_by = request.user
            interview.save()

            if application.status != Application.Status.INTERVIEW:
                application.status = Application.Status.INTERVIEW
                application.save()
                StatusHistory.objects.create(
                    application=application, status=Application.Status.INTERVIEW,
                    note="Interview scheduled.", changed_by=request.user,
                )
            messages.success(request, "Interview scheduled and applicant notified in their dashboard.")
            return redirect('applications:detail', pk=application.pk)
    else:
        form = InterviewForm()

    return render(request, 'interviews/schedule.html', {'form': form, 'application': application})


@hr_required
def interview_list(request):
    interviews = Interview.objects.filter(
        application__job__created_by=request.user
    ).select_related('application', 'application__job', 'application__applicant')

    upcoming = interviews.filter(scheduled_for__gte=timezone.now(), outcome=Interview.Outcome.PENDING)
    past = interviews.exclude(pk__in=upcoming.values_list('pk', flat=True))

    return render(request, 'interviews/interview_list.html', {
        'upcoming': upcoming,
        'past': past,
    })


@hr_required
def update_outcome(request, pk):
    interview = get_object_or_404(Interview, pk=pk, application__job__created_by=request.user)
    if request.method == 'POST':
        form = OutcomeForm(request.POST, instance=interview)
        if form.is_valid():
            form.save()
            messages.success(request, "Interview outcome recorded.")
            return redirect('interviews:list')
    else:
        form = OutcomeForm(instance=interview)
    return render(request, 'interviews/update_outcome.html', {'form': form, 'interview': interview})
