from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.db.models import Q, Count, Avg, Min, Max
from django.utils import timezone
from django.core.serializers.json import DjangoJSONEncoder
import json
import csv
import os
import time
from datetime import datetime, timedelta
from .models import EventLog
from .analytics import AnomalyDetector, ErrorClusterer
from .export_utils import export_data_csv, export_summary_csv
from .performance_optimizer import QueryOptimizer, BackgroundTaskManager

def dashboard(request):
    # Highly optimized dashboard using QueryOptimizer
    start_time = time.time()
    
    # Get optimized metrics with caching
    metrics = QueryOptimizer.get_optimized_metrics(24)
    
    # Get resource trends with sampling
    resource_trends = QueryOptimizer.get_resource_trends(24, 60)
    
    # Get top models and error distribution
    top_models = QueryOptimizer.get_top_models(10, 24)
    error_distribution = QueryOptimizer.get_error_distribution(10, 24)
    
    # Get recent events (limited for performance)
    recent_events = EventLog.objects.select_related().order_by('-timestamp')[:10]
    
    # Get events over time (optimized)
    from django.db.models.functions import TruncHour
    last_24h = timezone.now() - timezone.timedelta(hours=24)
    events_over_time = list(EventLog.objects.filter(
        timestamp__gte=last_24h
    ).annotate(hour=TruncHour('timestamp')).values('hour').annotate(
        count=Count('id')
    ).order_by('hour')[:24])
    
    # Log performance
    query_time = time.time() - start_time
    slow_queries = QueryOptimizer.monitor_query_performance()
    
    context = {
        'total_events': metrics['total_events'],
        'error_count': metrics['error_count'],
        'warning_count': metrics['warning_count'],
        'info_count': metrics['total_events'] - metrics['error_count'] - metrics['warning_count'],
        'recent_events': recent_events,
        'events_over_time': json.dumps(events_over_time, cls=DjangoJSONEncoder),
        'resource_trends': json.dumps(resource_trends, cls=DjangoJSONEncoder),
        'error_distribution': json.dumps(error_distribution, cls=DjangoJSONEncoder),
        'top_models': json.dumps(top_models, cls=DjangoJSONEncoder),
        'avg_cpu': metrics['avg_cpu'] or 0,
        'avg_ram': metrics['avg_ram'] or 0,
        'avg_gpu': metrics['avg_gpu'] or 0,
        'avg_vram': metrics['avg_vram'] or 0,
        'error_rate': metrics['error_rate'],
        'active_runs': metrics['active_runs'],
        'query_time': f"{query_time:.3f}s",
        'slow_queries_count': len(slow_queries),
    }
    return render(request, 'dashboard.html', context)

def event_viewer(request):
    # Optimized paginated table with search and filters
    events = EventLog.objects.select_related().order_by('-timestamp')
    search = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    run_id_filter = request.GET.get('run_id', '')
    model_filter = request.GET.get('model', '')
    dataset_filter = request.GET.get('dataset', '')
    time_range = request.GET.get('time_range', '')

    # Apply filters efficiently
    if search:
        events = events.filter(Q(message__icontains=search) | Q(run_id__icontains=search))
    if status_filter:
        events = events.filter(status=status_filter)
    if run_id_filter:
        events = events.filter(run_id=run_id_filter)
    if model_filter:
        events = events.filter(model_name=model_filter)
    if dataset_filter:
        events = events.filter(dataset=dataset_filter)
    if time_range:
        # Time range filtering with index optimization
        if time_range == '1h':
            cutoff = timezone.now() - timezone.timedelta(hours=1)
        elif time_range == '24h':
            cutoff = timezone.now() - timezone.timedelta(days=1)
        elif time_range == '7d':
            cutoff = timezone.now() - timezone.timedelta(days=7)
        else:
            cutoff = None
        
        if cutoff:
            events = events.filter(timestamp__gte=cutoff)

    # Efficient pagination with prefetch
    from django.core.paginator import Paginator
    paginator = Paginator(events, 100)  # Increased page size for better UX
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Get filter options for dropdowns (optimized)
    filter_options = {}
    if not search:  # Only get options when not searching to avoid unnecessary queries
        filter_options['run_ids'] = EventLog.objects.values_list('run_id', flat=True).distinct().order_by('run_id')[:20]
        filter_options['models'] = EventLog.objects.values_list('model_name', flat=True).distinct().exclude(model_name__isnull=True).order_by('model_name')[:20]
        filter_options['datasets'] = EventLog.objects.values_list('dataset', flat=True).distinct().exclude(dataset__isnull=True).order_by('dataset')[:20]

    context = {
        'page_obj': page_obj,
        'search': search,
        'status_filter': status_filter,
        'run_id_filter': run_id_filter,
        'model_filter': model_filter,
        'dataset_filter': dataset_filter,
        'time_range': time_range,
        'filter_options': filter_options,
        'total_count': paginator.count,
    }
    return render(request, 'event_viewer.html', context)

