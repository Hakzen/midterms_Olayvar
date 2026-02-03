from django.urls import path
from . import views
from . import alert_views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('event_viewer/', views.event_viewer, name='event_viewer'),
    path('errors/', views.errors, name='errors'),
    path('system_health/', views.system_health, name='system_health'),
    path('runs/', views.runs, name='runs'),
    path('upload/', views.upload_file, name='upload_file'),
    
    # Export functionality
    path('export/data/', views.export_data, name='export_data'),
    path('export/summary/', views.export_summary, name='export_summary'),
    
    # Alert management
    path('alerts/', alert_views.alert_thresholds, name='alert_thresholds'),
    path('alerts/delete/<int:threshold_id>/', alert_views.delete_threshold, name='delete_threshold'),
    path('alerts/resolve/<int:alert_id>/', alert_views.resolve_alert, name='resolve_alert'),
    path('settings/', alert_views.system_settings, name='system_settings'),
    
    # Smart Features
    path('anomalies/', views.anomalies, name='anomalies'),
    path('error_patterns/', views.error_patterns, name='error_patterns'),
    path('run_analysis/', views.run_analysis, name='run_analysis'),
    
    # API endpoints
    path('api/anomalies/', views.api_anomalies, name='api_anomalies'),
    path('api/metrics/', views.api_metrics, name='api_metrics'),
    path('api/alerts/status/', alert_views.api_alert_status, name='api_alert_status'),
]
