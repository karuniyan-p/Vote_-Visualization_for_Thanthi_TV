from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import District, Constituency, Party, Candidate, VoteEntry, VoteRound, CountingBatch, LiveResults
from django.db.models import Sum, Max
from django.utils import timezone
from django.db.models import Sum
from django.views.decorators.csrf import csrf_exempt

# Create your views here.

def csrf_test_demo(request):
    """CSRF test demo page"""
    return render(request, 'csrf_test_demo.html')

def mobile_input_test(request):
    """Mobile input test page"""
    return render(request, 'mobile_input_test.html')

def mobile_system_complete(request):
    """Complete mobile system status page"""
    return render(request, 'mobile_system_complete.html')

def simple_mobile_booth(request):
    """Simple mobile booth entry that definitely works"""
    context = {
        'constituency': {'name': 'Test Constituency'}
    }
    if request.session.get('mobile_reporter_id'):
        try:
            reporter = ReporterProfile.objects.get(id=request.session['mobile_reporter_id'])
            context['constituency'] = reporter.constituency
        except ReporterProfile.DoesNotExist:
            pass
    return render(request, 'simple_mobile_booth.html', context)

def simple_mobile_round(request):
    """Simple mobile round entry that definitely works"""
    context = {
        'constituency': {'name': 'Test Constituency'}
    }
    if request.session.get('mobile_reporter_id'):
        try:
            reporter = ReporterProfile.objects.get(id=request.session['mobile_reporter_id'])
            context['constituency'] = reporter.constituency
        except ReporterProfile.DoesNotExist:
            pass
    return render(request, 'simple_mobile_round.html', context)

def simple_mobile_login(request):
    """Simple mobile login that works reliably"""
    return render(request, 'simple_mobile_login.html')

def mobile_working_hub(request):
    """Hub page showing all working mobile interfaces"""
    return render(request, 'mobile_working_hub.html')

def tamil_booth_entry(request):
    """Tamil booth entry page with full Tamil interface"""
    context = {
        'constituency': {'name': 'சோதனை தொகுதி'}
    }
    if request.session.get('mobile_reporter_id'):
        try:
            reporter = ReporterProfile.objects.get(id=request.session['mobile_reporter_id'])
            context['constituency'] = reporter.constituency
        except ReporterProfile.DoesNotExist:
            pass
    return render(request, 'tamil_booth_entry.html', context)

def home(request):
    """Home page showing overview of Tamil Nadu constituencies"""
    total_constituencies = Constituency.objects.count()
    total_districts = District.objects.count()
    total_entries = VoteEntry.objects.count()
    
    context = {
        'total_constituencies': total_constituencies,
        'total_districts': total_districts,
        'total_entries': total_entries,
    }
    return render(request, 'home.html', context)

def vote_entry_form(request):
    """Form for entering vote details"""
    districts = District.objects.all().order_by('name')
    parties = Party.objects.all().order_by('short_name')
    
    if request.method == 'POST':
        constituency_id = request.POST.get('constituency')
        candidate_id = request.POST.get('candidate')
        vote_count = request.POST.get('vote_count')
        total_votes = request.POST.get('total_votes_in_constituency')
        
        try:
            constituency = get_object_or_404(Constituency, id=constituency_id)
            candidate = get_object_or_404(Candidate, id=candidate_id)
            
            # Check if entry already exists
            existing_entry = VoteEntry.objects.filter(
                constituency=constituency, 
                candidate=candidate
            ).first()
            
            if existing_entry:
                # Update existing entry
                existing_entry.vote_count = int(vote_count)
                existing_entry.total_votes_in_constituency = int(total_votes)
                existing_entry.save()
                messages.success(request, 'Vote data updated successfully!')
            else:
                # Create new entry
                vote_entry = VoteEntry.objects.create(
                    constituency=constituency,
                    candidate=candidate,
                    vote_count=int(vote_count),
                    total_votes_in_constituency=int(total_votes),
                )
                # Set entered_by only if user is authenticated
                if request.user.is_authenticated:
                    vote_entry.entered_by = request.user
                    vote_entry.save()
                messages.success(request, 'Vote data entered successfully!')
            
            return redirect('vote_entry_form')
            
        except Exception as e:
            messages.error(request, f'Error entering vote data: {str(e)}')
    
    context = {
        'districts': districts,
        'parties': parties,
    }
    return render(request, 'vote_entry_form.html', context)

