from django.core.management.base import BaseCommand
from app1.models import District, Constituency, Party, Candidate
import random

class Command(BaseCommand):
    help = 'Add all Tamil Nadu districts and constituencies'

    def handle(self, *args, **options):
        self.stdout.write('Adding all Tamil Nadu districts and constituencies...')
        
        # All Tamil Nadu districts with their constituencies
        districts_data = {
            'Ariyalur': [
                'Ariyalur', 'Jayankondam', 'Andimadam'
            ],
            'Chengalpattu': [
                'Chengalpattu', 'Thiruporur', 'Cheyyur', 'Maduranthakam', 'Uthiramerur'
            ],
            'Chennai': [
                'Chennai Central', 'Chennai North', 'Chennai South', 'Thousand Lights', 
                'Anna Nagar', 'Villivakkam', 'Egmore', 'Royapettah', 'Mylapore', 
                'Velachery', 'Sholinganallur', 'Alandur', 'Saidapet', 'T. Nagar', 
                'Harbour', 'Chepauk-Thiruvallikeni', 'Kolathur', 'Thiru Vi Ka Nagar', 
                'Perambur', 'Tiruvottiyur', 'Dr. Radhakrishnan Nagar'
            ],
            'Coimbatore': [
                'Coimbatore North', 'Coimbatore South', 'Kavundampalayam', 'Singanallur',
                'Sulur', 'Pollachi', 'Valparai', 'Udumalaipettai', 'Madathukulam',
                'Kinathukadavu'
            ],
            'Cuddalore': [
                'Cuddalore', 'Kurinjipadi', 'Bhuvanagiri', 'Chidambaram', 'Kattumannarkoil',
                'Sirkazhi', 'Mayiladuthurai', 'Poompuhar', 'Kumbakonam', 'Papanasam',
                'Thiruvidaimarudur'
            ],
            'Dharmapuri': [
                'Dharmapuri', 'Palacode', 'Pennagaram', 'Mettur', 'Taramangalam',
                'Salem West', 'Salem North', 'Salem South', 'Omalur', 'Sankari'
            ],
            'Dindigul': [
                'Dindigul', 'Athoor', 'Nilakottai', 'Sholavandan', 'Madurai East',
                'Madurai Central', 'Madurai West', 'Madurai North', 'Madurai South',
                'Melur', 'Vadipatti', 'Sholavandan'
            ],
            'Erode': [
                'Erode East', 'Erode West', 'Modakurichi', 'Kodumudi', 'Perundurai',
                'Bhavani', 'Anthiyur', 'Gobichettipalayam', 'Bhavanisagar', 'Sathyamangalam'
            ],
            'Kallakurichi': [
                'Kallakurichi', 'Chinnaselam', 'Rishivandinam', 'Sankarapuram',
                'Ulundurpet', 'Nellikkuppam', 'Vridhachalam'
            ],
            'Kanchipuram': [
                'Kanchipuram', 'Sriperumbudur', 'Pallavaram', 'Tambaram', 'Alandur',
                'Cheyyur', 'Madurantakam', 'Uthiramerur'
            ],
            'Kanyakumari': [
                'Nagercoil', 'Colachel', 'Padmanabhapuram', 'Vilavancode', 'Killiyoor',
                'Thiruvattar'
            ],
            'Karur': [
                'Karur', 'Krishnarayapuram', 'Manapparai', 'Kulithalai'
            ],
            'Krishnagiri': [
                'Krishnagiri', 'Veppanahalli', 'Bargur', 'Shoolagiri', 'Denkanikottai',
                'Hosur', 'Thalli', 'Uthangarai'
            ],
            'Madurai': [
                'Madurai East', 'Madurai West', 'Madurai Central', 'Madurai North',
                'Madurai South', 'Melur', 'Vadipatti', 'Usilampatti', 'Sholavandan',
                'Thirumangalam', 'Periyakulam'
            ],
            'Mayiladuthurai': [
                'Mayiladuthurai', 'Sirkali', 'Poompuhar', 'Kumbakonam', 'Papanasam',
                'Thiruvidaimarudur', 'Needamangalam', 'Tiruvarur', 'Mannargudi',
                'Thiruthuraipoondi'
            ],
            'Nagapattinam': [
                'Nagapattinam', 'Kilvelur', 'Thirukkuvalai', 'Vedaranyam', 'Mayiladuthurai',
                'Sirkali', 'Poompuhar'
            ],
            'Namakkal': [
                'Namakkal', 'Rasipuram', 'Senthamangalam', 'Komarapalayam', 'Kumarapalayam',
                'Sankari', 'Tiruchengode'
            ],
            'Nilgiris': [
                'Udagamandalam', 'Gudalur', 'Coonoor', 'Kotagiri'
            ],
            'Perambalur': [
                'Perambalur', 'Kunnam', 'Alathur'
            ],
            'Pudukkottai': [
                'Pudukkottai', 'Thirumayam', 'Alangudi', 'Aranthangi', 'Gandarvakottai',
                'Viralimalai', 'Karambakudi'
            ],
            'Ramanathapuram': [
                'Ramanathapuram', 'Mudukulathur', 'Aruppukkottai', 'Tiruvadanai',
                'Paramakudi', 'Rameswaram', 'Kadaladi'
            ],
            'Ranipet': [
                'Arcot', 'Sholinghur', 'Walajapet', 'Kaveripakkam'
            ],
            'Salem': [
                'Salem North', 'Salem South', 'Salem West', 'Veerapandi', 'Edappadi',
                'Sankari', 'Gangavalli', 'Attur', 'Yercaud'
            ],
            'Sivaganga': [
                'Sivaganga', 'Devakottai', 'Manamadurai', 'Thiruppuvanam', 'Karaikudi',
                'Tiruppattur'
            ],
            'Tenkasi': [
                'Tenkasi', 'Alangulam', 'Kadayanallur', 'Sankarankovil', 'Vasudevanallur',
                'Sivagiri'
            ],
            'Thanjavur': [
                'Thanjavur', 'Orathanadu', 'Thiruvonam', 'Papanasam', 'Kumbakonam',
                'Pattukottai', 'Peravurani'
            ],
            'Theni': [
                'Theni', 'Bodinayakanur', 'Cumbum', 'Periyakulam', 'Uthamapalayam',
                'Andipatti'
            ],
            'Thoothukudi': [
                'Thoothukudi', 'Tiruchendur', 'Srivaikuntam', 'Ottapidaram', 'Kovilpatti',
                'Sankarankovil', 'Vasudevanallur'
            ],
            'Tiruchirappalli': [
                'Tiruchirappalli East', 'Tiruchirappalli West', 'Srirangam', 'Thiruverumbur',
                'Lalgudi', 'Manachanallur', 'Musiri', 'Thurayiyur'
            ],
            'Tirunelveli': [
                'Tirunelveli', 'Palayamkottai', 'Ambasamudram', 'Nanguneri', 'Radhapuram',
                'Cheranmahadevi', 'Alangulam'
            ],
            'Tirupathur': [
                'Tirupathur', 'Jolarpet', 'Natrampalli', 'Harur', 'Ambur'
            ],
            'Tiruppur': [
                'Tiruppur North', 'Tiruppur South', 'Palladam', 'Udumalaipettai',
                'Madathukulam', 'Avanashi', 'Dharapuram'
            ],
            'Tiruvallur': [
                'Tiruvallur', 'Poonamallee', 'Avadi', 'Madavaram', 'Ambattur', 'Gummidipoondi',
                'Ponneri', 'Tiruttani', 'Pallipattu'
            ],
            'Tiruvannamalai': [
                'Tiruvannamalai', 'Kilpennathur', 'Kalasapakkam', 'Polur', 'Arani',
                'Cheyyar', 'Vandavasi'
            ],
            'Tiruvarur': [
                'Tiruvarur', 'Nannilam', 'Thiruthuraipoondi', 'Needamangalam', 'Mannargudi',
                'Thirukkuvalai'
            ],
            'Vellore': [
                'Vellore', 'Anaicut', 'Gudiyatham', 'Vaniyambadi', 'Ambur', 'Jolarpet'
            ],
            'Viluppuram': [
                'Viluppuram', 'Tindivanam', 'Vanur', 'Vikravandi', 'Gingee', 'Mailam',
                'Rishivandinam', 'Sankarapuram'
            ],
            'Virudhunagar': [
                'Virudhunagar', 'Sivakasi', 'Sattur', 'Rajapalayam', 'Srivilliputhur',
                'Aruppukkottai', 'Tiruchuli'
            ]
        }

        # Get or create parties
        parties_data = [
            ('DMK', 'Dravida Munnetra Kazhagam', 'Rising Sun'),
            ('ADMK', 'All India Anna Dravida Munnetra Kazhagam', 'Two Leaves'),
            ('BJP', 'Bharatiya Janata Party', 'Lotus'),
            ('INC', 'Indian National Congress', 'Hand'),
            ('PMK', 'Pattali Makkal Katchi', 'Mango'),
            ('MDMK', 'Marumalarchi Dravida Munnetra Kazhagam', 'Top'),
            ('VCK', 'Viduthalai Chiruthaigal Katchi', 'Pot'),
            ('AMMK', 'Amma Makkal Munnetra Kazhagam', 'Gift Box'),
            ('NTK', 'Naam Tamilar Katchi', 'Farmer Ploughing'),
            ('CPI', 'Communist Party of India', 'Sheaves of Corn'),
            ('CPM', 'Communist Party of India (Marxist)', 'Hammer & Sickle'),
            ('IND', 'Independent', 'Various')
        ]

        parties = {}
        for short_name, full_name, symbol in parties_data:
            party, created = Party.objects.get_or_create(
                short_name=short_name,
                defaults={'name': full_name, 'symbol': symbol}
            )
            parties[short_name] = party
            if created:
                self.stdout.write(f'✅ Created party: {short_name}')

        # Popular Tamil names for candidates
        tamil_names = [
            'Murugan', 'Selvam', 'Kumar', 'Raman', 'Krishnan', 'Raj', 'Balu', 'Senthil',
            'Karthik', 'Arun', 'Suresh', 'Ganesh', 'Manoj', 'Prakash', 'Siva', 'Vinod',
            'Deepak', 'Ashok', 'Ramesh', 'Mahesh', 'Rajesh', 'Dinesh', 'Naresh', 'Sunil',
            'Anand', 'Vijay', 'Ajay', 'Sanjay', 'Ravi', 'Pradeep', 'Santosh', 'Mohan',
            'Rohan', 'Sohan', 'Arjun', 'Varun', 'Tarun', 'Kiran', 'Pavan', 'Chandan',
            'Madan', 'Nandan', 'Shyam', 'Ram', 'Govind', 'Mukesh', 'Lokesh', 'Yogesh'
        ]

        district_count = 0
        constituency_count = 0
        candidate_count = 0

        for district_name, constituencies in districts_data.items():
            # Create district with unique code
            district_code = district_name.upper()[:3]
            # Handle duplicate codes
            if district_name == "Chengalpattu":
                district_code = "CGP"
            elif district_name == "Chennai":
                district_code = "CHE"
            elif district_name == "Coimbatore":
                district_code = "CBE"
            elif district_name == "Cuddalore":
                district_code = "CDL"
            elif district_name == "Dharmapuri":
                district_code = "DHP"
            elif district_name == "Dindigul":
                district_code = "DGL"
            elif district_name == "Erode":
                district_code = "ERO"
            elif district_name == "Kallakurichi":
                district_code = "KAL"
            elif district_name == "Kanyakumari":
                district_code = "KNY"
            elif district_name == "Karur":
                district_code = "KRR"
            elif district_name == "Krishnagiri":
                district_code = "KRI"
            elif district_name == "Madurai":
                district_code = "MDU"
            elif district_name == "Mayiladuthurai":
                district_code = "MYL"
            elif district_name == "Nagapattinam":
                district_code = "NGP"
            elif district_name == "Nilgiris":
                district_code = "NGL"
            elif district_name == "Perambalur":
                district_code = "PER"
            elif district_name == "Ramanathapuram":
                district_code = "RAM"
            elif district_name == "Ranipet":
                district_code = "RNP"
            elif district_name == "Salem":
                district_code = "SLM"
            elif district_name == "Sivagangai":
                district_code = "SVG"
            elif district_name == "Tenkasi":
                district_code = "TNK"
            elif district_name == "Thanjavur":
                district_code = "TNJ"
            elif district_name == "Theni":
                district_code = "THE"
            elif district_name == "Thoothukudi":
                district_code = "TTK"
            elif district_name == "Tiruchirappalli":
                district_code = "TRC"
            elif district_name == "Tirunelveli":
                district_code = "TNV"
            elif district_name == "Tirupathur":
                district_code = "TPR"
            elif district_name == "Tiruppur":
                district_code = "TPU"
            elif district_name == "Tiruvallur":
                district_code = "TVR"
            elif district_name == "Tiruvannamalai":
                district_code = "TVM"
            elif district_name == "Tiruvarur":
                district_code = "TVU"
            elif district_name == "Vellore":
                district_code = "VEL"
            elif district_name == "Viluppuram":
                district_code = "VLP"
            elif district_name == "Virudhunagar":
                district_code = "VRD"
            
            # Create or get district
            district, created = District.objects.get_or_create(
                name=district_name,
                defaults={'code': district_code}
            )
            if created:
                district_count += 1
                self.stdout.write(f'✅ Created district: {district_name}')

            # Create constituencies for this district
            for constituency_name in constituencies:
                constituency, created = Constituency.objects.get_or_create(
                    name=constituency_name,
                    district=district,
                    defaults={'constituency_type': 'Assembly'}
                )
                if created:
                    constituency_count += 1
                    self.stdout.write(f'  ✅ Created constituency: {constituency_name}')

                    # Create 4-5 candidates for each constituency
                    party_list = list(parties.keys())
                    selected_parties = random.sample(party_list, min(5, len(party_list)))
                    
                    for i, party_code in enumerate(selected_parties):
                        candidate_name = f"{random.choice(tamil_names)} {random.choice(['Kumar', 'Raj', 'Das', 'Singh', 'Sharma'])}"
                        
                        candidate, created = Candidate.objects.get_or_create(
                            name=candidate_name,
                            constituency=constituency,
                            party=parties[party_code],
                            defaults={'age': random.randint(30, 70)}
                        )
                        if created:
                            candidate_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎉 Successfully added:\n'
                f'📍 Districts: {district_count}\n'
                f'🏛️  Constituencies: {constituency_count}\n'
                f'👥 Candidates: {candidate_count}\n'
                f'\nTamil Nadu election database is complete!'
            )
        )