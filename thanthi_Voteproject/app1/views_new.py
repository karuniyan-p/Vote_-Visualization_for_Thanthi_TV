from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import District, Constituency, Party, Candidate, VoteEntry, VoteRound, CountingBatch, LiveResults
from django.db.models import Sum, Max
from django.utils import timezone
from django.db.models import Sum

# Create your views here.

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
    constituencies = Constituency.objects.filter(district_id=district_id).values('id', 'name', 'constituency_type')
    return JsonResponse(list(constituencies), safe=False)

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
    if request.GET.get('constituency'):
        constituency = get_object_or_404(Constituency, id=request.GET.get('constituency'))
        candidates = Candidate.objects.filter(constituency=constituency)
        
        for batch_num in range(1, 19):  # 18 batches total
            batch = CountingBatch.objects.filter(
                constituency=constituency, 
                batch_number=batch_num
            ).first()
            
            batches_info.append({
                'number': batch_num,
                'start_round': (batch_num - 1) * 14 + 1,
                'end_round': min(batch_num * 14, 250),
                'is_completed': batch.is_completed if batch else False,
                'candidates': candidates
            })
    
    context = {
        'districts': districts,
        'batches_info': batches_info,
        'selected_constituency': request.GET.get('constituency'),
    }
    return render(request, 'batch_vote_entry.html', context)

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
        
        progress_percentage = (max_batch / 18) * 100
        
        constituencies_with_live_data.append({
            'constituency': constituency,
            'results': live_results,
            'progress': progress_percentage,
            'batches_counted': max_batch,
            'total_batches': 18
        })
    
    context = {
        'constituencies_data': constituencies_with_live_data,
    }
    return render(request, 'live_results.html', context)