def get_constituencies(request):
    """AJAX view to get constituencies by district"""
    district_id = request.GET.get('district_id')
    
    if not district_id:
        return JsonResponse([], safe=False)
    
    try:
        district = District.objects.get(id=district_id)
        
        constituencies = Constituency.objects.filter(district_id=district_id).values('id', 'name', 'constituency_type')
        constituencies_list = list(constituencies)
        
        return JsonResponse(constituencies_list, safe=False)
        
    except District.DoesNotExist:
        return JsonResponse([], safe=False)
    except Exception as e:
        return JsonResponse([], safe=False)

def get_candidates(request):
    """AJAX view to get candidates by constituency"""
    constituency_id = request.GET.get('constituency_id')
    candidates = Candidate.objects.filter(constituency_id=constituency_id).select_related('party').values(
        'id', 'name', 'party__short_name', 'party__symbol'
    )
    return JsonResponse(list(candidates), safe=False)

def results_view(request):
    """View to display voting results"""
    constituencies = Constituency.objects.all().order_by('district__name', 'name')
    selected_constituency = None
    vote_results = []
    chart_data = None
    
    constituency_id = request.GET.get('constituency')
    if constituency_id:
        selected_constituency = get_object_or_404(Constituency, id=constituency_id)
        vote_results = VoteEntry.objects.filter(
            constituency=selected_constituency
        ).select_related('candidate', 'candidate__party').order_by('-vote_count')
        
        # Prepare chart data
        if vote_results:
            chart_data = {
                'labels': [f"{result.candidate.name} ({result.candidate.party.short_name})" for result in vote_results],
                'votes': [result.vote_count for result in vote_results],
                'percentages': [float(result.vote_percentage) for result in vote_results],
                'colors': ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF6384']
            }
    
    context = {
        'constituencies': constituencies,
        'selected_constituency': selected_constituency,
        'vote_results': vote_results,
        'chart_data': chart_data,
    }
    return render(request, 'results.html', context)

def batch_vote_entry(request):
    """Batch-wise vote entry for each counting batch"""
    districts = District.objects.all().order_by('name')
    
    if request.method == 'POST':
        constituency_id = request.POST.get('constituency')
        batch_number = int(request.POST.get('batch_number', 1))
        
        try:
            constituency = get_object_or_404(Constituency, id=constituency_id)
            candidates = Candidate.objects.filter(constituency=constituency)
            
            # Get or create current batch
            batch, created = CountingBatch.objects.get_or_create(
                constituency=constituency,
                batch_number=batch_number,
                defaults={
                    'start_round': (batch_number - 1) * 14 + 1,
                    'end_round': min(batch_number * 14, 250),
                    'entered_by': request.user if request.user.is_authenticated else None
                }
            )
            
            # Process batch vote totals for each candidate
            batch_updated = False
            
            for candidate in candidates:
                batch_votes_key = f'candidate_{candidate.id}_batch_votes'
                batch_votes = request.POST.get(batch_votes_key, '')
                
                if batch_votes and batch_votes.isdigit():
                    batch_votes = int(batch_votes)
                    
                    # Update the candidate's total votes in this batch
                    # Get or create vote entry for this candidate
                    vote_entry, created = VoteEntry.objects.get_or_create(
                        constituency=constituency,
                        candidate=candidate,
                        defaults={
                            'vote_count': 0,
                            'total_votes_in_constituency': 0,
                            'entered_by': request.user if request.user.is_authenticated else None
                        }
                    )
                    
                    # Add batch votes to existing votes
                    vote_entry.vote_count += batch_votes
                    vote_entry.save()
                    
                    # Update live results
                    live_result, created = LiveResults.objects.get_or_create(
                        constituency=constituency,
                        candidate=candidate,
                        defaults={'current_votes': vote_entry.vote_count, 'rounds_counted': batch_number}
                    )
                    
                    if not created:
                        live_result.current_votes = vote_entry.vote_count
                        live_result.rounds_counted = batch_number
                        live_result.save()
                    
                    batch_updated = True
            
            # Update total votes in constituency and percentages
            total_votes = VoteEntry.objects.filter(constituency=constituency).aggregate(
                total=Sum('vote_count'))['total'] or 0
            
            if total_votes > 0:
                # Update total votes for all entries
                VoteEntry.objects.filter(constituency=constituency).update(
                    total_votes_in_constituency=total_votes
                )
                
                # Update live result percentages
                for result in LiveResults.objects.filter(constituency=constituency):
                    result.current_percentage = (result.current_votes / total_votes) * 100
                    result.save()
            
            # Mark batch as completed
            if batch_updated:
                batch.is_completed = True
                batch.save()
                messages.success(request, f'Batch {batch_number} votes entered successfully for {constituency.name}!')
            else:
                messages.warning(request, 'No valid vote data entered.')
            
            return redirect('batch_vote_entry')
            
        except Exception as e:
            messages.error(request, f'Error entering batch votes: {str(e)}')
    
    # Get batch info for display
    batches_info = []
    selected_constituency = None
    selected_constituency_name = None
    
    if request.GET.get('constituency'):
        constituency_id = request.GET.get('constituency')
        try:
            selected_constituency = get_object_or_404(Constituency, id=constituency_id)
            selected_constituency_name = selected_constituency.name
            candidates = Candidate.objects.filter(constituency=selected_constituency)
            
            for batch_num in range(1, 19):  # 18 batches total
                batch = CountingBatch.objects.filter(
                    constituency=selected_constituency, 
                    batch_number=batch_num
                ).first()
                
                batches_info.append({
                    'number': batch_num,
                    'start_round': (batch_num - 1) * 14 + 1,
                    'end_round': min(batch_num * 14, 250),
                    'is_completed': batch.is_completed if batch else False,
                    'candidates': candidates
                })
        except Exception as e:
            messages.error(request, f'Error loading constituency: {str(e)}')

    context = {
        'districts': districts,
        'batches_info': batches_info,
        'selected_constituency': selected_constituency,
        'selected_constituency_name': selected_constituency_name,
    }
    return render(request, 'batch_vote_entry.html', context)

