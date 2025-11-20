from django.core.management.base import BaseCommand
from app1.models import Constituency, Candidate, VoteEntry
import random

class Command(BaseCommand):
    help = 'Add sample vote data for Chennai constituencies'

    def handle(self, *args, **options):
        self.stdout.write('Adding sample vote data for Chennai constituencies...')
        
        # Chennai constituencies to add data for
        chennai_constituencies = [
            'Thousand Lights',
            'Anna Nagar', 
            'Egmore',
            'Harbour'
        ]
        
        total_entries = 0
        
        for const_name in chennai_constituencies:
            try:
                constituency = Constituency.objects.get(name=const_name, district__name='Chennai')
                
                # Skip if already has vote data
                if VoteEntry.objects.filter(constituency=constituency).exists():
                    self.stdout.write(f'  • {const_name} already has vote data')
                    continue
                
                candidates = list(Candidate.objects.filter(constituency=constituency))
                
                if len(candidates) < 3:
                    self.stdout.write(f'  ✗ {const_name} has insufficient candidates')
                    continue
                
                # Generate realistic Chennai vote data
                base_total_votes = random.randint(90000, 140000)
                
                # Chennai-specific vote patterns (DMK vs AIADMK competition)
                vote_data = []
                
                for candidate in candidates:
                    party = candidate.party.short_name
                    
                    if party == 'DMK':
                        percentage = random.uniform(0.35, 0.45)  # DMK strong in Chennai
                    elif party == 'AIADMK':
                        percentage = random.uniform(0.25, 0.35)  # AIADMK competitive
                    elif party == 'BJP':
                        percentage = random.uniform(0.08, 0.18)  # BJP moderate presence
                    elif party == 'TVK':
                        percentage = random.uniform(0.06, 0.12)  # TVK emerging
                    elif party == 'NTK':
                        percentage = random.uniform(0.03, 0.08)  # NTK smaller presence
                    elif party == 'INC':
                        percentage = random.uniform(0.02, 0.06)  # Congress limited
                    else:
                        percentage = random.uniform(0.01, 0.05)  # Others small
                    
                    vote_data.append((candidate, percentage))
                
                # Normalize percentages
                total_percentage = sum([p for c, p in vote_data])
                vote_data = [(candidate, percentage/total_percentage) for candidate, percentage in vote_data]
                
                # Calculate vote counts
                vote_counts = []
                total_assigned = 0
                
                for i, (candidate, percentage) in enumerate(vote_data[:-1]):
                    votes = int(base_total_votes * percentage)
                    vote_counts.append((candidate, votes))
                    total_assigned += votes
                
                # Last candidate gets remaining votes
                remaining_votes = base_total_votes - total_assigned
                vote_counts.append((vote_data[-1][0], remaining_votes))
                
                # Sort by votes descending
                vote_counts.sort(key=lambda x: x[1], reverse=True)
                
                self.stdout.write(f'\n🏛️  {const_name} (Chennai) - {base_total_votes:,} total votes:')
                
                # Create vote entries
                for i, (candidate, vote_count) in enumerate(vote_counts):
                    percentage = (vote_count / base_total_votes) * 100
                    
                    VoteEntry.objects.create(
                        constituency=constituency,
                        candidate=candidate,
                        vote_count=vote_count,
                        total_votes_in_constituency=base_total_votes,
                        entered_by=None
                    )
                    
                    total_entries += 1
                    
                    winner_mark = "🏆" if i == 0 else "  "
                    self.stdout.write(f'  {winner_mark} {candidate.name} ({candidate.party.short_name}): {vote_count:,} votes ({percentage:.1f}%)')
                
            except Constituency.DoesNotExist:
                self.stdout.write(f'  ✗ {const_name} constituency not found')
            except Exception as e:
                self.stdout.write(f'  ✗ Error processing {const_name}: {str(e)}')
        
        self.stdout.write(f'\n🎉 Successfully added {total_entries} Chennai vote entries!')
        
        # Show Chennai summary
        chennai_constituencies_with_votes = Constituency.objects.filter(
            district__name='Chennai',
            id__in=VoteEntry.objects.values_list('constituency_id', flat=True).distinct()
        )
        
        self.stdout.write(f'\n🏛️  Chennai Summary ({chennai_constituencies_with_votes.count()} constituencies with data):')
        
        chennai_party_summary = {}
        chennai_votes = VoteEntry.objects.filter(constituency__district__name='Chennai')
        
        for vote in chennai_votes.select_related('candidate__party'):
            party = vote.candidate.party.short_name
            if party not in chennai_party_summary:
                chennai_party_summary[party] = {'votes': 0, 'wins': 0}
            
            chennai_party_summary[party]['votes'] += vote.vote_count
            
            # Check if winner
            max_votes = VoteEntry.objects.filter(
                constituency=vote.constituency
            ).order_by('-vote_count').first().vote_count
            
            if vote.vote_count == max_votes:
                chennai_party_summary[party]['wins'] += 1
        
        for party, data in sorted(chennai_party_summary.items(), key=lambda x: x[1]['votes'], reverse=True):
            self.stdout.write(f'  • {party}: {data["votes"]:,} votes, {data["wins"]} wins')
        
        # Overall summary
        total_constituencies_with_votes = Constituency.objects.filter(
            id__in=VoteEntry.objects.values_list('constituency_id', flat=True).distinct()
        ).count()
        
        total_vote_entries = VoteEntry.objects.count()
        
        self.stdout.write(f'\n📊 Overall Summary:')
        self.stdout.write(f'  🗳️  Total constituencies with vote data: {total_constituencies_with_votes}')
        self.stdout.write(f'  📝 Total vote entries: {total_vote_entries}')
        self.stdout.write(f'\n🌐 Visit http://127.0.0.1:8000/summary/ to see all results!')
        self.stdout.write(f'📊 Visit http://127.0.0.1:8000/results/ to see constituency-wise pie charts!')