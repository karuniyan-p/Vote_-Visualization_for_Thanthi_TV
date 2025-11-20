from django.core.management.base import BaseCommand
from app1.models import District, Constituency, Party, Candidate

class Command(BaseCommand):
    help = 'Populate Tamil Nadu sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Populating Tamil Nadu sample data...')
        
        # Create Districts
        districts_data = [
            ('Chennai', 'CHN'),
            ('Coimbatore', 'CBE'), 
            ('Madurai', 'MDU'),
            ('Tiruchirappalli', 'TRC'),
            ('Salem', 'SLM'),
            ('Tirunelveli', 'TVL'),
            ('Vellore', 'VLR'),
            ('Thanjavur', 'TJV'),
            ('Kanchipuram', 'KCP'),
            ('Erode', 'ERD'),
        ]
        
        districts = []
        for name, code in districts_data:
            district, created = District.objects.get_or_create(
                name=name, 
                defaults={'code': code}
            )
            districts.append(district)
            if created:
                self.stdout.write(f'Created district: {name}')

        # Create Parties
        parties_data = [
            ('Dravida Munnetra Kazhagam', 'DMK', 'Rising Sun'),
            ('All India Anna Dravida Munnetra Kazhagam', 'AIADMK', 'Two Leaves'),
            ('Bharatiya Janata Party', 'BJP', 'Lotus'),
            ('Indian National Congress', 'INC', 'Hand'),
            ('Communist Party of India (Marxist)', 'CPI(M)', 'Hammer & Sickle'),
            ('Desiya Murpokku Dravida Kazhagam', 'DMDK', 'Drum'),
            ('Pattali Makkal Katchi', 'PMK', 'Mango'),
            ('Viduthalai Chiruthaigal Katchi', 'VCK', 'Pot'),
            ('Tamil Maanila Congress', 'TMC', 'Coconut Tree'),
            ('Marumalarchi Dravida Munnetra Kazhagam', 'MDMK', 'Top'),
        ]
        
        parties = []
        for name, short_name, symbol in parties_data:
            party, created = Party.objects.get_or_create(
                short_name=short_name,
                defaults={'name': name, 'symbol': symbol}
            )
            parties.append(party)
            if created:
                self.stdout.write(f'Created party: {short_name}')

        # Create Sample Constituencies
        constituencies_data = [
            # Chennai
            ('Chennai Central', 'Chennai', 'Assembly'),
            ('Chennai North', 'Chennai', 'Parliamentary'),
            ('Chennai South', 'Chennai', 'Parliamentary'),
            ('T. Nagar', 'Chennai', 'Assembly'),
            ('Mylapore', 'Chennai', 'Assembly'),
            
            # Coimbatore
            ('Coimbatore North', 'Coimbatore', 'Assembly'),
            ('Coimbatore South', 'Coimbatore', 'Assembly'),
            ('Coimbatore', 'Coimbatore', 'Parliamentary'),
            
            # Madurai
            ('Madurai Central', 'Madurai', 'Assembly'),
            ('Madurai East', 'Madurai', 'Assembly'),
            ('Madurai', 'Madurai', 'Parliamentary'),
            
            # Tiruchirappalli
            ('Tiruchirappalli West', 'Tiruchirappalli', 'Assembly'),
            ('Tiruchirappalli East', 'Tiruchirappalli', 'Assembly'),
            ('Tiruchirappalli', 'Tiruchirappalli', 'Parliamentary'),
            
            # Salem
            ('Salem North', 'Salem', 'Assembly'),
            ('Salem South', 'Salem', 'Assembly'),
            ('Salem', 'Salem', 'Parliamentary'),
        ]
        
        constituencies = []
        for const_name, district_name, const_type in constituencies_data:
            district = District.objects.get(name=district_name)
            constituency, created = Constituency.objects.get_or_create(
                name=const_name,
                district=district,
                defaults={'constituency_type': const_type}
            )
            constituencies.append(constituency)
            if created:
                self.stdout.write(f'Created constituency: {const_name}')

        # Create Sample Candidates
        sample_candidates = [
            # Chennai Central - Assembly
            ('Raja Murugan', 'DMK', 'Chennai Central', 45),
            ('Priya Devi', 'AIADMK', 'Chennai Central', 42),
            ('Kumar Selvam', 'BJP', 'Chennai Central', 38),
            
            # Chennai North - Parliamentary
            ('Dr. Kamal Hassan', 'DMK', 'Chennai North', 69),
            ('Jayalalitha Kumari', 'AIADMK', 'Chennai North', 52),
            ('Annamalai Kumar', 'BJP', 'Chennai North', 39),
            
            # Coimbatore
            ('Senthil Kumar', 'AIADMK', 'Coimbatore North', 47),
            ('Kavitha Rajesh', 'DMK', 'Coimbatore North', 44),
            ('Rajesh Mohan', 'BJP', 'Coimbatore North', 41),
            
            # Madurai
            ('Muthu Selvam', 'DMK', 'Madurai Central', 51),
            ('Lakshmi Devi', 'AIADMK', 'Madurai Central', 48),
            ('Suresh Babu', 'INC', 'Madurai Central', 43),
        ]
        
        for candidate_name, party_short, constituency_name, age in sample_candidates:
            try:
                party = Party.objects.get(short_name=party_short)
                constituency = Constituency.objects.get(name=constituency_name)
                candidate, created = Candidate.objects.get_or_create(
                    name=candidate_name,
                    constituency=constituency,
                    defaults={'party': party, 'age': age}
                )
                if created:
                    self.stdout.write(f'Created candidate: {candidate_name}')
            except (Party.DoesNotExist, Constituency.DoesNotExist) as e:
                self.stdout.write(f'Error creating candidate {candidate_name}: {e}')

        self.stdout.write(
            self.style.SUCCESS('Successfully populated Tamil Nadu sample data!')
        )