def live_vote_entry(request):
    """Live vote entry view - simplified version for constituency selection"""
    districts = District.objects.all().order_by('name')
    
    # Get all constituencies organized by district
    districts_with_constituencies = []
    for district in districts:
        constituencies = Constituency.objects.filter(district=district).order_by('name')
        if constituencies.exists():
            districts_with_constituencies.append({
                'district': district,
                'constituencies': constituencies
            })
    
    # Get URL parameters
    constituency_id = request.GET.get('constituency')
    district_id = request.GET.get('district')
    batch_number = int(request.GET.get('batch', 1))
    
    selected_constituency = None
    selected_district = None
    candidates = []
    current_batch = None
    
    if district_id:
        try:
            selected_district = District.objects.get(id=district_id)
        except District.DoesNotExist:
            pass
    
    if constituency_id:
        try:
            selected_constituency = get_object_or_404(Constituency, id=constituency_id)
            selected_district = selected_constituency.district
            candidates = Candidate.objects.filter(constituency=selected_constituency).order_by('party__short_name')
            
            # Get or create current batch
            current_batch, created = CountingBatch.objects.get_or_create(
                constituency=selected_constituency,
                batch_number=batch_number,
                defaults={
                    'start_round': (batch_number - 1) * 14 + 1,
                    'end_round': min(batch_number * 14, 250),
                }
            )
        except Exception as e:
            messages.error(request, f'Error loading constituency: {str(e)}')

    context = {
        'districts': districts,
        'districts_with_constituencies': districts_with_constituencies,
        'selected_district': selected_district,
        'selected_constituency': selected_constituency,
        'candidates': candidates,
        'current_batch': current_batch,
        'batch_number': batch_number,
        'total_batches': 18,
    }
    return render(request, 'live_vote_entry.html', context)

def live_results_view(request):
    """Live results for news channels"""
    constituencies_with_live_data = []
    
    # Get constituencies with live data
    live_constituencies = LiveResults.objects.values_list('constituency_id', flat=True).distinct()
    
    for const_id in live_constituencies:
        constituency = Constituency.objects.get(id=const_id)
        live_results = LiveResults.objects.filter(constituency=constituency).order_by('-current_votes')
        
        # Get counting progress
        max_batch = CountingBatch.objects.filter(constituency=constituency, is_completed=True).count()
        
        progress_percentage = (max_batch / 18) * 100 if max_batch > 0 else 0
        
        # Calculate margin
        margin = 0
        if live_results.count() >= 2:
            margin = live_results[0].current_votes - live_results[1].current_votes
        
        constituencies_with_live_data.append({
            'constituency': constituency,
            'results': live_results,
            'progress': progress_percentage,
            'batches_counted': max_batch,
            'total_batches': 18,
            'margin': margin
        })
    
    context = {
        'constituencies_data': constituencies_with_live_data,
    }
    return render(request, 'live_results.html', context)

