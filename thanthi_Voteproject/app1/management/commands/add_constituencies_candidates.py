from django.core.management.base import BaseCommand
from app1.models import District, Constituency, Party, Candidate, VoteEntry
import random

class Command(BaseCommand):
    help = 'Add more constituencies and random candidates across Tamil Nadu'

    def handle(self, *args, **options):
        self.stdout.write('Adding more constituencies and random candidates...')
        
        # Additional constituencies for each district
        additional_constituencies = {
            'Chennai': [
                ('Thousand Lights', 'Assembly'),
                ('Anna Nagar', 'Assembly'),
                ('Egmore', 'Assembly'),
                ('Harbour', 'Assembly'),
                ('Chepauk-Thiruvallikeni', 'Assembly'),
                ('Chennai South', 'Parliamentary'),
            ],
            'Coimbatore': [
                ('Coimbatore South', 'Assembly'),
                ('Singanallur', 'Assembly'),
                ('Sulur', 'Assembly'),
                ('Kavundampalayam', 'Assembly'),
                ('Pollachi', 'Assembly'),
            ],
            'Madurai': [
                ('Madurai East', 'Assembly'),
                ('Madurai West', 'Assembly'),
                ('Madurai North', 'Assembly'),
                ('Sholavandan', 'Assembly'),
                ('Usilampatti', 'Assembly'),
            ],
            'Tiruchirappalli': [
                ('Srirangam', 'Assembly'),
                ('Thiruverumbur', 'Assembly'),
                ('Lalgudi', 'Assembly'),
                ('Manachanallur', 'Assembly'),
            ],
            'Salem': [
                ('Salem West', 'Assembly'),
                ('Veerapandi', 'Assembly'),
                ('Edappadi', 'Assembly'),
                ('Sankari', 'Assembly'),
            ],
            'Tirunelveli': [
                ('Tirunelveli', 'Assembly'),
                ('Palayamkottai', 'Assembly'),
                ('Ambasamudram', 'Assembly'),
                ('Tenkasi', 'Assembly'),
            ],
            'Vellore': [
                ('Vellore', 'Assembly'),
                ('Anaicut', 'Assembly'),
                ('Katpadi', 'Assembly'),
                ('Gudiyatham', 'Assembly'),
            ],
            'Thanjavur': [
                ('Thanjavur', 'Assembly'),
                ('Orathanadu', 'Assembly'),
                ('Thiruvidaimarudur', 'Assembly'),
                ('Kumbakonam', 'Assembly'),
            ],
            'Kanchipuram': [
                ('Kanchipuram', 'Assembly'),
                ('Sriperumbudur', 'Assembly'),
                ('Uthiramerur', 'Assembly'),
                ('Chengalpattu', 'Assembly'),
            ],
            'Erode': [
                ('Erode East', 'Assembly'),
                ('Erode West', 'Assembly'),
                ('Modakurichi', 'Assembly'),
                ('Gobichettipalayam', 'Assembly'),
            ],
        }
        
        # Tamil names for realistic candidates
        tamil_first_names = [
            'Arjun', 'Bharathi', 'Chandran', 'Deepak', 'Ezhil', 'Geetha', 'Hari', 'Indira',
            'Jagan', 'Kamala', 'Lakshmi', 'Murugan', 'Nandini', 'Priya', 'Raja', 'Sita',
            'Tamil', 'Uma', 'Vijay', 'Yamuna', 'Karthik', 'Meera', 'Ravi', 'Sangeetha',
            'Ashwin', 'Divya', 'Gopal', 'Janaki', 'Krishnan', 'Malathi', 'Naveen', 'Pooja',
            'Ramesh', 'Shanti', 'Thangam', 'Valli', 'Anand', 'Brinda', 'Devi', 'Ganesh'
        ]
        
        tamil_last_names = [
            'Kumar', 'Devi', 'Selvam', 'Rajan', 'Murugan', 'Lakshmi', 'Babu', 'Swamy',
            'Nathan', 'Mani', 'Vel', 'Arasu', 'Perumal', 'Sundaram', 'Moorthy', 'Raj',
            'Kannan', 'Samy', 'Velu', 'Mari', 'Pandian', 'Naidu', 'Reddy', 'Iyer',
            'Narayanan', 'Subramanian', 'Venkatesh', 'Govindan', 'Balan', 'Chandra'
        ]
        
        # Get all parties
        parties = list(Party.objects.all())
        major_parties = ['DMK', 'AIADMK', 'BJP', 'TVK', 'NTK', 'INC']
        
        constituencies_created = 0
        candidates_created = 0
        
        # Create constituencies and candidates
        for district_name, const_list in additional_constituencies.items():
            try:
                district = District.objects.get(name=district_name)
                
                for const_name, const_type in const_list:
                    # Create constituency if it doesn't exist
                    constituency, created = Constituency.objects.get_or_create(
                        name=const_name,
                        district=district,
                        defaults={'constituency_type': const_type}
                    )
                    
                    if created:
                        constituencies_created += 1
                        self.stdout.write(f'✓ Created constituency: {const_name} ({district_name})')
                        
                        # Create 3-6 candidates for this constituency
                        num_candidates = random.randint(3, 6)
                        used_parties = set()
                        
                        # Ensure major parties are represented
                        selected_parties = []
                        
                        # Add 2-3 major parties
                        major_party_count = min(3, num_candidates)
                        selected_major = random.sample(major_parties, major_party_count)
                        selected_parties.extend(selected_major)
                        used_parties.update(selected_major)
                        
                        # Fill remaining slots with other parties
                        remaining_slots = num_candidates - len(selected_parties)
                        if remaining_slots > 0:
                            available_parties = [p.short_name for p in parties if p.short_name not in used_parties]
                            if available_parties:
                                additional_parties = random.sample(
                                    available_parties, 
                                    min(remaining_slots, len(available_parties))
                                )
                                selected_parties.extend(additional_parties)
                        
                        # Create candidates
                        for party_short in selected_parties:
                            try:
                                party = Party.objects.get(short_name=party_short)
                                
                                # Generate random name
                                first_name = random.choice(tamil_first_names)
                                last_name = random.choice(tamil_last_names)
                                candidate_name = f"{first_name} {last_name}"
                                
                                # Ensure unique name in this constituency
                                counter = 1
                                original_name = candidate_name
                                while Candidate.objects.filter(name=candidate_name, constituency=constituency).exists():
                                    candidate_name = f"{original_name} {counter}"
                                    counter += 1
                                
                                # Create candidate
                                candidate = Candidate.objects.create(
                                    name=candidate_name,
                                    party=party,
                                    constituency=constituency,
                                    age=random.randint(25, 70)
                                )
                                
                                candidates_created += 1
                                
                            except Party.DoesNotExist:
                                self.stdout.write(f'  ✗ Party {party_short} not found')
                    
                    else:
                        self.stdout.write(f'  • Constituency {const_name} already exists')
                        
            except District.DoesNotExist:
                self.stdout.write(f'✗ District {district_name} not found')
        
        self.stdout.write(f'\n🎉 Successfully created:')
        self.stdout.write(f'  📍 {constituencies_created} new constituencies')
        self.stdout.write(f'  👥 {candidates_created} new candidates')
        
        # Show summary of all constituencies
        total_constituencies = Constituency.objects.count()
        total_candidates = Candidate.objects.count()
        
        self.stdout.write(f'\n📊 Total Summary:')
        self.stdout.write(f'  🏛️  Total Constituencies: {total_constituencies}')
        self.stdout.write(f'  👤 Total Candidates: {total_candidates}')
        
        # Show district-wise breakdown
        self.stdout.write(f'\n🗺️  District-wise Breakdown:')
        for district in District.objects.all():
            const_count = Constituency.objects.filter(district=district).count()
            cand_count = Candidate.objects.filter(constituency__district=district).count()
            self.stdout.write(f'  • {district.name}: {const_count} constituencies, {cand_count} candidates')
        
        self.stdout.write(f'\n🌐 You can now enter vote data for {total_constituencies} constituencies!')
        self.stdout.write(f'📝 Visit http://127.0.0.1:8000/vote-entry/ to add vote data')
        self.stdout.write(f'🔧 Visit http://127.0.0.1:8000/admin/ to manage candidates and parties')