def errors(request):
    # Optimized error-specific analytics with caching
    from django.core.cache import cache
    from django.db.models.functions import TruncHour
    
    cache_key = 'error_analytics'
    cached_data = cache.get(cache_key)
    
    if not cached_data:
        last_24h = timezone.now() - timezone.timedelta(hours=24)
        
        # Recent errors (limited for performance)
        errors = EventLog.objects.filter(
            status='error'
        ).order_by('-timestamp')[:50]
        
        # Error messages (top patterns from last 24h)
        error_messages = EventLog.objects.filter(
            status='error',
            timestamp__gte=last_24h
        ).values('message').annotate(
            count=Count('id')
        ).order_by('-count')[:10]
        
        # Errors over time (last 24h only)
        errors_over_time = EventLog.objects.filter(
            status='error',
            timestamp__gte=last_24h
        ).annotate(hour=TruncHour('timestamp')).values('hour').annotate(
            count=Count('id')
        ).order_by('hour')

        cached_data = {
            'errors': list(errors.values()),
            'error_messages': list(error_messages),
            'errors_over_time': list(errors_over_time),
        }
        cache.set(cache_key, cached_data, 300)  # 5 minutes cache
    
    # Convert errors back to queryset for template
    error_ids = [error['id'] for error in cached_data['errors']]
    errors_queryset = EventLog.objects.filter(id__in=error_ids).order_by('-timestamp')

    context = {
        'errors': errors_queryset,
        'error_messages': cached_data['error_messages'],
        'errors_over_time': json.dumps(cached_data['errors_over_time'], cls=DjangoJSONEncoder),
    }
    return render(request, 'errors.html', context)