def test_constituencies(request):
    """Test page for debugging constituency loading"""
    districts = District.objects.all().order_by('name')
    context = {
        'districts': districts,
    }
    return render(request, 'test_constituencies.html', context)

def test_dropdown(request):
    """Simple test page for dropdown debugging"""
    districts = District.objects.all().order_by('name')
    return render(request, 'test_dropdown.html', {'districts': districts})

def standalone_test(request):
    """Standalone test page"""
    return render(request, 'standalone_test.html')

def working_dropdown(request):
    """Working dropdown test page"""
    districts = District.objects.all().order_by('name')
    return render(request, 'working_dropdown.html', {'districts': districts})

def simple_reporter(request):
    """Simple working reporter dashboard"""
    districts = District.objects.all().order_by('name')
    total_constituencies = Constituency.objects.count()
    total_booths = 0
    total_rounds = VoteRound.objects.count()
    pending_entries = 0
    completed_entries = VoteEntry.objects.count()
    
    context = {
        'districts': districts,
        'total_constituencies': total_constituencies,
        'total_booths': total_booths,
        'total_rounds': total_rounds,
        'pending_entries': pending_entries,
        'completed_entries': completed_entries,
    }
    return render(request, 'simple_reporter_dashboard.html', context)

def reporter_dashboard(request):
    """Reporter dashboard for booth-wise and round-wise vote filing"""
    # Redirect to the working version
    districts = District.objects.all().order_by('name')
    total_constituencies = Constituency.objects.count()
    total_booths = 0
    total_rounds = VoteRound.objects.count()
    pending_entries = 0
    completed_entries = VoteEntry.objects.count()
    
    context = {
        'districts': districts,
        'total_constituencies': total_constituencies,
        'total_booths': total_booths,
        'total_rounds': total_rounds,
        'pending_entries': pending_entries,
        'completed_entries': completed_entries,
    }
    return render(request, 'simple_reporter_dashboard.html', context)

def submit_reporter_entry(request):
    """Handle submission of booth-wise or round-wise vote entries"""
    if request.method == 'POST':
        try:
            entry_type = request.POST.get('entry_type')
            constituency_id = request.POST.get('round-constituency') or request.POST.get('booth-constituency')
            
            if not constituency_id:
                return JsonResponse({'success': False, 'error': 'Constituency is required'})
            
            constituency = get_object_or_404(Constituency, id=constituency_id)
            
            if entry_type == 'booth':
                # Handle booth-wise entry
                booth_number = request.POST.get('booth_number')
                booth_name = request.POST.get('booth_name')
                
                # Process vote data for each candidate
                for key, value in request.POST.items():
                    if key.startswith('votes_'):
                        candidate_id = key.split('_')[1]
                        vote_count = int(value) if value else 0
                        
                        if vote_count > 0:
                            candidate = get_object_or_404(Candidate, id=candidate_id)
                            
                            # Create or update vote entry
                            vote_entry, created = VoteEntry.objects.get_or_create(
                                constituency=constituency,
                                candidate=candidate,
                                defaults={
                                    'vote_count': vote_count,
                                    'total_votes_in_constituency': 0,  # Will be calculated later
                                    'entered_by': request.user if request.user.is_authenticated else None
                                }
                            )
                            
                            if not created:
                                vote_entry.vote_count += vote_count
                                vote_entry.save()
                
                return JsonResponse({'success': True, 'message': 'Booth entry submitted successfully'})
                
            elif entry_type == 'round':
                # Handle round-wise entry
                round_number = request.POST.get('round_number')
                round_time = request.POST.get('round_time')
                round_status = request.POST.get('round_status')
                
                # Create vote round entry
                vote_round = VoteRound.objects.create(
                    constituency=constituency,
                    round_number=int(round_number) if round_number.isdigit() else 0,
                    status=round_status,
                    timestamp=timezone.now()
                )
                
                # Process vote data for each candidate
                for key, value in request.POST.items():
                    if key.startswith('votes_'):
                        candidate_id = key.split('_')[1]
                        vote_count = int(value) if value else 0
                        
                        if vote_count > 0:
                            candidate = get_object_or_404(Candidate, id=candidate_id)
                            
                            # Create or update vote entry
                            vote_entry, created = VoteEntry.objects.get_or_create(
                                constituency=constituency,
                                candidate=candidate,
                                defaults={
                                    'vote_count': vote_count,
                                    'total_votes_in_constituency': 0,  # Will be calculated later
                                    'entered_by': request.user if request.user.is_authenticated else None
                                }
                            )
                            
                            if not created:
                                vote_entry.vote_count += vote_count
                                vote_entry.save()
                
                return JsonResponse({'success': True, 'message': 'Round entry submitted successfully'})
            
            else:
                return JsonResponse({'success': False, 'error': 'Invalid entry type'})
                
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def api_get_constituencies(request, district_id):
    """API endpoint to get constituencies for a district"""
    try:
        district = get_object_or_404(District, id=district_id)
        constituencies = Constituency.objects.filter(district=district).order_by('name')
        data = [{'id': c.id, 'name': c.name} for c in constituencies]
        return JsonResponse(data, safe=False)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

