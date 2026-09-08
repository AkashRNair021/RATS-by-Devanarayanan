from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

class Command(BaseCommand):
    help = 'Create a single HR/Admin user. Ensures only one HR exists.'

    def add_arguments(self, parser):
        parser.add_argument('--username', required=True, help='Username for the HR admin')
        parser.add_argument('--password', required=True, help='Password for the HR admin')
        parser.add_argument('--email', required=False, help='Email for the HR admin (optional)')
        parser.add_argument('--force', action='store_true', help='Demote existing HR to applicant and create new HR')

    def handle(self, *args, **options):
        User = get_user_model()
        username = options['username']
        password = options['password']
        email = options.get('email', '')
        force = options['force']

        # Handle existing HR users
        existing_hrs = User.objects.filter(role=User.Role.HR)
        if existing_hrs.exists():
            if not force:
                raise CommandError('An HR user already exists. Use --force to replace.')
            # Demote all existing HR users
            for hr_user in existing_hrs:
                hr_user.role = User.Role.APPLICANT
                hr_user.is_staff = False
                hr_user.is_superuser = False
                hr_user.save()
                self.stdout.write(self.style.WARNING(f'Demoted existing HR user {hr_user.username} to applicant.'))

        # Handle creation or promotion of HR admin
        if User.objects.filter(username=username).exists():
            existing_user = User.objects.get(username=username)
            if not force:
                raise CommandError(f'User with username "{username}" already exists. Use --force to promote.')
            # Promote existing user to HR and reset password
            existing_user.role = User.Role.HR
            existing_user.is_staff = True
            existing_user.is_superuser = True
            existing_user.set_password(password)
            if email:
                existing_user.email = email
            existing_user.save()
            self.stdout.write(self.style.SUCCESS(f'HR admin "{username}" promoted and updated successfully.'))
        else:
            # Create new HR admin
            hr_user = User.objects.create_user(
                username=username,
                password=password,
                email=email,
            )
            hr_user.role = User.Role.HR
            hr_user.is_staff = True
            hr_user.is_superuser = True
            hr_user.save()
            self.stdout.write(self.style.SUCCESS(f'HR admin "{username}" created successfully.'))
