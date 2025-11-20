from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from app1.models import Constituency, ReporterProfile
import re

class Command(BaseCommand):
    help = 'Create reporter accounts for all Tamil Nadu constituencies'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Reset existing reporter passwords to default (123)',
        )

    def handle(self, *args, **options):
        constituencies = Constituency.objects.all().order_by('name')
        created_count = 0
        updated_count = 0
        
        self.stdout.write(
            self.style.SUCCESS(f'Creating reporter accounts for {constituencies.count()} constituencies...')
        )
        
        for constituency in constituencies:
            # Create clean username from constituency name
            username = self.create_username(constituency.name)
            
            # Check if user already exists
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'first_name': constituency.name,
                    'email': f'{username}@thanthitv.com',
                    'is_active': True,
                }
            )
            
            if created:
                user.set_password('123')  # Default password
                user.save()
                created_count += 1
                self.stdout.write(f'✅ Created: {username} -> {constituency.name}')
            else:
                if options['reset']:
                    user.set_password('123')  # Reset to default
                    user.save()
                    updated_count += 1
                    self.stdout.write(f'🔄 Reset password: {username}')
                else:
                    self.stdout.write(f'⚪ Exists: {username}')
            
            # Create or update reporter profile
            profile, profile_created = ReporterProfile.objects.get_or_create(
                user=user,
                defaults={
                    'constituency': constituency,
                    'is_active_reporter': True,
                }
            )
            
            if not profile_created and profile.constituency != constituency:
                profile.constituency = constituency
                profile.save()
        
        self.stdout.write('\n' + '='*60)
        self.stdout.write(
            self.style.SUCCESS(
                f'✅ Summary:\n'
                f'   - New accounts created: {created_count}\n'
                f'   - Passwords reset: {updated_count}\n'
                f'   - Total constituencies: {constituencies.count()}\n'
                f'   - Default password for all: 123'
            )
        )
        
        # Show sample usernames
        self.stdout.write('\n📱 Sample mobile login credentials:')
        for constituency in constituencies[:5]:
            username = self.create_username(constituency.name)
            self.stdout.write(f'   Username: {username} | Password: 123 | Constituency: {constituency.name}')
        
        self.stdout.write(f'\n🌐 Mobile login URL: http://127.0.0.1:8000/mobile-login/')

    def create_username(self, constituency_name):
        """Create clean username from constituency name"""
        # Remove special characters, spaces, and convert to lowercase
        username = re.sub(r'[^a-zA-Z0-9]', '', constituency_name.lower())
        
        # Handle duplicates by adding constituency ID if needed
        return username