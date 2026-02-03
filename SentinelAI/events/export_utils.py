import csv
import io
from django.http import HttpResponse
from django.utils import timezone
from datetime import datetime
from .models import EventLog

def export_data_csv(request):
    """Export event logs to CSV format"""
    # Get query parameters
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    run_id = request.GET.get('run_id')
    status = request.GET.get('status')
    
    # Build queryset
    queryset = EventLog.objects.all()
    
    if start_date:
        queryset = queryset.filter(timestamp__gte=start_date)
    if end_date:
        queryset = queryset.filter(timestamp__lte=end_date)
    if run_id:
        queryset = queryset.filter(run_id__icontains=run_id)
    if status:
        queryset = queryset.filter(status=status)
    
    # Limit to reasonable amount for export
    queryset = queryset.order_by('-timestamp')[:10000]
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="sentinel_ai_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response)
    
    # Write header
    writer.writerow([
        'Timestamp', 'Run ID', 'Event', 'Status', 'Message',
        'CPU %', 'RAM GB', 'GPU %', 'VRAM GB', 'Disk %',
        'Model Name', 'Dataset', 'Source File'
    ])
    
    # Write data
    for log in queryset:
        writer.writerow([
            log.timestamp.isoformat() if log.timestamp else '',
            log.run_id,
            log.event,
            log.status,
            log.message,
            log.cpu if log.cpu else '',
            log.ram if log.ram else '',
            log.gpu if log.gpu else '',
            log.vram if log.vram else '',
            log.disk if log.disk else '',
            log.model_name,
            log.dataset,
            log.source_file
        ])
    
    return response

def export_summary_csv(request):
    """Export summary statistics to CSV format"""
    from django.db.models import Count, Avg, Max, Min
    
    # Get query parameters
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    # Build queryset
    queryset = EventLog.objects.all()
    
    if start_date:
        queryset = queryset.filter(timestamp__gte=start_date)
    if end_date:
        queryset = queryset.filter(timestamp__lte=end_date)
    
    # Calculate summary statistics
    summary = queryset.values('run_id', 'model_name', 'status').annotate(
        event_count=Count('id'),
        avg_cpu=Avg('cpu'),
        max_cpu=Max('cpu'),
        avg_ram=Avg('ram'),
        max_ram=Max('ram'),
        avg_gpu=Avg('gpu'),
        max_gpu=Max('gpu'),
        first_event=Min('timestamp'),
        last_event=Max('timestamp')
    ).order_by('-event_count')
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="sentinel_ai_summary_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response)
    
    # Write header
    writer.writerow([
        'Run ID', 'Model Name', 'Status', 'Event Count',
        'Avg CPU %', 'Max CPU %', 'Avg RAM GB', 'Max RAM GB',
        'Avg GPU %', 'Max GPU %', 'First Event', 'Last Event'
    ])
    
    # Write data
    for item in summary:
        writer.writerow([
            item['run_id'],
            item['model_name'],
            item['status'],
            item['event_count'],
            f"{item['avg_cpu']:.1f}" if item['avg_cpu'] else '',
            f"{item['max_cpu']:.1f}" if item['max_cpu'] else '',
            f"{item['avg_ram']:.1f}" if item['avg_ram'] else '',
            f"{item['max_ram']:.1f}" if item['max_ram'] else '',
            f"{item['avg_gpu']:.1f}" if item['avg_gpu'] else '',
            f"{item['max_gpu']:.1f}" if item['max_gpu'] else '',
            item['first_event'].isoformat() if item['first_event'] else '',
            item['last_event'].isoformat() if item['last_event'] else ''
        ])
    
    return response