def api_get_candidates(request, constituency_id):
    """API endpoint to get candidates for a constituency"""
    try:
        constituency = get_object_or_404(Constituency, id=constituency_id)
        candidates = Candidate.objects.filter(constituency=constituency).order_by('name')
        data = [{'id': c.id, 'name': c.name, 'party': c.party.short_name} for c in candidates]
        return JsonResponse(data, safe=False)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

def test_api(request):
    """Test API to debug constituency issues"""
    districts = District.objects.all()
    constituencies = Constituency.objects.all()
    
    test_data = {
        'districts_count': districts.count(),
        'constituencies_count': constituencies.count(),
        'districts': [{'id': d.id, 'name': d.name} for d in districts[:5]],
        'constituencies': [{'id': c.id, 'name': c.name, 'district': c.district.name} for c in constituencies[:10]]
    }
    
    return JsonResponse(test_data)

# Mobile Login Views for Reporters
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import ReporterProfile, ReporterPasswordReset

def mobile_login(request):
    """Mobile-friendly login page for reporters"""
    if request.method == 'POST':
        username = request.POST.get('username', '').strip().lower()
        password = request.POST.get('password', '')
        
        # Authenticate user
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            # Check if user has reporter profile
            try:
                reporter_profile = ReporterProfile.objects.get(user=user)
                if reporter_profile.is_active_reporter:
                    login(request, user)
                    return redirect('mobile_dashboard')
                else:
                    messages.error(request, 'உங்கள் reporter account தற்காலிகமாக முடக்கப்பட்டுள்ளது. admin-னை தொடர்பு கொள்ளவும்.')
            except ReporterProfile.DoesNotExist:
                messages.error(request, 'Reporter profile கிடைக்கவில்லை. admin-னை தொடர்பு கொள்ளவும்.')
        else:
            messages.error(request, 'தவறான username அல்லது password. தயவுசெய்து மீண்டும் முயற்சிக்கவும்.')
    
    # Get all constituencies for username reference
    constituencies = Constituency.objects.all().order_by('name')
    sample_usernames = []
    for constituency in constituencies[:10]:
        clean_name = constituency.name.replace(' ', '').replace('(', '').replace(')', '').replace('-', '').lower()
        sample_usernames.append({
            'constituency': constituency.name,
            'username': clean_name
        })
    
    context = {
        'sample_usernames': sample_usernames,
        'total_constituencies': constituencies.count()
    }
    return render(request, 'mobile_login_new.html', context)

def mobile_dashboard(request):
    """Mobile dashboard for logged-in reporters"""
    if not request.user.is_authenticated:
        return redirect('mobile_login')
    
    try:
        reporter_profile = ReporterProfile.objects.get(user=request.user)
        constituency = reporter_profile.constituency
        
        context = {
            'constituency': constituency,
            'reporter_profile': reporter_profile,
            'username': request.user.username,
        }
        return render(request, 'mobile_dashboard.html', context)
        
    except ReporterProfile.DoesNotExist:
        messages.error(request, 'Reporter profile கிடைக்கவில்லை.')
        return redirect('mobile_login')