def system_health(request):
    # Optimized resource monitoring with caching
    from django.core.cache import cache
    from django.db.models import Avg, Max, Min
    
    cache_key = 'system_health_data'
    cached_data = cache.get(cache_key)
    
    if not cached_data:
        last_24h = timezone.now() - timezone.timedelta(hours=24)
        recent_logs = EventLog.objects.filter(timestamp__gte=last_24h)
        
        # Sample data for performance (every 10th data point)
        cpu_data = list(recent_logs.filter(cpu__isnull=False).values_list('timestamp', 'cpu')[::10])
        ram_data = list(recent_logs.filter(ram__isnull=False).values_list('timestamp', 'ram')[::10])
        gpu_data = list(recent_logs.filter(gpu__isnull=False).values_list('timestamp', 'gpu')[::10])
        vram_data = list(recent_logs.filter(vram__isnull=False).values_list('timestamp', 'vram')[::10])

        # Calculate current status and statistics
        latest_log = recent_logs.order_by('-timestamp').first()
        
        # Current values (from most recent log)
        current_cpu = latest_log.cpu if latest_log and latest_log.cpu else 0
        current_ram = latest_log.ram if latest_log and latest_log.ram else 0
        current_gpu = latest_log.gpu if latest_log and latest_log.gpu else 0
        current_vram = latest_log.vram if latest_log and latest_log.vram else 0
        
        # Averages for the last 24 hours
        avg_cpu = recent_logs.filter(cpu__isnull=False).aggregate(avg=Avg('cpu'))['avg'] or 0
        avg_ram = recent_logs.filter(ram__isnull=False).aggregate(avg=Avg('ram'))['avg'] or 0
        avg_gpu = recent_logs.filter(gpu__isnull=False).aggregate(avg=Avg('gpu'))['avg'] or 0
        avg_vram = recent_logs.filter(vram__isnull=False).aggregate(avg=Avg('vram'))['avg'] or 0
        
        # Maximum values for the last 24 hours
        max_cpu = recent_logs.filter(cpu__isnull=False).aggregate(max=Max('cpu'))['max'] or 0
        max_ram = recent_logs.filter(ram__isnull=False).aggregate(max=Max('ram'))['max'] or 0
        max_gpu = recent_logs.filter(gpu__isnull=False).aggregate(max=Max('gpu'))['max'] or 0
        max_vram = recent_logs.filter(vram__isnull=False).aggregate(max=Max('vram'))['max'] or 0
        
        # System status based on resource usage
        system_status = "healthy"
        if current_cpu > 90 or current_gpu > 90:
            system_status = "critical"
        elif current_cpu > 75 or current_gpu > 75:
            system_status = "warning"
        elif current_cpu > 50 or current_gpu > 50:
            system_status = "moderate"
        
        # Status colors and descriptions
        status_info = {
            "healthy": {"color": "green", "description": "All systems running normally"},
            "moderate": {"color": "blue", "description": "Moderate resource usage"},
            "warning": {"color": "yellow", "description": "High resource usage detected"},
            "critical": {"color": "red", "description": "Critical resource usage - attention required"}
        }

        cached_data = {
            'cpu_data': cpu_data,
            'ram_data': ram_data,
            'gpu_data': gpu_data,
            'vram_data': vram_data,
            'current_cpu': current_cpu,
            'current_ram': current_ram,
            'current_gpu': current_gpu,
            'current_vram': current_vram,
            'avg_cpu': avg_cpu,
            'avg_ram': avg_ram,
            'avg_gpu': avg_gpu,
            'avg_vram': avg_vram,
            'max_cpu': max_cpu,
            'max_ram': max_ram,
            'max_gpu': max_gpu,
            'max_vram': max_vram,
            'system_status': system_status,
            'status_info': status_info[system_status],
            'last_updated': latest_log.timestamp if latest_log else timezone.now(),
            'total_events': recent_logs.count()
        }
        cache.set(cache_key, cached_data, 300)  # 5 minutes cache

    context = {
        'cpu_data': cached_data['cpu_data'],
        'ram_data': cached_data['ram_data'],
        'gpu_data': cached_data['gpu_data'],
        'vram_data': cached_data['vram_data'],
        'current_cpu': cached_data['current_cpu'],
        'current_ram': cached_data['current_ram'],
        'current_gpu': cached_data['current_gpu'],
        'current_vram': cached_data['current_vram'],
        'avg_cpu': cached_data['avg_cpu'],
        'avg_ram': cached_data['avg_ram'],
        'avg_gpu': cached_data['avg_gpu'],
        'avg_vram': cached_data['avg_vram'],
        'max_cpu': cached_data['max_cpu'],
        'max_ram': cached_data['max_ram'],
        'max_gpu': cached_data['max_gpu'],
        'max_vram': cached_data['max_vram'],
        'system_status': cached_data['system_status'],
        'status_info': cached_data['status_info'],
        'last_updated': cached_data['last_updated'],
        'total_events': cached_data['total_events']
    }
    return render(request, 'system_health.html', context)

def runs(request):
    # Optimized run comparison with caching
    from django.core.cache import cache
    
    cache_key = 'runs_comparison'
    cached_data = cache.get(cache_key)
    
    if not cached_data:
        # Run comparison (last 7 days for performance)
        last_7d = timezone.now() - timezone.timedelta(days=7)
        runs = EventLog.objects.filter(
            timestamp__gte=last_7d
        ).values('run_id').annotate(
            start_time=Min('timestamp'),
            end_time=Max('timestamp'),
            error_count=Count('id', filter=Q(status='error')),
            total_events=Count('id')
        ).order_by('-start_time')[:50]  # Limit to 50 most recent runs

        cached_data = list(runs)
        cache.set(cache_key, cached_data, 600)  # 10 minutes cache

    context = {
        'runs': cached_data,
    }
    return render(request, 'runs.html', context)



