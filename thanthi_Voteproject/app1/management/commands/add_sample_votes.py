from django.core.management.base import BaseCommand
from app1.models import Constituency, Candidate, VoteEntry
from django.contrib.auth.models import User

class Command(BaseCommand):
    help = 'Add sample vote data for demonstration'

    def handle(self, *args, **options):
        self.stdout.write('Adding sample vote data...')
        
        # Get Chennai Central constituency
        try:
            constituency = Constituency.objects.get(name='Chennai Central')
            candidates = Candidate.objects.filter(constituency=constituency)
            
            if not candidates.exists():
                self.stdout.write('No candidates found for Chennai Central')
                return
            
            # Clear existing vote data for this constituency
            VoteEntry.objects.filter(constituency=constituency).delete()
            
            # Sample vote data
            vote_data = [
                ('Raja Murugan', 45000),      # DMK
                ('Priya Devi', 38000),        # AIADMK  
                ('Kumar Selvam', 12000),      # BJP
            ]
            
            total_votes = sum([votes for name, votes in vote_data])
            
            # Create vote entries
            for candidate_name, vote_count in vote_data:
                try:
                    candidate = candidates.get(name=candidate_name)
                    VoteEntry.objects.create(
                        constituency=constituency,
                        candidate=candidate,
                        vote_count=vote_count,
                        total_votes_in_constituency=total_votes,
                        entered_by=None
                    )
                    self.stdout.write(f'Added {vote_count} votes for {candidate_name}')
                except Candidate.DoesNotExist:
                    self.stdout.write(f'Candidate {candidate_name} not found')
            
            self.stdout.write(
                self.style.SUCCESS(f'Successfully added sample vote data for Chennai Central!')
            )
            self.stdout.write(f'Total votes: {total_votes}')
            
        except Constituency.DoesNotExist:
            self.stdout.write('Chennai Central constituency not found')
        except Exception as e:
            self.stdout.write(f'Error: {str(e)}')