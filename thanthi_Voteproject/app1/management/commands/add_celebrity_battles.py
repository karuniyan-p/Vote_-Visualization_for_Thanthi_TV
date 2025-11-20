from django.core.management.base import BaseCommand
from django.db import models
from app1.models import District, Constituency, Party, Candidate, VoteEntry, VoteRound, CountingBatch, LiveResults
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    help = 'Add high-stakes vote battles for celebrity constituencies'

    def handle(self, *args, **options):
        self.stdout.write('Creating exciting celebrity battles...')
        
        # Focus on high-profile constituencies with celebrities
        celebrity_battles = [
            'Chennai Central',  # Kamal Hassan vs Rajinikanth
            'Chennai North',    # Suriya vs Karthi
            'T. Nagar',        # A.R. Rahman vs Ilaiyaraaja  
            'Coimbatore North', # Nayanthara vs Trisha
            'Madurai Central',  # Vishal vs Arya
        ]
        
        for const_name in celebrity_battles:
            try:
                constituency = Constituency.objects.get(name=const_name)
                self.create_exciting_battle(constituency)
                self.stdout.write(f'✅ Created exciting battle in {const_name}')
            except Constituency.DoesNotExist:
                self.stdout.write(f'❌ Constituency {const_name} not found')
        
        self.stdout.write(
            self.style.SUCCESS('🎬 Celebrity battles are ready for Thanthi TV!')
        )

    def create_exciting_battle(self, constituency):
        """Create a close, exciting battle between candidates"""
        candidates = list(Candidate.objects.filter(constituency=constituency))
        
        if len(candidates) < 2:
            return
        
        # Create a tight race with the top 2 candidates
        leading_candidate = candidates[0]
        runner_up = candidates[1]
        
        # Generate exciting, close vote counts
        base_votes = random.randint(45000, 55000)
        margin = random.randint(500, 2000)  # Very close margin
        
        # Update all rounds to show a tight race
        for batch_num in range(1, 9):  # 8 batches completed
            batch = CountingBatch.objects.filter(
                constituency=constituency,
                batch_number=batch_num
            ).first()
            
            if not batch:
                continue
            
            for round_num in range(batch.start_round, batch.end_round + 1):
                # Create tight competition each round
                lead_votes = random.randint(180, 220)
                runner_votes = random.randint(170, 210)
                
                # Sometimes runner-up takes the lead
                if random.random() < 0.3:
                    lead_votes, runner_votes = runner_votes, lead_votes
                
                # Update leading candidate
                vote_round = VoteRound.objects.filter(
                    constituency=constituency,
                    candidate=leading_candidate,
                    round_number=round_num
                ).first()
                
                if vote_round:
                    vote_round.votes_in_round = lead_votes
                    vote_round.save()
                
                # Update runner-up
                vote_round = VoteRound.objects.filter(
                    constituency=constituency,
                    candidate=runner_up,
                    round_number=round_num
                ).first()
                
                if vote_round:
                    vote_round.votes_in_round = runner_votes
                    vote_round.save()
                
                # Other candidates get fewer votes
                for candidate in candidates[2:]:
                    vote_round = VoteRound.objects.filter(
                        constituency=constituency,
                        candidate=candidate,
                        round_number=round_num
                    ).first()
                    
                    if vote_round:
                        vote_round.votes_in_round = random.randint(80, 120)
                        vote_round.save()
        
        # Update live results to show tight race
        self.update_tight_race_results(constituency, 112)  # 8 batches * 14 rounds
        
        # Update basic vote entries for close finish
        total_votes = random.randint(200000, 300000)
        
        # Leading candidate gets slightly more
        lead_percentage = random.uniform(0.35, 0.42)
        runner_percentage = lead_percentage - random.uniform(0.01, 0.03)  # Close margin
        
        # Update vote entries
        VoteEntry.objects.filter(
            constituency=constituency, 
            candidate=leading_candidate
        ).update(
            vote_count=int(total_votes * lead_percentage),
            vote_percentage=lead_percentage * 100,
            total_votes_in_constituency=total_votes
        )
        
        VoteEntry.objects.filter(
            constituency=constituency,
            candidate=runner_up
        ).update(
            vote_count=int(total_votes * runner_percentage),
            vote_percentage=runner_percentage * 100,
            total_votes_in_constituency=total_votes
        )

    def update_tight_race_results(self, constituency, up_to_round):
        """Update live results for tight race"""
        candidates = Candidate.objects.filter(constituency=constituency)
        
        for candidate in candidates:
            # Calculate cumulative votes
            total_votes = VoteRound.objects.filter(
                constituency=constituency,
                candidate=candidate,
                round_number__lte=up_to_round
            ).aggregate(total=models.Sum('votes_in_round'))['total'] or 0
            
            # Update live result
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