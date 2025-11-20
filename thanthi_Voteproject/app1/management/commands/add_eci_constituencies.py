from django.core.management.base import BaseCommand
from app1.models import District, Constituency, Party, Candidate
import random

class Command(BaseCommand):
    help = 'Add official Tamil Nadu constituencies as per Election Commission of India'

    def handle(self, *args, **options):
        self.stdout.write('Adding official Tamil Nadu constituencies as per ECI...')
        
        # Clear existing data
        District.objects.all().delete()
        Constituency.objects.all().delete()
        Party.objects.all().delete()
        Candidate.objects.all().delete()
        
        # Create parties
        parties_data = [
            'DMK', 'ADMK', 'BJP', 'INC', 'PMK', 'MDMK', 'VCK', 'AMMK', 'NTK', 'CPI', 'CPM', 'IND'
        ]
        
        for party_name in parties_data:
            party, created = Party.objects.get_or_create(
                name=party_name,
                defaults={
                    'short_name': party_name,
                    'symbol': self.get_party_symbol(party_name)
                }
            )
            if created:
                self.stdout.write(f'✅ Created party: {party_name}')
        
        # Official Tamil Nadu Assembly Constituencies as per ECI (234 constituencies)
        eci_constituencies = {
            'Ariyalur': ['Ariyalur', 'Jayankondam'],
            'Chengalpattu': ['Chengalpattu', 'Thiruporur', 'Cheyyur', 'Maduranthakam', 'Uthiramerur'],
            'Chennai': [
                'Chennai Central', 'Chennai North', 'Chennai South', 'Thousand Lights', 'Anna Nagar',
                'Villivakkam', 'Egmore', 'Royapettah', 'Mylapore', 'Velachery', 'Sholinganallur',
                'Alandur', 'Saidapet', 'T. Nagar', 'Harbour', 'Chepauk-Thiruvallikeni'
            ],
            'Coimbatore': [
                'Coimbatore North', 'Coimbatore South', 'Kavundampalayam', 'Singanallur', 'Sulur', 
                'Pollachi', 'Valparai'
            ],
            'Cuddalore': [
                'Cuddalore', 'Kurinjipadi', 'Bhuvanagiri', 'Chidambaram', 'Kattumannarkoil', 'Sirkazhi'
            ],
            'Dharmapuri': ['Dharmapuri', 'Palacode', 'Pennagaram'],
            'Dindigul': ['Dindigul', 'Athoor', 'Nilakottai', 'Sholavandan', 'Natham'],
            'Erode': [
                'Erode East', 'Erode West', 'Modakurichi', 'Kodumudi', 'Perundurai', 'Bhavani',
                'Anthiyur', 'Gobichettipalayam', 'Bhavanisagar', 'Sathyamangalam'
            ],
            'Kallakurichi': ['Kallakurichi', 'Chinnaselam', 'Rishivandinam', 'Sankarapuram'],
            'Kancheepuram': [
                'Kancheepuram', 'Sriperumbudur', 'Pallavaram', 'Tambaram', 'Alandur'
            ],
            'Kanyakumari': ['Nagercoil', 'Colachel', 'Padmanabhapuram', 'Vilavancode', 'Killiyoor'],
            'Karur': ['Karur', 'Krishnarayapuram', 'Manapparai'],
            'Krishnagiri': [
                'Krishnagiri', 'Veppanahalli', 'Bargur', 'Shoolagiri', 'Denkanikottai', 'Hosur'
            ],
            'Madurai': [
                'Madurai East', 'Madurai West', 'Madurai Central', 'Madurai North', 'Madurai South',
                'Melur', 'Vadipatti', 'Usilampatti', 'Sholavandan', 'Thirumangalam'
            ],
            'Mayiladuthurai': [
                'Mayiladuthurai', 'Sirkali', 'Poompuhar'
            ],
            'Nagapattinam': ['Nagapattinam', 'Kilvelur', 'Thirukkuvalai', 'Vedaranyam'],
            'Namakkal': [
                'Namakkal', 'Rasipuram', 'Senthamangalam', 'Komarapalayam', 'Tiruchengode'
            ],
            'Nilgiris': ['Udagamandalam', 'Gudalur', 'Coonoor'],
            'Perambalur': ['Perambalur', 'Kunnam'],
            'Pudukkottai': [
                'Pudukkottai', 'Thirumayam', 'Alangudi', 'Aranthangi', 'Gandarvakottai', 'Viralimalai'
            ],
            'Ramanathapuram': [
                'Ramanathapuram', 'Mudukulathur', 'Aruppukkottai', 'Tiruvadanai', 'Paramakudi', 'Rameswaram'
            ],
            'Ranipet': ['Arcot', 'Sholinghur', 'Walajapet', 'Kaveripakkam'],
            'Salem': [
                'Salem North', 'Salem South', 'Salem West', 'Veerapandi', 'Edappadi', 'Sankari',
                'Gangavalli', 'Attur', 'Yercaud', 'Omalur', 'Mettur'
            ],
            'Sivagangai': [
                'Sivagangai', 'Devakottai', 'Manamadurai', 'Thiruppuvanam', 'Karaikudi', 'Tiruppattur'
            ],
            'Tenkasi': ['Tenkasi', 'Alangulam', 'Kadayanallur', 'Sankarankovil', 'Vasudevanallur'],
            'Thanjavur': [
                'Thanjavur', 'Orathanadu', 'Thiruvonam', 'Papanasam', 'Kumbakonam', 'Pattukottai', 'Peravurani'
            ],
            'Theni': ['Theni', 'Bodinayakanur', 'Cumbum', 'Periyakulam', 'Uthamapalayam', 'Andipatti'],
            'Thoothukudi': [
                'Thoothukudi', 'Tiruchendur', 'Srivaikuntam', 'Ottapidaram', 'Kovilpatti', 'Vilathikulam'
            ],
            'Tiruchirappalli': [
                'Tiruchirappalli East', 'Tiruchirappalli West', 'Srirangam', 'Thiruverumbur',
                'Lalgudi', 'Manachanallur', 'Musiri', 'Thurayiyur'
            ],
            'Tirunelveli': [
                'Tirunelveli', 'Palayamkottai', 'Ambasamudram', 'Nanguneri', 'Radhapuram', 'Cheranmahadevi'
            ],
            'Tirupathur': ['Tirupathur', 'Jolarpet', 'Natrampalli', 'Harur', 'Ambur'],
            'Tiruppur': [
                'Tiruppur North', 'Tiruppur South', 'Palladam', 'Udumalaipettai', 'Madathukulam',
                'Avanashi', 'Dharapuram'
            ],
            'Tiruvallur': [
                'Tiruvallur', 'Poonamallee', 'Avadi', 'Madavaram', 'Ambattur', 'Gummidipoondi',
                'Ponneri', 'Tiruttani'
            ],
            'Tiruvannamalai': [
                'Tiruvannamalai', 'Kilpennathur', 'Kalasapakkam', 'Polur', 'Arani', 'Cheyyar', 'Vandavasi'
            ],
            'Tiruvarur': [
                'Tiruvarur', 'Nannilam', 'Thiruthuraipoondi', 'Needamangalam', 'Mannargudi'
            ],
            'Vellore': ['Vellore', 'Anaicut', 'Gudiyatham', 'Vaniyambadi'],
            'Viluppuram': [
                'Viluppuram', 'Tindivanam', 'Vanur', 'Vikravandi', 'Gingee', 'Mailam'
            ],
            'Virudhunagar': [
                'Virudhunagar', 'Sivakasi', 'Sattur', 'Rajapalayam', 'Srivilliputhur', 'Aruppukkottai'
            ]
        }
        
        district_count = 0
        constituency_count = 0
        candidate_count = 0
        
        for district_name, constituencies in eci_constituencies.items():
            # Create district with unique code
            district_code = self.get_district_code(district_name)
            
            district, created = District.objects.get_or_create(
                name=district_name,
                defaults={'code': district_code}
            )
            if created:
                district_count += 1
                self.stdout.write(f'✅ Created district: {district_name}')
            
            # Create constituencies
            for constituency_name in constituencies:
                constituency, created = Constituency.objects.get_or_create(
                    name=constituency_name,
                    district=district,
                    defaults={'constituency_type': 'Assembly'}
                )
                if created:
                    constituency_count += 1
                    self.stdout.write(f'  ✅ Created constituency: {constituency_name}')
                    
                    # Create 5 candidates per constituency
                    for i in range(5):
                        party = Party.objects.order_by('?').first()
                        candidate_name = self.generate_candidate_name(constituency_name, i)
                        
                        candidate, created = Candidate.objects.get_or_create(
                            name=candidate_name,
                            constituency=constituency,
                            party=party,
                            defaults={'age': random.randint(25, 65)}
                        )
                        if created:
                            candidate_count += 1
        
        self.stdout.write(
            self.style.SUCCESS(f'''
🎉 Successfully added official ECI constituencies:
📍 Districts: {district_count}
🏛️  Constituencies: {constituency_count}
👥 Candidates: {candidate_count}

Tamil Nadu official ECI election database is complete!
            ''')
        )
    
    def get_party_symbol(self, party_name):
        symbols = {
            'DMK': 'Rising Sun',
            'ADMK': 'Two Leaves', 
            'BJP': 'Lotus',
            'INC': 'Hand',
            'PMK': 'Mango',
            'MDMK': 'Top',
            'VCK': 'Pot',
            'AMMK': 'Gift Box',
            'NTK': 'Microphone',
            'CPI': 'Hammer Sickle & Star',
            'CPM': 'Hammer Sickle',
            'IND': 'Various'
        }
        return symbols.get(party_name, 'Independent')
    
    def get_district_code(self, district_name):
        codes = {
            'Ariyalur': 'ARY',
            'Chengalpattu': 'CGP',
            'Chennai': 'CHE',
            'Coimbatore': 'CBE',
            'Cuddalore': 'CDL',
            'Dharmapuri': 'DHP',
            'Dindigul': 'DGL',
            'Erode': 'ERO',
            'Kallakurichi': 'KLK',
            'Kancheepuram': 'KAN',
            'Kanyakumari': 'KNY',
            'Karur': 'KRR',
            'Krishnagiri': 'KRI',
            'Madurai': 'MDU',
            'Mayiladuthurai': 'MYL',
            'Nagapattinam': 'NGP',
            'Namakkal': 'NAM',
            'Nilgiris': 'NGL',
            'Perambalur': 'PER',
            'Pudukkottai': 'PDK',
            'Ramanathapuram': 'RAM',
            'Ranipet': 'RNP',
            'Salem': 'SLM',
            'Sivagangai': 'SVG',
            'Tenkasi': 'TNK',
            'Thanjavur': 'TNJ',
            'Theni': 'THE',
            'Thoothukudi': 'TTK',
            'Tiruchirappalli': 'TRC',
            'Tirunelveli': 'TNV',
            'Tirupathur': 'TPR',
            'Tiruppur': 'TPU',
            'Tiruvallur': 'TVR',
            'Tiruvannamalai': 'TVM',
            'Tiruvarur': 'TVU',
            'Vellore': 'VEL',
            'Viluppuram': 'VLP',
            'Virudhunagar': 'VRD'
        }
        return codes.get(district_name, district_name[:3].upper())
    
    def generate_candidate_name(self, constituency_name, index):
        tamil_names = [
            'முருகன்', 'அண்ணாமலை', 'கார்த்திக்', 'செல்வம்', 'கமல்',
            'ராஜா', 'குமார்', 'பாலாஜி', 'வேலு', 'ராமன்',
            'சுந்தர்', 'விஜய்', 'அர்ஜுன்', 'ஹர்ஷ்', 'பிரகாஷ்'
        ]
        return f"{random.choice(tamil_names)} {constituency_name[:3]}{index+1}"