from django.core.management.base import BaseCommand
from app1.models import Constituency, Candidate, VoteEntry, Party
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    help = 'Add comprehensive sample vote data for multiple constituencies'

    def handle(self, *args, **options):
        self.stdout.write('Adding comprehensive sample vote data...')
        
        # Clear all existing vote data
        VoteEntry.objects.all().delete()
        
        # Get constituencies with candidates
        constituencies_with_data = [
            {
                'name': 'Chennai Central',
                'votes': [
                    ('Raja Murugan', 'DMK', 45000),
                    ('Priya Devi', 'AIADMK', 38000),
                    ('Kumar Selvam', 'BJP', 12000),
                ]
            },
            {
                'name': 'Chennai North',
                'votes': [
                    ('Dr. Kamal Hassan', 'DMK', 52000),
                    ('Jayalalitha Kumari', 'AIADMK', 48000),
                    ('Annamalai Kumar', 'BJP', 15000),
                ]
            },
            {
                'name': 'Coimbatore North',
                'votes': [
                    ('Senthil Kumar', 'AIADMK', 42000),
                    ('Kavitha Rajesh', 'DMK', 39000),
                    ('Rajesh Mohan', 'BJP', 18000),
                ]
            },
            {
                'name': 'Madurai Central',
                'votes': [
                    ('Muthu Selvam', 'DMK', 47000),
                    ('Lakshmi Devi', 'AIADMK', 41000),
                    ('Suresh Babu', 'INC', 8000),
                ]
            }
        ]
        
        total_entries = 0
        
        for const_data in constituencies_with_data:
            try:
                constituency = Constituency.objects.get(name=const_data['name'])
                
                # Calculate total votes for this constituency
                total_votes = sum([votes for name, party, votes in const_data['votes']])
                
                for candidate_name, party_short, vote_count in const_data['votes']:
                    try:
                        candidate = Candidate.objects.get(
                            name=candidate_name,
                            constituency=constituency
                        )
                        
                        VoteEntry.objects.create(
                            constituency=constituency,
                            candidate=candidate,
                            vote_count=vote_count,
                            total_votes_in_constituency=total_votes,
                            entered_by=None
                        )
                        
                        total_entries += 1
                        self.stdout.write(f'✓ {constituency.name}: {candidate_name} ({party_short}) - {vote_count:,} votes')
                        
                    except Candidate.DoesNotExist:
                        self.stdout.write(f'✗ Candidate {candidate_name} not found in {constituency.name}')
                
            except Constituency.DoesNotExist:
                self.stdout.write(f'✗ Constituency {const_data["name"]} not found')
        
        self.stdout.write(
            self.style.SUCCESS(f'\n🎉 Successfully added {total_entries} vote entries across {len(constituencies_with_data)} constituencies!')
        )
        
        # Show summary
        self.stdout.write('\n📊 Summary:')
        for const_data in constituencies_with_data:
            total_votes = sum([votes for name, party, votes in const_data['votes']])
            self.stdout.write(f'  • {const_data["name"]}: {total_votes:,} total votes')
        
        self.stdout.write('\n🌐 Visit http://127.0.0.1:8000/results/ to see the pie charts!')