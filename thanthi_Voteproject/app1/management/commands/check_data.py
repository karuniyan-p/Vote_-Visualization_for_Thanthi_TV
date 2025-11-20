from django.core.management.base import BaseCommand
from app1.models import District, Constituency

class Command(BaseCommand):
    help = 'Check constituency data in the database'

    def handle(self, *args, **options):
        self.stdout.write('Checking constituency data...')
        
        districts = District.objects.all()
        self.stdout.write(f'Total districts: {districts.count()}')
        
        for district in districts[:5]:  # Check first 5 districts
            constituencies = Constituency.objects.filter(district=district)
            self.stdout.write(f'District: {district.name} (ID: {district.id}) - Constituencies: {constituencies.count()}')
            
            for const in constituencies[:3]:  # Show first 3 constituencies
                self.stdout.write(f'  - {const.name} (ID: {const.id})')
        
        # Check total constituencies
        total_constituencies = Constituency.objects.count()
        self.stdout.write(f'\nTotal constituencies: {total_constituencies}')
        
        if total_constituencies == 0:
            self.stdout.write(self.style.ERROR('No constituencies found! Database may be empty.'))
        else:
            self.stdout.write(self.style.SUCCESS('Database contains constituency data.'))