def upload_file(request):
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        filename = file.name.lower()
        source = filename
        count = 0
        logs = []

        if filename.endswith('.txt'):
            content = file.read().decode('utf-8')
            lines = content.splitlines()
            for line in lines:
                if line.strip():
                    logs.append(EventLog(
                        timestamp=timezone.now(),
                        run_id='unknown',
                        event='log_entry',
                        status='info',
                        message=line.strip(),
                        source_file=source
                    ))
        elif filename.endswith('.csv'):
            try:
                # Try UTF-8 first, then fallback to other encodings
                try:
                    content = file.read().decode('utf-8')
                except UnicodeDecodeError:
                    file.seek(0)
                    content = file.read().decode('latin-1')
                
                decoded_file = content.splitlines()
                reader = csv.DictReader(decoded_file)
                for row in reader:
                    # Parse timestamp properly
                    timestamp_str = row.get('timestamp', '')
                    if timestamp_str:
                        try:
                            from datetime import datetime
                            timestamp = datetime.strptime(timestamp_str, '%Y-%m-%dT%H:%M:%SZ')
                            timestamp = timezone.make_aware(timestamp)
                        except:
                            timestamp = timezone.now()
                    else:
                        timestamp = timezone.now()
                    
                    logs.append(EventLog(
                        timestamp=timestamp,
                        run_id=row.get('run_id', 'unknown'),
                        event=row.get('event', 'other'),
                        status=row.get('status', 'info'),
                        message=row.get('message', ''),
                        cpu=row.get('cpu'),
                        ram=row.get('ram'),
                        gpu=row.get('gpu'),
                        vram=row.get('vram'),
                        disk=row.get('disk'),
                        model_name=row.get('model', ''),
                        dataset=row.get('dataset', ''),
                        source_file=source
                    ))
            except Exception as e:
                # If CSV parsing fails, return error
                return JsonResponse({'error': f'CSV parsing error: {str(e)}'}, status=400)
        elif filename.endswith('.json'):
            content = file.read().decode('utf-8')
            data = json.loads(content)
            if isinstance(data, list):
                for item in data:
                    # Parse timestamp properly
                    timestamp_str = item.get('timestamp', '')
                    if timestamp_str:
                        try:
                            from datetime import datetime
                            timestamp = datetime.strptime(timestamp_str, '%Y-%m-%dT%H:%M:%SZ')
                            timestamp = timezone.make_aware(timestamp)
                        except:
                            timestamp = timezone.now()
                    else:
                        timestamp = timezone.now()
                    
                    logs.append(EventLog(
                        timestamp=timestamp,
                        run_id=item.get('run_id', 'unknown'),
                        event=item.get('event', 'other'),
                        status=item.get('status', 'info'),
                        message=item.get('message', ''),
                        cpu=item.get('cpu'),
                        ram=item.get('ram'),
                        gpu=item.get('gpu'),
                        vram=item.get('vram'),
                        disk=item.get('disk'),
                        model_name=item.get('model', ''),
                        dataset=item.get('dataset', ''),
                        source_file=source
                    ))
            elif isinstance(data, dict):
                # Parse timestamp properly
                timestamp_str = data.get('timestamp', '')
                if timestamp_str:
                    try:
                        from datetime import datetime
                        timestamp = datetime.strptime(timestamp_str, '%Y-%m-%dT%H:%M:%SZ')
                        timestamp = timezone.make_aware(timestamp)
                    except:
                        timestamp = timezone.now()
                else:
                    timestamp = timezone.now()
                
                logs.append(EventLog(
                    timestamp=timestamp,
                    run_id=data.get('run_id', 'unknown'),
                    event=data.get('event', 'other'),
                    status=data.get('status', 'info'),
                    message=data.get('message', ''),
                    cpu=data.get('cpu'),
                    ram=data.get('ram'),
                    gpu=data.get('gpu'),
                    vram=data.get('vram'),
                    disk=data.get('disk'),
                    model_name=data.get('model', ''),
                    dataset=data.get('dataset', ''),
                    source_file=source
                ))

        # Bulk insert with duplicate detection
        for log in logs:
            try:
                log.save()
                count += 1
            except IntegrityError:
                # Duplicate, skip
                pass

        # Clear cache after new data is uploaded
        from django.core.cache import cache
        cache.delete_many([
            'dashboard_metrics',
            'error_analytics', 
            'system_health_data',
            'runs_comparison'
        ])

        return JsonResponse({'count': count})
    return render(request, 'upload.html')


def anomalies(request):
    """Anomaly detection dashboard"""
    try:
        # Detect various types of anomalies
        resource_spikes = AnomalyDetector.detect_resource_spikes()
        error_bursts = AnomalyDetector.detect_error_bursts()
        performance_regressions = PerformanceAnalyzer.detect_performance_regressions()
        bottlenecks = BottleneckDetector.detect_bottlenecks()
        
        context = {
            'resource_spikes': resource_spikes,
            'error_bursts': error_bursts,
            'performance_regressions': performance_regressions,
            'bottlenecks': bottlenecks,
            'total_anomalies': len(resource_spikes) + len(error_bursts) + len(performance_regressions) + len(bottlenecks)
        }
    except Exception as e:
        # Handle any errors in analytics gracefully
        context = {
            'resource_spikes': [],
            'error_bursts': [],
            'performance_regressions': [],
            'bottlenecks': [],
            'total_anomalies': 0,
            'error_message': f'Analytics error: {str(e)}'
        }
    
    return render(request, 'anomalies.html', context)