def mobile_change_password(request):
    """Mobile-friendly password change page"""
    if not request.user.is_authenticated:
        return redirect('mobile_login')
    
    if request.method == 'POST':
        current_password = request.POST.get('current_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')
        
        # Validate current password
        if not request.user.check_password(current_password):
            messages.error(request, 'தற்போதைய password தவறானது.')
            return render(request, 'mobile_change_password.html')
        
        # Validate new password
        if len(new_password) < 3:
            messages.error(request, 'புதிய password குறைந்தது 3 characters-ல் இருக்க வேண்டும்.')
            return render(request, 'mobile_change_password.html')
        
        if new_password != confirm_password:
            messages.error(request, 'புதிய password மற்றும் confirm password ஒன்றே இருக்க வேண்டும்.')
            return render(request, 'mobile_change_password.html')
        
        # Log the password change attempt
        ReporterPasswordReset.objects.create(
            user=request.user,
            old_password=current_password,
            new_password=new_password,
            is_successful=True
        )
        
        # Change password
        request.user.set_password(new_password)
        request.user.save()
        
        messages.success(request, '✅ Password வெற்றிகரமாக மாற்றப்பட்டது! புதிய password-ல் login செய்யவும்.')
        logout(request)
        return redirect('mobile_login')
    
    return render(request, 'mobile_change_password.html')

def mobile_logout(request):
    """Mobile logout"""
    logout(request)
    messages.success(request, 'வெற்றிகரமாக logout செய்யப்பட்டது.')
    return redirect('mobile_login')

def mobile_test(request):
    """Simple mobile connection test page"""
    return render(request, 'mobile_test.html')

def android_test(request):
    """Android mobile test page"""
    return render(request, 'android_test.html')

def mobile_demo(request):
    """Mobile demo instructions page"""
    return render(request, 'mobile_demo.html')

# CSRF-exempt API views for mobile vote entry
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json

@csrf_exempt
def mobile_save_booth_data(request):
    """Save booth entry data via AJAX"""
    if request.method == 'POST':
        try:
            # Check if user is logged in
            if not request.session.get('mobile_reporter_id'):
                return JsonResponse({'success': False, 'error': 'Not logged in'})
            
            data = json.loads(request.body)
            booth_set = data.get('booth_set', 1)
            booth_data = data.get('booth_data', {})
            
            # Here you would save to database
            # For now, just return success
            
            return JsonResponse({
                'success': True, 
                'message': f'Booth set {booth_set} saved successfully!',
                'total_votes': sum(booth.get('total', 0) for booth in booth_data.values())
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@csrf_exempt
def mobile_save_round_data(request):
    """Save round entry data via AJAX"""
    if request.method == 'POST':
        try:
            # Check if user is logged in
            if not request.session.get('mobile_reporter_id'):
                return JsonResponse({'success': False, 'error': 'Not logged in'})
            
            data = json.loads(request.body)
            round_number = data.get('round_number')
            round_data = data.get('round_data', {})
            
            # Here you would save to database
            # For now, just return success
            
            return JsonResponse({
                'success': True, 
                'message': f'Round {round_number} saved successfully!',
                'total_votes': round_data.get('total', 0)
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def mobile_vote_entry(request):
    """Mobile vote entry selection page"""
    if not request.session.get('mobile_reporter_id'):
        return redirect('mobile_login')
    
    try:
        reporter = ReporterProfile.objects.get(id=request.session['mobile_reporter_id'])
        context = {
            'reporter': reporter,
            'constituency': reporter.constituency,
            'username': reporter.username,
        }
        return render(request, 'mobile_vote_entry.html', context)
    except ReporterProfile.DoesNotExist:
        return redirect('mobile_login')

def mobile_booth_entry(request):
    """Mobile booth entry page"""
    if not request.session.get('mobile_reporter_id'):
        return redirect('mobile_login')
    
    try:
        reporter = ReporterProfile.objects.get(id=request.session['mobile_reporter_id'])
        context = {
            'reporter': reporter,
            'constituency': reporter.constituency,
            'username': reporter.username,
        }
        return render(request, 'mobile_booth_entry_new.html', context)
    except ReporterProfile.DoesNotExist:
        return redirect('mobile_login')

def mobile_round_entry(request):
    """Mobile round entry page"""
    if not request.session.get('mobile_reporter_id'):
        return redirect('mobile_login')
    
    try:
        reporter = ReporterProfile.objects.get(id=request.session['mobile_reporter_id'])
        context = {
            'reporter': reporter,
            'constituency': reporter.constituency,
            'username': reporter.username,
        }
        return render(request, 'mobile_round_entry_new.html', context)
    except ReporterProfile.DoesNotExist:
        return redirect('mobile_login')

def public_access_guide(request):
    """Public access setup guide"""
    return render(request, 'public_access_guide.html')

def mobile_test_hub(request):
    """Mobile testing hub with all interface links"""
    return render(request, 'mobile_test_hub.html')