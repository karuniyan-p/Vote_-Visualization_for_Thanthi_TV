from django.core.management.base import BaseCommand
from django.db import models
from app1.models import District, Constituency, Party, Candidate, VoteEntry, VoteRound, CountingBatch, LiveResults
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    help = 'Add comprehensive vote data for all Thanthi TV constituencies'

    def handle(self, *args, **options):
        self.stdout.write('Adding comprehensive vote data for all constituencies...')
        
        # Get all constituencies
        constituencies = Constituency.objects.all()
        
        total_votes_added = 0
        constituencies_updated = 0
        
        for constituency in constituencies:
            self.stdout.write(f'Processing {constituency.name}...')
            
            # Add basic vote entries
            votes_added = self.add_basic_vote_entries(constituency)
            total_votes_added += votes_added
            
            # Add live round-wise data for more batches
            self.add_comprehensive_round_data(constituency)
            
            constituencies_updated += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully updated {constituencies_updated} constituencies '
                f'with {total_votes_added} vote entries!'
            )
        )

    def add_basic_vote_entries(self, constituency):
        """Add basic vote entries for results display"""
        candidates = Candidate.objects.filter(constituency=constituency)
        
        if not candidates.exists():
            return 0
        
        # Generate total votes for constituency (realistic range)
        total_constituency_votes = random.randint(150000, 350000)
        votes_added = 0
        
        # Calculate vote shares (some candidates get more votes)
        vote_shares = self.generate_realistic_vote_shares(len(candidates))
        
        for i, candidate in enumerate(candidates):
            vote_count = int(total_constituency_votes * vote_shares[i])
            vote_percentage = vote_shares[i] * 100
            
            # Create or update vote entry
            vote_entry, created = VoteEntry.objects.get_or_create(
                constituency=constituency,
                candidate=candidate,
                defaults={
                    'vote_count': vote_count,
                    'vote_percentage': vote_percentage,
                    'total_votes_in_constituency': total_constituency_votes
                }
            )
            
            if not created:
                vote_entry.vote_count = vote_count
                vote_entry.vote_percentage = vote_percentage
                vote_entry.total_votes_in_constituency = total_constituency_votes
                vote_entry.save()
            
            if created:
                votes_added += 1
        
        return votes_added

    def add_comprehensive_round_data(self, constituency):
        """Add round-wise vote data for 8 batches (112 rounds)"""
        candidates = Candidate.objects.filter(constituency=constituency)
        
        if not candidates.exists():
            return
        
        # Add data for batches 1-8 (112 rounds total)
        for batch_num in range(1, 9):
            # Create or get batch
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
                    # Generate votes with some candidates getting more than others
                    base_votes = self.get_candidate_base_votes(candidate)
                    votes = random.randint(base_votes - 50, base_votes + 100)
                    votes = max(0, votes)  # Ensure non-negative
                    
                    # Create or update vote round
                    vote_round, created = VoteRound.objects.get_or_create(
                        constituency=constituency,
                        candidate=candidate,
                        round_number=round_num,
                        defaults={'votes_in_round': votes}
                    )
                    
                    if not created:
                        vote_round.votes_in_round = votes
                        vote_round.save()
            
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
        
        # Get base votes from party popularity
        base = party_popularity.get(candidate.party.short_name, 120)
        
        # Add celebrity bonus for well-known names
        celebrity_names = [
            'Kamal Hassan', 'Rajinikanth', 'Vijay', 'Suriya', 'A.R. Rahman',
            'Nayanthara', 'Trisha', 'Mani Ratnam', 'Bharathiraja'
        ]
        
        if any(name in candidate.name for name in celebrity_names):
            base += 100  # Celebrity bonus
        
        return base

    def generate_realistic_vote_shares(self, num_candidates):
        """Generate realistic vote share distribution"""
        if num_candidates <= 1:
            return [1.0]
        
        # Generate random shares with some candidates getting more
        shares = []
        
        # Leading candidate gets 35-50%
        leading_share = random.uniform(0.35, 0.50)
        shares.append(leading_share)
        
        # Runner-up gets 25-35%
        if num_candidates > 1:
            runner_up_share = random.uniform(0.25, min(0.35, 1.0 - leading_share))
            shares.append(runner_up_share)
        
        # Distribute remaining among other candidates
        remaining = 1.0 - sum(shares)
        for i in range(num_candidates - len(shares)):
            if i == num_candidates - len(shares) - 1:
                # Last candidate gets whatever is left
                shares.append(remaining)
            else:
                # Random share of remaining
                share = random.uniform(0.02, remaining * 0.6)
                shares.append(share)
                remaining -= share
        
        # Normalize to ensure they sum to 1.0
        total = sum(shares)
        shares = [s / total for s in shares]
        
        return shares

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

        self.stdout.write(f'Updated live results for {constituency.name} up to round {up_to_round}')