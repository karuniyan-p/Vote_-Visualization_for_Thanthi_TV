from django.contrib import admin
from .models import District, Constituency, Party, Candidate, VoteEntry, ReporterProfile, ReporterPasswordReset

# Register your models here.

@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']
    ordering = ['name']

@admin.register(Constituency)
class ConstituencyAdmin(admin.ModelAdmin):
    list_display = ['name', 'district', 'constituency_type']
    list_filter = ['district', 'constituency_type']
    search_fields = ['name', 'district__name']
    ordering = ['district__name', 'name']

@admin.register(Party)
class PartyAdmin(admin.ModelAdmin):
    list_display = ['name', 'short_name', 'symbol']
    search_fields = ['name', 'short_name']
    ordering = ['short_name']

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['name', 'party', 'constituency', 'age']
    list_filter = ['party', 'constituency__district', 'constituency']
    search_fields = ['name', 'party__name', 'constituency__name']
    ordering = ['constituency__district__name', 'constituency__name', 'name']

@admin.register(VoteEntry)
class VoteEntryAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'constituency', 'vote_count', 'vote_percentage', 'timestamp', 'entered_by']
    list_filter = ['constituency__district', 'constituency', 'candidate__party', 'timestamp']
    search_fields = ['candidate__name', 'constituency__name']
    readonly_fields = ['vote_percentage', 'timestamp']
    ordering = ['-timestamp']
    
    def save_model(self, request, obj, form, change):
        if not change:  # If creating new object
            obj.entered_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(ReporterProfile)
class ReporterProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'constituency', 'mobile_number', 'is_active_reporter', 'last_activity', 'created_at']
    list_filter = ['constituency__district', 'is_active_reporter', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'constituency__name', 'mobile_number']
    readonly_fields = ['last_activity', 'created_at']
    ordering = ['constituency__district__name', 'constituency__name']

@admin.register(ReporterPasswordReset)
class ReporterPasswordResetAdmin(admin.ModelAdmin):
    list_display = ['user', 'reset_timestamp', 'is_successful']
    list_filter = ['is_successful', 'reset_timestamp']
    search_fields = ['user__username']
    readonly_fields = ['reset_timestamp']
    ordering = ['-reset_timestamp']
