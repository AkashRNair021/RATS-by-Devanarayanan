from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from accounts.models import ApplicantProfile
from jobs.models import JobPosting

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with a demo HR account, applicant account, and sample job postings."

    def handle(self, *args, **options):
        # Use existing HR admin (created via create_hr_admin) or warn if missing
        hr = User.objects.filter(role=User.Role.HR).first()
        if not hr:
            hr = User.objects.create_user(
                username='hr_demo',
                password='demopass123',
                email='hr@ratsdemo.com',
                first_name='HR',
                last_name='Admin',
                role=User.Role.HR,
                is_staff=True,
                is_superuser=True
            )
            self.stdout.write(self.style.SUCCESS(f'Created HR admin: {hr.username} / demopass123'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Using existing HR admin: {hr.username}'))

        applicant = User.objects.filter(username='applicant_demo').first()
        created = False
        if not applicant:
            applicant = User.objects.create_user(
                username='applicant_demo',
                password='demopass123',
                email='applicant@ratsdemo.com',
                first_name='Sam',
                last_name='Rivera',
                role=User.Role.APPLICANT,
            )
            created = True

        if created:
            ApplicantProfile.objects.get_or_create(user=applicant)
            self.stdout.write(self.style.SUCCESS('Created applicant user: applicant_demo / demopass123'))

        sample_jobs = [
            {
                'title': 'Backend Engineer (Django)',
                'department': 'Engineering', 'location': 'Remote',
                'employment_type': JobPosting.EmploymentType.FULL_TIME,
                'description': 'Build and scale the core services behind our platform using Python and Django.',
                'requirements': '3+ years Python\nExperience with Django & REST APIs\nStrong SQL fundamentals',
                'salary_min': 70000, 'salary_max': 95000, 'vacancies': 2,
            },
            {
                'title': 'HR Coordinator',
                'department': 'People Ops', 'location': 'Kollam, IN',
                'employment_type': JobPosting.EmploymentType.FULL_TIME,
                'description': 'Support end-to-end recruitment coordination and candidate experience.',
                'requirements': 'Excellent communication\nOrganized and detail-oriented\n1+ years HR experience',
                'salary_min': 25000, 'salary_max': 35000, 'vacancies': 1,
            },
            {
                'title': 'UI/UX Design Intern',
                'department': 'Design', 'location': 'Remote',
                'employment_type': JobPosting.EmploymentType.INTERNSHIP,
                'description': 'Work alongside our product team designing clean, accessible interfaces.',
                'requirements': 'Portfolio of UI work\nFamiliarity with Figma\nEagerness to learn',
                'salary_min': 8000, 'salary_max': 12000, 'vacancies': 3,
            },
        ]

        for job_data in sample_jobs:
            if hr:
                JobPosting.objects.get_or_create(
                    title=job_data['title'], created_by=hr,
                    defaults={**job_data, 'created_by': hr, 'status': JobPosting.Status.OPEN},
                )

        self.stdout.write(self.style.SUCCESS('Demo data ready. Sign in with hr_demo or applicant_demo (password: demopass123).'))
