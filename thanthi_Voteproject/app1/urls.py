from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('vote-entry/', views.vote_entry_form, name='vote_entry_form'),
    path('batch-entry/', views.batch_vote_entry, name='batch_vote_entry'),
    path('live-vote-entry/', views.live_vote_entry, name='live_vote_entry'),
    path('results/', views.results_view, name='results'),
    path('live-results/', views.live_results_view, name='live_results'),
    path('test-constituencies/', views.test_constituencies, name='test_constituencies'),
    path('test-dropdown/', views.test_dropdown, name='test_dropdown'),
    path('standalone-test/', views.standalone_test, name='standalone_test'),
    path('working-dropdown/', views.working_dropdown, name='working_dropdown'),
    path('simple-reporter/', views.simple_reporter, name='simple_reporter'),
    path('reporter-dashboard/', views.reporter_dashboard, name='reporter_dashboard'),
    path('reporter/submit-entry/', views.submit_reporter_entry, name='submit_reporter_entry'),
    path('get-constituencies/', views.get_constituencies, name='get_constituencies'),
    path('get-candidates/', views.get_candidates, name='get_candidates'),
    path('api/constituencies/<int:district_id>/', views.api_get_constituencies, name='api_get_constituencies'),
    path('api/candidates/<int:constituency_id>/', views.api_get_candidates, name='api_get_candidates'),
    path('test-api/', views.test_api, name='test_api'),
    
    # Mobile Reporter URLs
    path('mobile-login/', views.mobile_login, name='mobile_login'),
    path('mobile-dashboard/', views.mobile_dashboard, name='mobile_dashboard'),
    path('mobile-vote-entry/', views.mobile_vote_entry, name='mobile_vote_entry'),
    path('mobile-booth-entry/', views.mobile_booth_entry, name='mobile_booth_entry'),
    path('mobile-round-entry/', views.mobile_round_entry, name='mobile_round_entry'),
    path('mobile-change-password/', views.mobile_change_password, name='mobile_change_password'),
    
    # CSRF Test Demo
    path('csrf-test-demo/', views.csrf_test_demo, name='csrf_test_demo'),
    
    # Mobile Input Test
    path('mobile-input-test/', views.mobile_input_test, name='mobile_input_test'),
    
    # Complete Mobile System Status
    path('mobile-system-complete/', views.mobile_system_complete, name='mobile_system_complete'),
    
    # Simple Mobile Entry Pages (Guaranteed to work)
    path('simple-booth-entry/', views.simple_mobile_booth, name='simple_mobile_booth'),
    path('simple-round-entry/', views.simple_mobile_round, name='simple_mobile_round'),
    path('simple-mobile-login/', views.simple_mobile_login, name='simple_mobile_login'),
    
    # Mobile Working Hub
    path('mobile-working/', views.mobile_working_hub, name='mobile_working_hub'),
    
    # Tamil Booth Entry (Fully Tamil Interface)
    path('tamil-booth-entry/', views.tamil_booth_entry, name='tamil_booth_entry'),
    path('mobile-logout/', views.mobile_logout, name='mobile_logout'),
    path('mobile-test/', views.mobile_test, name='mobile_test'),
    path('android-test/', views.android_test, name='android_test'),
    path('mobile-demo/', views.mobile_demo, name='mobile_demo'),
    path('mobile-test-hub/', views.mobile_test_hub, name='mobile_test_hub'),
    
    # Mobile API endpoints
    path('api/mobile/save-booth-data/', views.mobile_save_booth_data, name='mobile_save_booth_data'),
    path('api/mobile/save-round-data/', views.mobile_save_round_data, name='mobile_save_round_data'),
    
    path('public-access-guide/', views.public_access_guide, name='public_access_guide'),
]