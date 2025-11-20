from django.core.management.base import BaseCommand
from app1.models import District, Constituency, Party, Candidate, VoteEntry

class Command(BaseCommand):
    help = 'Add TVK and NTK parties and update comprehensive vote data'

    def handle(self, *args, **options):
        self.stdout.write('Adding new parties and comprehensive vote data...')
        
        # Add new parties if they don't exist
        new_parties = [
            ('Tamilaga Vettri Kazhagam', 'TVK', 'Eagle'),
            ('Naam Tamilar Katchi', 'NTK', 'Flaming Torch'),
        ]
        
        for name, short_name, symbol in new_parties:
            party, created = Party.objects.get_or_create(
                short_name=short_name,
                defaults={'name': name, 'symbol': symbol}
            )
            if created:
                self.stdout.write(f'✓ Created party: {short_name} - {name}')
            else:
                self.stdout.write(f'• Party {short_name} already exists')
        
        # Clear existing vote data
        VoteEntry.objects.all().delete()
        self.stdout.write('Cleared existing vote data')
        
        # Comprehensive vote data with all major Tamil Nadu parties
        constituencies_vote_data = [
            {
                'name': 'Chennai Central',
                'votes': [
                    ('Raja Murugan', 'DMK', 48000),
                    ('Priya Devi', 'AIADMK', 42000),
                    ('Kumar Selvam', 'BJP', 15000),
                    ('TVK Candidate', 'TVK', 8000),  # We'll create this
                    ('NTK Candidate', 'NTK', 3000),  # We'll create this
                ]
            },
            {
                'name': 'Chennai North',
                'votes': [
                    ('Dr. Kamal Hassan', 'DMK', 55000),
                    ('Jayalalitha Kumari', 'AIADMK', 47000),
                    ('Annamalai Kumar', 'BJP', 18000),
                    ('TVK Leader', 'TVK', 12000),
                    ('NTK Leader', 'NTK', 5000),
                ]
            },
            {
                'name': 'Coimbatore North',
                'votes': [
                    ('Kavitha Rajesh', 'DMK', 41000),
                    ('Senthil Kumar', 'AIADMK', 45000),  # AIADMK wins here
                    ('Rajesh Mohan', 'BJP', 22000),
                    ('TVK Coimbatore', 'TVK', 7000),
                    ('NTK Coimbatore', 'NTK', 4000),
                ]
            },
            {
                'name': 'Madurai Central',
                'votes': [
                    ('Muthu Selvam', 'DMK', 49000),
                    ('Lakshmi Devi', 'AIADMK', 38000),
                    ('Suresh Babu', 'INC', 6000),
                    ('TVK Madurai', 'TVK', 9000),
                    ('NTK Madurai', 'NTK', 8000),
                ]
            }
        ]
        
        # Create missing candidates and add vote data
        total_entries = 0
        
        for const_data in constituencies_vote_data:
            try:
                constituency = Constituency.objects.get(name=const_data['name'])
                total_votes = sum([votes for name, party, votes in const_data['votes']])
                
                self.stdout.write(f'\n🏛️  {constituency.name} ({total_votes:,} total votes):')
                
                for candidate_name, party_short, vote_count in const_data['votes']:
                    try:
                        # Try to get existing candidate
                        candidate = Candidate.objects.filter(
                            name=candidate_name,
                            constituency=constituency
                        ).first()
                        
                        # If candidate doesn't exist, create them
                        if not candidate:
                            party = Party.objects.get(short_name=party_short)
                            candidate = Candidate.objects.create(
                                name=candidate_name,
                                party=party,
                                constituency=constituency,
                                age=45  # Default age
                            )
                            self.stdout.write(f'  + Created candidate: {candidate_name} ({party_short})')
                        
                        # Create vote entry
                        VoteEntry.objects.create(
                            constituency=constituency,
                            candidate=candidate,
                            vote_count=vote_count,
                            total_votes_in_constituency=total_votes,
                            entered_by=None
                        )
                        
                        percentage = (vote_count / total_votes) * 100
                        total_entries += 1
                        
                        winner_mark = "🏆" if vote_count == max([v for n, p, v in const_data['votes']]) else "  "
                        self.stdout.write(f'  {winner_mark} {candidate_name} ({party_short}): {vote_count:,} votes ({percentage:.1f}%)')
                        
                    except Party.DoesNotExist:
                        self.stdout.write(f'  ✗ Party {party_short} not found')
                    except Exception as e:
                        self.stdout.write(f'  ✗ Error with {candidate_name}: {str(e)}')
                
            except Constituency.DoesNotExist:
                self.stdout.write(f'✗ Constituency {const_data["name"]} not found')
        
        self.stdout.write(f'\n🎉 Successfully added {total_entries} vote entries!')
        
        # Show party-wise summary
        self.stdout.write('\n📊 Party-wise Performance Summary:')
        parties = ['DMK', 'AIADMK', 'BJP', 'TVK', 'NTK', 'INC']
        
        for party_short in parties:
            try:
                party_votes = VoteEntry.objects.filter(candidate__party__short_name=party_short)
                if party_votes.exists():
                    total_votes = sum([entry.vote_count for entry in party_votes])
                    constituencies_contested = party_votes.count()
                    wins = 0
                    
                    # Count wins (where this party got the highest votes in constituency)
                    for entry in party_votes:
                        max_votes_in_const = VoteEntry.objects.filter(
                            constituency=entry.constituency
                        ).order_by('-vote_count').first().vote_count
                        if entry.vote_count == max_votes_in_const:
                            wins += 1
                    
                    self.stdout.write(f'  🏛️  {party_short}: {total_votes:,} votes, {wins} wins, {constituencies_contested} constituencies')
            except:
                pass
        
        self.stdout.write('\n🌐 Visit http://127.0.0.1:8000/results/ to see the updated pie charts with all parties!')
        self.stdout.write('📱 The charts now include DMK, AIADMK, BJP, TVK, and NTK data!')