def error_patterns(request):
    """Error clustering and pattern analysis"""
    try:
        error_clusters = ErrorClusterer.cluster_errors()
        top_patterns = ErrorClusterer.get_top_error_patterns()
        
        context = {
            'error_clusters': error_clusters,
            'top_patterns': top_patterns,
            'total_clusters': len(error_clusters)
        }
    except Exception as e:
        # Handle any errors in analytics gracefully
        context = {
            'error_clusters': {},
            'top_patterns': [],
            'total_clusters': 0,
            'error_message': f'Analytics error: {str(e)}'
        }
    
    return render(request, 'error_patterns.html', context)


def run_analysis(request):
    """Detailed run analysis and comparison"""
    try:
        run_id = request.GET.get('run_id')
        
        if run_id:
            # Specific run analysis
            run_summary = RunAnalyzer.get_run_summary(run_id)
            context = {
                'run_summary': run_summary,
                'selected_run': run_id
            }
        else:
            # Compare all runs
            runs = EventLog.objects.values('run_id').annotate(
                start_time=Min('timestamp'),
                end_time=Max('timestamp'),
                error_count=Count('id', filter=Q(status='error')),
                total_events=Count('id')
            ).order_by('-start_time')
            
            # Get performance data for top models
            model_performance = []
            try:
                for model in EventLog.objects.values('model_name').distinct():
                    if model['model_name']:
                        perf = PerformanceAnalyzer.compare_model_performance(model['model_name'])
                        if perf:
                            model_performance.append(perf)
            except Exception:
                # If performance analysis fails, continue without it
                pass
            
            context = {
                'runs': list(runs),
                'model_performance': model_performance
            }
    except Exception as e:
        # Handle any errors gracefully
        context = {
            'runs': [],
            'model_performance': [],
            'error_message': f'Analysis error: {str(e)}'
        }
    
    return render(request, 'run_analysis.html', context)


def api_anomalies(request):
    """API endpoint for real-time anomaly data"""
    try:
        anomalies = {
            'resource_spikes': AnomalyDetector.detect_resource_spikes(hours=1),
            'error_bursts': AnomalyDetector.detect_error_bursts(hours=1),
            'bottlenecks': BottleneckDetector.detect_bottlenecks(hours=1)
        }
    except Exception as e:
        anomalies = {
            'resource_spikes': [],
            'error_bursts': [],
            'bottlenecks': [],
            'error': str(e)
        }
    return JsonResponse(anomalies)


def api_metrics(request):
    """API endpoint for real-time metrics"""
    try:
        last_hour = timezone.now() - timezone.timedelta(hours=1)
        
        metrics = {
            'events_last_hour': EventLog.objects.filter(timestamp__gte=last_hour).count(),
            'errors_last_hour': EventLog.objects.filter(timestamp__gte=last_hour, status='error').count(),
            'active_runs': EventLog.objects.filter(timestamp__gte=last_hour).values('run_id').distinct().count(),
            'avg_cpu': EventLog.objects.filter(timestamp__gte=last_hour, cpu__isnull=False).aggregate(avg=Avg('cpu'))['avg'] or 0,
            'avg_ram': EventLog.objects.filter(timestamp__gte=last_hour, ram__isnull=False).aggregate(avg=Avg('ram'))['avg'] or 0,
            'avg_gpu': EventLog.objects.filter(timestamp__gte=last_hour, gpu__isnull=False).aggregate(avg=Avg('gpu'))['avg'] or 0,
        }
    except Exception as e:
        metrics = {
            'events_last_hour': 0,
            'errors_last_hour': 0,
            'active_runs': 0,
            'avg_cpu': 0,
            'avg_ram': 0,
            'avg_gpu': 0,
            'error': str(e)
        }
    
    return JsonResponse(metrics)

# Export functionality views
def export_data(request):
    """Export event logs to CSV format"""
    return export_data_csv(request)

def export_summary(request):
    """Export summary statistics to CSV format"""
    return export_summary_csv(request)
