from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Avg, Max, Min, Count
from django.core.cache import cache
from django.core.mail import send_mail
from datetime import timedelta
from .models_extended import AlertThreshold, AlertLog, SystemSettings, create_default_settings
from .models import EventLog

def alert_thresholds(request):
    """Manage alert thresholds"""
    create_default_settings()  # Ensure default settings exist
    
    if request.method == 'POST':
        # Create new threshold
        name = request.POST.get('name')
        threshold_type = request.POST.get('threshold_type')
        value = float(request.POST.get('value'))
        operator = request.POST.get('operator')
        severity = request.POST.get('severity')
        
        AlertThreshold.objects.create(
            name=name,
            threshold_type=threshold_type,
            value=value,
            operator=operator,
            severity=severity
        )
        
        messages.success(request, f"Alert threshold '{name}' created successfully!")
        return redirect('alert_thresholds')
    
    thresholds = AlertThreshold.objects.filter(is_active=True).order_by('-created_at')
    recent_alerts = AlertLog.objects.filter(is_resolved=False).order_by('-triggered_at')[:10]
    
    context = {
        'thresholds': thresholds,
        'recent_alerts': recent_alerts,
        'threshold_types': AlertThreshold.THRESHOLD_TYPES,
        'severity_levels': AlertThreshold.SEVERITY_LEVELS,
        'operators': [
            ('>', 'Greater Than'),
            ('>=', 'Greater Than or Equal'),
            ('<', 'Less Than'),
            ('<=', 'Less Than or Equal'),
            ('==', 'Equal To'),
        ]
    }
    return render(request, 'alert_thresholds.html', context)

def delete_threshold(request, threshold_id):
    """Delete an alert threshold"""
    threshold = get_object_or_404(AlertThreshold, id=threshold_id)
    threshold.is_active = False
    threshold.save()
    messages.success(request, f"Alert threshold '{threshold.name}' deactivated!")
    return redirect('alert_thresholds')

def resolve_alert(request, alert_id):
    """Resolve an alert"""
    alert = get_object_or_404(AlertLog, id=alert_id)
    alert.is_resolved = True
    alert.resolved_at = timezone.now()
    alert.save()
    messages.success(request, "Alert resolved successfully!")
    return redirect('alert_thresholds')

def check_thresholds():
    """Check all active thresholds and trigger alerts if needed"""
    # Lightweight throttling so we don't create alerts repeatedly when polled.
    # This is best-effort for the default LocMemCache.
    throttle_key = 'alerts:check_thresholds:throttle'
    if cache.get(throttle_key):
        return []
    cache.set(throttle_key, True, 15)
    
    # Get current system metrics
    last_5min = timezone.now() - timedelta(minutes=5)
    recent_logs = EventLog.objects.filter(timestamp__gte=last_5min)
    
    # Calculate current metrics
    current_cpu = recent_logs.filter(cpu__isnull=False).aggregate(avg=Avg('cpu'))['avg'] or 0
    current_ram = recent_logs.filter(ram__isnull=False).aggregate(avg=Avg('ram'))['avg'] or 0
    current_gpu = recent_logs.filter(gpu__isnull=False).aggregate(avg=Avg('gpu'))['avg'] or 0
    current_vram = recent_logs.filter(vram__isnull=False).aggregate(avg=Avg('vram'))['avg'] or 0
    
    # Calculate error rate
    total_events = recent_logs.count()
    error_events = recent_logs.filter(status='error').count()
    error_rate = (error_events / max(total_events, 1)) * 100
    
    # Current values mapping
    current_values = {
        'cpu': current_cpu,
        'ram': current_ram,
        'gpu': current_gpu,
        'vram': current_vram,
        'error_rate': error_rate,
        'disk': 0,  # TODO: Implement disk usage monitoring
    }
    
    # Check each threshold
    triggered_alerts = []
    for threshold in AlertThreshold.objects.filter(is_active=True):
        current_value = current_values.get(threshold.threshold_type, 0)
        
        # Evaluate threshold condition
        triggered = False
        if threshold.operator == '>':
            triggered = current_value > threshold.value
        elif threshold.operator == '>=':
            triggered = current_value >= threshold.value
        elif threshold.operator == '<':
            triggered = current_value < threshold.value
        elif threshold.operator == '<=':
            triggered = current_value <= threshold.value
        elif threshold.operator == '==':
            triggered = current_value == threshold.value
        
        if triggered:
            # Check if we already have an unresolved alert for this threshold
            existing_alert = AlertLog.objects.filter(
                threshold=threshold,
                is_resolved=False
            ).first()
            
            if not existing_alert:
                # Create new alert
                message = f"{threshold.get_threshold_type_display()} threshold exceeded: {current_value:.2f} {threshold.operator} {threshold.value}"
                alert = AlertLog.objects.create(
                    threshold=threshold,
                    current_value=current_value,
                    message=message
                )
                triggered_alerts.append(alert)

                # Optional email notification
                try:
                    settings = SystemSettings.objects.first()
                    if settings and settings.enable_email_alerts and settings.email_recipients:
                        recipients = [e.strip() for e in settings.email_recipients.split(',') if e.strip()]
                        if recipients:
                            send_mail(
                                subject=f"Sentinel AI Alert: {threshold.name}",
                                message=message,
                                from_email=None,
                                recipient_list=recipients,
                                fail_silently=True,
                            )
                except Exception:
                    pass
    
    return triggered_alerts

def get_alert_status():
    """Get current alert status for dashboard"""
    unresolved_alerts = AlertLog.objects.filter(is_resolved=False).count()
    critical_alerts = AlertLog.objects.filter(
        is_resolved=False,
        threshold__severity='critical'
    ).count()
    
    return {
        'unresolved_alerts': unresolved_alerts,
        'critical_alerts': critical_alerts,
        'status': 'critical' if critical_alerts > 0 else 'warning' if unresolved_alerts > 0 else 'healthy'
    }

def api_alert_status(request):
    """API endpoint for alert badge + client polling."""
    cache_key = 'alerts:status'
    payload = cache.get(cache_key)
    if payload is None:
        payload = get_alert_status()
        cache.set(cache_key, payload, 10)

    # Optionally trigger threshold evaluation (throttled in check_thresholds)
    run_checks = request.GET.get('run_checks')
    if run_checks in ('1', 'true', 'yes'):
        created = check_thresholds()
        if created:
            payload = get_alert_status()
            cache.set(cache_key, payload, 10)

    return JsonResponse(payload)

def system_settings(request):
    """Manage system settings"""
    settings = SystemSettings.objects.first()
    if not settings:
        settings = SystemSettings.objects.create()
    
    if request.method == 'POST':
        settings.auto_refresh_interval = int(request.POST.get('auto_refresh_interval', 30))
        settings.enable_email_alerts = request.POST.get('enable_email_alerts') == 'on'
        settings.email_recipients = request.POST.get('email_recipients', '')
        settings.data_retention_days = int(request.POST.get('data_retention_days', 30))
        settings.max_events_per_export = int(request.POST.get('max_events_per_export', 10000))
        settings.save()
        
        messages.success(request, "System settings updated successfully!")
        return redirect('system_settings')
    
    context = {
        'settings': settings
    }
    return render(request, 'system_settings.html', context)
