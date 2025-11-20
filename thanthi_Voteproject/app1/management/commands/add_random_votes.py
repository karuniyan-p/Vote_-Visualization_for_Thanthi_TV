from django.core.management.base import BaseCommand
from app1.models import Constituency, Candidate, VoteEntry, Party
import random

class Command(BaseCommand):
    help = 'Add realistic random vote data for multiple constituencies'

    def handle(self, *args, **options):
        self.stdout.write('Adding realistic random vote data...')
        
        # Get constituencies that don't have vote data yet
        constituencies_without_votes = []
        all_constituencies = Constituency.objects.all()
        
        for constituency in all_constituencies:
            if not VoteEntry.objects.filter(constituency=constituency).exists():
                candidates = Candidate.objects.filter(constituency=constituency)
                if candidates.count() >= 3:  # Only add for constituencies with enough candidates
                    constituencies_without_votes.append(constituency)
        
        # Select 10 random constituencies to add vote data
        selected_constituencies = random.sample(
            constituencies_without_votes, 
            min(10, len(constituencies_without_votes))
        )
        
        total_entries = 0
        
        for constituency in selected_constituencies:
            candidates = list(Candidate.objects.filter(constituency=constituency))
            
            # Generate realistic vote distribution
            base_total_votes = random.randint(80000, 150000)
            
            # Create vote distribution with some realistic patterns
            vote_distribution = []
            
            # Major parties typically get more votes
            major_parties = ['DMK', 'AIADMK', 'BJP']
            
            for i, candidate in enumerate(candidates):
                if candidate.party.short_name in major_parties:
                    # Major parties get 20-50% of votes
                    base_percentage = random.uniform(0.20, 0.50)
                elif candidate.party.short_name in ['TVK', 'NTK', 'INC']:
                    # Medium parties get 5-20% of votes
                    base_percentage = random.uniform(0.05, 0.20)
                else:
                    # Smaller parties get 1-10% of votes
                    base_percentage = random.uniform(0.01, 0.10)
                
                vote_distribution.append(base_percentage)
            
            # Normalize to ensure total is 100%
            total_percentage = sum(vote_distribution)
            vote_distribution = [v/total_percentage for v in vote_distribution]
            
            # Calculate actual vote counts
            vote_counts = []
            total_assigned = 0
            
            for i, percentage in enumerate(vote_distribution[:-1]):
                votes = int(base_total_votes * percentage)
                vote_counts.append(votes)
                total_assigned += votes
            
            # Last candidate gets remaining votes
            remaining_votes = base_total_votes - total_assigned
            vote_counts.append(remaining_votes)
            
            # Shuffle to randomize who gets what (except we'll sort later)
            candidate_votes = list(zip(candidates, vote_counts))
            candidate_votes.sort(key=lambda x: x[1], reverse=True)  # Sort by votes descending
            
            # Create vote entries
            self.stdout.write(f'\n🏛️  {constituency.name} ({constituency.district.name}) - {base_total_votes:,} total votes:')
            
            for i, (candidate, vote_count) in enumerate(candidate_votes):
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
        
        self.stdout.write(f'\n🎉 Successfully added {total_entries} vote entries across {len(selected_constituencies)} constituencies!')
        
        # Show updated summary
        constituencies_with_votes = Constituency.objects.filter(
            id__in=VoteEntry.objects.values_list('constituency_id', flat=True).distinct()
        ).count()
        
        total_vote_entries = VoteEntry.objects.count()
        
        self.stdout.write(f'\n📊 Updated Summary:')
        self.stdout.write(f'  🗳️  Constituencies with vote data: {constituencies_with_votes}')
        self.stdout.write(f'  📝 Total vote entries: {total_vote_entries}')
        
        # Party-wise summary across all constituencies
        self.stdout.write(f'\n🏛️  Updated Party Performance:')
        party_summary = {}
        
        for vote in VoteEntry.objects.select_related('candidate__party', 'constituency'):
            party = vote.candidate.party.short_name
            if party not in party_summary:
                party_summary[party] = {'votes': 0, 'wins': 0, 'constituencies': set()}
            
            party_summary[party]['votes'] += vote.vote_count
            party_summary[party]['constituencies'].add(vote.constituency.id)
            
            # Check if this is a winning candidate
            max_votes = VoteEntry.objects.filter(
                constituency=vote.constituency
            ).order_by('-vote_count').first().vote_count
            
            if vote.vote_count == max_votes:
                party_summary[party]['wins'] += 1
        
        # Display party summary
        for party, data in sorted(party_summary.items(), key=lambda x: x[1]['votes'], reverse=True):
            constituencies_count = len(data['constituencies'])
            win_rate = (data['wins'] / constituencies_count * 100) if constituencies_count > 0 else 0
            self.stdout.write(f'  • {party}: {data["votes"]:,} votes, {data["wins"]} wins, {constituencies_count} constituencies ({win_rate:.1f}% win rate)')
        
        self.stdout.write(f'\n🌐 Visit http://127.0.0.1:8000/summary/ to see all results!')
        self.stdout.write(f'📊 Visit http://127.0.0.1:8000/results/ to see detailed pie charts!')