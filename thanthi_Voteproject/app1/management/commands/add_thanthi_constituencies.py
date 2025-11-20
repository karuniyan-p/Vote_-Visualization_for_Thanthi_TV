from django.core.management.base import BaseCommand
from django.db import models
from app1.models import District, Constituency, Party, Candidate, VoteRound, CountingBatch, LiveResults
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    help = 'Add all example constituencies to live vote entry with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Adding constituencies to live vote entry...')
        
        # Get major parties
        parties = ['DMK', 'AIADMK', 'BJP', 'TVK', 'NTK', 'INC']
        party_objects = {}
        for party_name in parties:
            party_obj, created = Party.objects.get_or_create(
                short_name=party_name,
                defaults={'full_name': party_name, 'symbol': f'{party_name} Symbol'}
            )
            party_objects[party_name] = party_obj

        # Sample constituencies with realistic Tamil names
        sample_constituencies = [
            # Chennai District
            ('Chennai', [
                ('Chennai Central', 'General', ['Kamal Hassan', 'Rajinikanth', 'Vijay', 'Ajith Kumar']),
                ('Chennai North', 'General', ['Suriya Sivakumar', 'Karthi Sivakumar', 'Dhanush', 'Sivakarthikeyan']),
                ('Chennai South', 'General', ['Vadivelu', 'Santhanam', 'Vivek', 'Senthil']),
                ('T. Nagar', 'General', ['Karthik Subbaraj', 'Vetrimaaran', 'Mani Ratnam', 'Bharathiraja']),
                ('Mylapore', 'General', ['A.R. Rahman', 'Ilaiyaraaja', 'Yuvan Shankar Raja', 'Anirudh']),
            ]),
            
            # Coimbatore District
            ('Coimbatore', [
                ('Coimbatore North', 'General', ['Kovai Sarala', 'Urvashi', 'Kushboo', 'Simran']),
                ('Coimbatore South', 'General', ['Prabhu Deva', 'Raghava Lawrence', 'Vikram', 'Jiiva']),
                ('Pollachi', 'General', ['Sasikumar', 'Samuthirakani', 'Soori', 'Yogi Babu']),
                ('Sulur', 'General', ['Nayanthara', 'Trisha', 'Anushka Shetty', 'Tamannaah']),
            ]),
            
            # Madurai District
            ('Madurai', [
                ('Madurai Central', 'General', ['Vishal', 'Arya', 'Jayam Ravi', 'Sivakumar']),
                ('Madurai North', 'General', ['Pasupathy', 'Prakash Raj', 'Nassar', 'Kishore']),
                ('Madurai South', 'General', ['Lakshmi Menon', 'Anjali', 'Samantha', 'Keerthy Suresh']),
                ('Thiruparankundram', 'General', ['Bharath', 'Arulnithi', 'Harish Kalyan', 'Ashok Selvan']),
            ]),
            
            # Salem District
            ('Salem', [
                ('Salem North', 'General', ['Vijay Sethupathi', 'Fahadh Faasil', 'Dulquer Salmaan', 'Nivin Pauly']),
                ('Salem South', 'General', ['Prithviraj', 'Unni Mukundan', 'Tovino Thomas', 'Kunchacko Boban']),
                ('Mettur', 'General', ['Mammootty', 'Mohanlal', 'Suresh Gopi', 'Jayaram']),
            ]),
            
            # Tiruchirappalli District
            ('Tiruchirappalli', [
                ('Tiruchirappalli East', 'General', ['Sathyaraj', 'Ponvannan', 'Rajkiran', 'Sarath Kumar']),
                ('Tiruchirappalli West', 'General', ['Khushbu Sundar', 'Radhika Sarathkumar', 'Meena', 'Roja']),
                ('Srirangam', 'General', ['Vadivukkarasi', 'Manorama', 'Kovai Sarala', 'Sukanya']),
            ]),
        ]

        constituencies_created = 0
        candidates_created = 0
        
        for district_name, constituencies in sample_constituencies:
            # Get or create district
            district, created = District.objects.get_or_create(
                name=district_name,
                defaults={'state': 'Tamil Nadu'}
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
                    
                # Create candidates for this constituency
                for i, candidate_name in enumerate(candidate_names):
                    party_name = parties[i % len(parties)]
                    candidate, created = Candidate.objects.get_or_create(
                        name=candidate_name,
                        constituency=constituency,
                        party=party_objects[party_name],
                        defaults={'age': random.randint(25, 65)}  # Random age between 25-65
                    )
                    
                    if created:
                        candidates_created += 1
                
                # Add sample vote data for first 3 batches (42 rounds)
                self.add_sample_vote_data(constituency)
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {constituencies_created} constituencies '
                f'and {candidates_created} candidates with sample vote data!'
            )
        )

    def add_sample_vote_data(self, constituency):
        """Add sample vote data for first 3 batches"""
        candidates = Candidate.objects.filter(constituency=constituency)
        
        for batch_num in range(1, 4):  # Batches 1, 2, 3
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
                    # Generate realistic vote counts (50-500 per round)
                    votes = random.randint(50, 500)
                    
                    # Create vote round
                    vote_round, created = VoteRound.objects.get_or_create(
                        constituency=constituency,
                        candidate=candidate,
                        round_number=round_num,
                        defaults={'votes_in_round': votes}
                    )
            
            # Update live results for this batch
            self.update_live_results(constituency, batch.end_round)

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