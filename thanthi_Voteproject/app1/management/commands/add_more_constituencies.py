from django.core.management.base import BaseCommand
from django.db import models
from app1.models import District, Constituency, Party, Candidate, VoteRound, CountingBatch, LiveResults
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    help = 'Add more constituencies for comprehensive vote counting coverage'

    def handle(self, *args, **options):
        self.stdout.write('Adding more constituencies for vote counting...')
        
        # Get major parties
        parties = ['DMK', 'AIADMK', 'BJP', 'TVK', 'NTK', 'INC']
        party_objects = {}
        for party_name in parties:
            party_obj, created = Party.objects.get_or_create(
                short_name=party_name,
                defaults={'full_name': party_name, 'symbol': f'{party_name} Symbol'}
            )
            party_objects[party_name] = party_obj

        # Additional constituencies across major districts
        additional_constituencies = [
            # Cuddalore District
            ('Cuddalore', [
                ('Cuddalore', 'Assembly', ['Suriya', 'Karthi', 'Sivakumar', 'Nassar']),
                ('Chidambaram', 'Assembly', ['Bharathiraja', 'K. Balachander', 'Mahendran', 'Balu Mahendra']),
                ('Panruti', 'Assembly', ['Vadivelu', 'Vivek', 'Santhanam', 'Soori']),
                ('Vriddachalam', 'Assembly', ['Parthiban', 'Arjun', 'Rahman', 'Karthik']),
            ]),
            
            ('Dindigul', [
                ('Dindigul', 'Assembly', ['Vikram', 'Chiyaan Vikram', 'Dhruv Vikram', 'Akshita']),
                ('Athoor', 'Assembly', ['Sasikumar', 'Samuthirakani', 'Ponvannan', 'Rajkiran']),
                ('Natham', 'Assembly', ['Yogi Babu', 'Robo Shankar', 'Mayilsamy', 'Goundamani']),
                ('Palani', 'Assembly', ['Karunas', 'Vadivukarasi', 'Manorama', 'Kovai Sarala']),
            ]),
            
            # Krishnagiri District
            ('Krishnagiri', [
                ('Krishnagiri', 'Assembly', ['Jiiva', 'Arya', 'Vishal', 'Bharath']),
                ('Dharmapuri', 'Assembly', ['Silambarasan', 'Dhanush', 'Sivakarthikeyan', 'Anirudh']),
                ('Palacode', 'Assembly', ['Harish Kalyan', 'Ashok Selvan', 'Arulnithi', 'Shanthanu']),
                ('Pennagaram', 'Assembly', ['GV Prakash', 'Hip Hop Tamizha', 'Hiphop Adhi', 'Sean Roldan']),
            ]),
            
            # Namakkal District
            ('Namakkal', [
                ('Namakkal', 'Assembly', ['Prabhu Deva', 'Raghava Lawrence', 'Remo', 'Choreographer Brinda']),
                ('Rasipuram', 'Assembly', ['Sibiraj', 'Sathyaraj', 'Napoleon', 'Radha Ravi']),
                ('Senthamangalam', 'Assembly', ['Meera Jasmine', 'Bhavana', 'Navya Nair', 'Kavya Madhavan']),
                ('Komarapalayam', 'Assembly', ['Lakshmi Menon', 'Nazriya', 'Nithya Menen', 'Parvathy']),
            ]),
            
            # Pudukkottai District
            ('Pudukkottai', [
                ('Pudukkottai', 'Assembly', ['Mammootty', 'Mohanlal', 'Suresh Gopi', 'Jayaram']),
                ('Thirumayam', 'Assembly', ['Prithviraj', 'Fahadh Faasil', 'Dulquer Salmaan', 'Tovino Thomas']),
                ('Alangudi', 'Assembly', ['Kunchacko Boban', 'Jayasurya', 'Indrajith', 'Asif Ali']),
                ('Aranthangi', 'Assembly', ['Unni Mukundan', 'Nivin Pauly', 'Vineeth Sreenivasan', 'Pranav Mohanlal']),
            ]),
            
            # Ramanathapuram District
            ('Ramanathapuram', [
                ('Ramanathapuram', 'Assembly', ['Vikram Prabhu', 'Arun Vijay', 'Prashanth', 'Abbas']),
                ('Mudukulathur', 'Assembly', ['Vaibhav', 'Vimal', 'Soori', 'Karunakaran']),
                ('Paramakudi', 'Assembly', ['Vijay Vasanth', 'Shaam', 'Srikanth', 'Richard']),
                ('Tiruvadanai', 'Assembly', ['Jai', 'Premji', 'Venkat Prabhu', 'Yuvan Shankar Raja']),
            ]),
            
            # Sivaganga District
            ('Sivaganga', [
                ('Sivaganga', 'Assembly', ['Andrea', 'Amala Paul', 'Hansika', 'Kajal Aggarwal']),
                ('Karaikudi', 'Assembly', ['Pooja Hegde', 'Rakul Preet', 'Taapsee', 'Shruti Haasan']),
                ('Devakottai', 'Assembly', ['Keerthy Suresh', 'Nivetha Thomas', 'Nivetha Pethuraj', 'Raiza']),
                ('Manamadurai', 'Assembly', ['Aishwarya Rajesh', 'Varalaxmi', 'Radhika Apte', 'Aditi Rao']),
            ]),
            
            # Theni District
            ('Theni', [
                ('Theni', 'Assembly', ['Director Shankar', 'AR Murugadoss', 'Gautham Menon', 'Lokesh Kanagaraj']),
                ('Bodinayakanur', 'Assembly', ['Atlee', 'Nelson Dilipkumar', 'Vignesh Shivan', 'Karthik Subbaraj']),
                ('Cumbum', 'Assembly', ['Hari', 'Siva', 'Lingusamy', 'KV Anand']),
                ('Periyakulam', 'Assembly', ['Vetrimaaran', 'Pa Ranjith', 'Mari Selvaraj', 'Sudha Kongara']),
            ]),
            
            # Tuticorin District
            ('Tuticorin', [
                ('Tuticorin', 'Assembly', ['Dhanush', 'Aishwarya Dhanush', 'Selvaraghavan', 'Karthik Raja']),
                ('Tiruchendur', 'Assembly', ['GV Prakash Kumar', 'Saindhavi', 'Santhosh Narayanan', 'Sam CS']),
                ('Srivaikuntam', 'Assembly', ['D Imman', 'Thaman', 'Justin Prabhakaran', 'Ron Ethan Yohann']),
                ('Ottapidaram', 'Assembly', ['Harris Jayaraj', 'Vidyasagar', 'Bharadwaj', 'Sean Roldan']),
            ]),
            
            # Virudhunagar District
            ('Virudhunagar', [
                ('Virudhunagar', 'Assembly', ['Kamal Haasan', 'Shruti Haasan', 'Akshara Haasan', 'Sarika']),
                ('Sivakasi', 'Assembly', ['Rajinikanth', 'Aishwarya Rajinikanth', 'Soundarya Rajinikanth', 'Latha Rajinikanth']),
                ('Rajapalayam', 'Assembly', ['Ajith Kumar', 'Shalini Ajith', 'Anoushka Kumar', 'Aadvik Kumar']),
                ('Sattur', 'Assembly', ['Vijay', 'Sangeetha Vijay', 'Jason Sanjay', 'Divya Saasha']),
            ]),
        ]

        constituencies_created = 0
        candidates_created = 0
        
        for district_name, constituencies in additional_constituencies:
            # Get or create district
            district, created = District.objects.get_or_create(
                name=district_name,
                defaults={'code': district_name[:3].upper()}
            )
            
            for const_name, const_type, candidate_names in constituencies:
                # Create constituency
                constituency, created = Constituency.objects.get_or_create(
                    name=const_name,
                    district=district,
                    defaults={'constituency_type': const_type}
                )
                
                if created:
                    constituencies_created += 1
                    self.stdout.write(f'✅ Created constituency: {const_name}')
                    
                # Create candidates for this constituency
                for i, candidate_name in enumerate(candidate_names):
                    party_name = parties[i % len(parties)]
                    candidate, created = Candidate.objects.get_or_create(
                        name=candidate_name,
                        constituency=constituency,
                        party=party_objects[party_name],
                        defaults={'age': random.randint(25, 65)}
                    )
                    
                    if created:
                        candidates_created += 1
                
                # Add sample vote data for first 5 batches (70 rounds)
                self.add_sample_vote_data(constituency)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {constituencies_created} new constituencies '
                f'and {candidates_created} new candidates with vote data!'
            )
        )

    def add_sample_vote_data(self, constituency):
        """Add sample vote data for first 5 batches"""
        candidates = Candidate.objects.filter(constituency=constituency)
        
        for batch_num in range(1, 6):  # Batches 1-5
            # Create batch
            batch, created = CountingBatch.objects.get_or_create(
                constituency=constituency,
                batch_number=batch_num,
                defaults={
                    'start_round': (batch_num - 1) * 14 + 1,
                    'end_round': min(batch_num * 14, 250),
                    'is_completed': True
                }
            )
            
            # Add vote data for each round in this batch
            for round_num in range(batch.start_round, batch.end_round + 1):
                for candidate in candidates:
                    # Generate realistic vote counts with some variation
                    base_votes = self.get_candidate_base_votes(candidate)
                    votes = random.randint(base_votes - 80, base_votes + 120)
                    votes = max(0, votes)  # Ensure non-negative
                    
                    # Create vote round
                    vote_round, created = VoteRound.objects.get_or_create(
                        constituency=constituency,
                        candidate=candidate,
                        round_number=round_num,
                        defaults={'votes_in_round': votes}
                    )
            
            # Update live results for this batch
            self.update_live_results(constituency, batch.end_round)

    def get_candidate_base_votes(self, candidate):
        """Get realistic base votes based on party and candidate popularity"""
        party_popularity = {
            'DMK': 280,
            'AIADMK': 250,
            'BJP': 180,
            'TVK': 200,
            'NTK': 150,
            'INC': 170
        }
        
        base = party_popularity.get(candidate.party.short_name, 120)
        
        # Super celebrity bonus
        super_celebrities = [
            'Kamal Haasan', 'Rajinikanth', 'Vijay', 'Ajith Kumar', 'Suriya',
            'Dhanush', 'Vikram', 'A.R. Rahman', 'Ilaiyaraaja', 'Shankar'
        ]
        
        if any(name in candidate.name for name in super_celebrities):
            base += 150  # Super celebrity bonus
        elif any(keyword in candidate.name.lower() for keyword in ['director', 'music', 'choreographer']):
            base += 80   # Creative professional bonus
        
        return base

    def update_live_results(self, constituency, up_to_round):
        """Update live results up to a specific round"""
        candidates = Candidate.objects.filter(constituency=constituency)
        
        for candidate in candidates:
            # Calculate cumulative votes up to this round
            total_votes = VoteRound.objects.filter(
                constituency=constituency,
                candidate=candidate,
                round_number__lte=up_to_round
            ).aggregate(total=models.Sum('votes_in_round'))['total'] or 0
            
            # Update or create live result
            live_result, created = LiveResults.objects.get_or_create(
                constituency=constituency,
                candidate=candidate,
                defaults={
                    'current_votes': total_votes,
                    'rounds_counted': up_to_round
                }
            )
            
            if not created:
                live_result.current_votes = total_votes
                live_result.rounds_counted = up_to_round
                live_result.save()
        
        # Calculate percentages
        total_constituency_votes = LiveResults.objects.filter(
            constituency=constituency
        ).aggregate(total=models.Sum('current_votes'))['total'] or 0
        
        if total_constituency_votes > 0:
            for result in LiveResults.objects.filter(constituency=constituency):
                result.current_percentage = (result.current_votes / total_constituency_votes) * 100
                result.save()