import statistics
from collections import defaultdict, Counter
from django.db.models import Avg, StdDev, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import EventLog


class AnomalyDetector:
    """Simple statistical anomaly detection for AI observability"""
    
    @staticmethod
    def detect_resource_spikes(hours=24, threshold=2.0):
        """
        Detect resource usage spikes using z-score analysis
        threshold: number of standard deviations from mean
        """
        since = timezone.now() - timedelta(hours=hours)
        logs = EventLog.objects.filter(
            timestamp__gte=since,
            cpu__isnull=False
        ).order_by('timestamp')
        
        if logs.count() < 10:
            return []
        
        cpu_values = [log.cpu for log in logs]
        mean_cpu = statistics.mean(cpu_values)
        std_cpu = statistics.stdev(cpu_values) if len(cpu_values) > 1 else 0
        
        anomalies = []
        for log in logs:
            if std_cpu > 0:
                z_score = abs(log.cpu - mean_cpu) / std_cpu
                if z_score > threshold:
                    anomalies.append({
                        'timestamp': log.timestamp,
                        'run_id': log.run_id,
                        'metric': 'CPU',
                        'value': log.cpu,
                        'z_score': z_score,
                        'severity': 'high' if z_score > 3 else 'medium'
                    })
        
        return anomalies
    
    @staticmethod
    def detect_error_bursts(hours=24, threshold=5):
        """
        Detect unusual error rate increases
        threshold: minimum errors to consider a burst
        """
        since = timezone.now() - timedelta(hours=hours)
        error_logs = EventLog.objects.filter(
            timestamp__gte=since,
            status='error'
        ).order_by('timestamp')
        
        # Group by hour
        hourly_errors = defaultdict(int)
        for log in error_logs:
            hour = log.timestamp.replace(minute=0, second=0, microsecond=0)
            hourly_errors[hour] += 1
        
        bursts = []
        avg_errors_per_hour = sum(hourly_errors.values()) / max(len(hourly_errors), 1)
        
        for hour, count in hourly_errors.items():
            if count > threshold and count > avg_errors_per_hour * 2:
                bursts.append({
                    'timestamp': hour,
                    'error_count': count,
                    'severity': 'high' if count > threshold * 2 else 'medium'
                })
        
        return bursts


class ErrorClusterer:
    """Simple error message clustering for pattern detection"""
    
    @staticmethod
    def cluster_errors(hours=24):
        """
        Group similar error messages using simple text similarity
        """
        since = timezone.now() - timedelta(hours=hours)
        error_logs = EventLog.objects.filter(
            timestamp__gte=since,
            status='error',
            message__isnull=False
        ).exclude(message='')
        
        # Extract common patterns
        patterns = defaultdict(list)
        
        for log in error_logs:
            # Simple pattern extraction - remove specific values
            pattern = log.message.lower()
            pattern = pattern.replace('cuda out of memory', 'cuda memory error')
            pattern = pattern.replace('gpu', 'gpu')
            pattern = pattern.replace('ram', 'memory')
            pattern = pattern.replace('disk', 'storage')
            
            # Extract first few words as pattern key
            words = pattern.split()[:5]
            pattern_key = ' '.join(words)
            
            patterns[pattern_key].append({
                'timestamp': log.timestamp,
                'run_id': log.run_id,
                'message': log.message,
                'model': log.model_name
            })
        
        # Filter significant clusters
        significant_clusters = {
            pattern: logs for pattern, logs in patterns.items() 
            if len(logs) >= 2
        }
        
        return significant_clusters
    
    @staticmethod
    def get_top_error_patterns(hours=24, limit=10):
        """Get most frequent error patterns"""
        since = timezone.now() - timedelta(hours=hours)
        
        error_patterns = EventLog.objects.filter(
            timestamp__gte=since,
            status='error'
        ).values('message').annotate(
            count=Count('id')
        ).order_by('-count')[:limit]
        
        return list(error_patterns)


class PerformanceAnalyzer:
    """Analyze model performance and detect regressions"""
    
    @staticmethod
    def compare_model_performance(model_name, hours=24):
        """
        Compare performance metrics for a specific model
        """
        since = timezone.now() - timedelta(hours=hours)
        model_logs = EventLog.objects.filter(
            timestamp__gte=since,
            model_name=model_name,
            cpu__isnull=False
        ).order_by('timestamp')
        
        if model_logs.count() < 5:
            return None
        
        # Calculate metrics by run
        run_metrics = defaultdict(list)
        for log in model_logs:
            if log.run_id:
                run_metrics[log.run_id].append({
                    'timestamp': log.timestamp,
                    'cpu': log.cpu,
                    'ram': log.ram,
                    'gpu': log.gpu,
                    'status': log.status
                })
        
        # Aggregate per run
        run_summary = []
        for run_id, metrics in run_metrics.items():
            cpu_avg = statistics.mean([m['cpu'] for m in metrics])
            error_rate = len([m for m in metrics if m['status'] == 'error']) / len(metrics)
            
            run_summary.append({
                'run_id': run_id,
                'avg_cpu': cpu_avg,
                'error_rate': error_rate,
                'event_count': len(metrics)
            })
        
        return {
            'model_name': model_name,
            'runs': run_summary,
            'total_runs': len(run_summary),
            'avg_cpu': statistics.mean([r['avg_cpu'] for r in run_summary]),
            'avg_error_rate': statistics.mean([r['error_rate'] for r in run_summary])
        }
    
    @staticmethod
    def detect_performance_regressions(hours=48):
        """
        Detect performance regressions by comparing recent vs older runs
        """
        midpoint = timezone.now() - timedelta(hours=hours//2)
        
        recent_logs = EventLog.objects.filter(
            timestamp__gte=midpoint,
            cpu__isnull=False
        )
        
        older_logs = EventLog.objects.filter(
            timestamp__lt=midpoint,
            timestamp__gte=timezone.now() - timedelta(hours=hours),
            cpu__isnull=False
        )
        
        if recent_logs.count() < 10 or older_logs.count() < 10:
            return []
        
        recent_avg = recent_logs.aggregate(avg=Avg('cpu'))['avg']
        older_avg = older_logs.aggregate(avg=Avg('cpu'))['avg']
        
        regressions = []
        if recent_avg and older_avg and recent_avg > older_avg * 1.2:  # 20% increase
            regressions.append({
                'metric': 'CPU',
                'recent_avg': recent_avg,
                'baseline_avg': older_avg,
                'increase_pct': ((recent_avg - older_avg) / older_avg) * 100,
                'severity': 'high' if recent_avg > older_avg * 1.5 else 'medium'
            })
        
        return regressions


class BottleneckDetector:
    """Identify system bottlenecks from resource usage patterns"""
    
    @staticmethod
    def detect_bottlenecks(hours=24):
        """
        Detect resource bottlenecks by analyzing correlation between resources and errors
        """
        since = timezone.now() - timedelta(hours=hours)
        logs = EventLog.objects.filter(
            timestamp__gte=since
        ).order_by('timestamp')
        
        bottlenecks = []
        
        # High CPU correlation with errors
        high_cpu_errors = logs.filter(
            cpu__gte=90,
            status='error'
        ).count()
        
        total_high_cpu = logs.filter(cpu__gte=90).count()
        
        if total_high_cpu > 0 and high_cpu_errors / total_high_cpu > 0.3:  # 30% error rate
            bottlenecks.append({
                'type': 'CPU',
                'description': f'High CPU usage correlates with errors ({high_cpu_errors}/{total_high_cpu})',
                'severity': 'high' if high_cpu_errors / total_high_cpu > 0.5 else 'medium'
            })
        
        # Memory issues
        memory_errors = logs.filter(
            Q(ram__gte=16) | Q(vram__gte=8),
            status='error'
        ).count()
        
        if memory_errors > 5:
            bottlenecks.append({
                'type': 'Memory',
                'description': f'High memory usage errors detected ({memory_errors} events)',
                'severity': 'high' if memory_errors > 10 else 'medium'
            })
        
        return bottlenecks


class RunAnalyzer:
    """Analyze individual runs for insights"""
    
    @staticmethod
    def get_run_summary(run_id):
        """
        Get comprehensive summary of a specific run
        """
        run_logs = EventLog.objects.filter(run_id=run_id).order_by('timestamp')
        
        if not run_logs.exists():
            return None
        
        # Basic stats
        total_events = run_logs.count()
        error_count = run_logs.filter(status='error').count()
        warning_count = run_logs.filter(status='warning').count()
        
        # Resource stats
        resource_stats = run_logs.filter(
            cpu__isnull=False
        ).aggregate(
            avg_cpu=Avg('cpu'),
            max_cpu=Avg('cpu'),
            avg_ram=Avg('ram'),
            max_ram=Avg('ram')
        )
        
        # Timeline
        start_time = run_logs.first().timestamp
        end_time = run_logs.last().timestamp
        duration = end_time - start_time
        
        # Error patterns
        error_messages = run_logs.filter(
            status='error'
        ).values('message').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        return {
            'run_id': run_id,
            'total_events': total_events,
            'error_count': error_count,
            'warning_count': warning_count,
            'error_rate': (error_count / total_events) * 100 if total_events > 0 else 0,
            'start_time': start_time,
            'end_time': end_time,
            'duration': duration,
            'model_name': run_logs.first().model_name,
            'resource_stats': resource_stats,
            'top_errors': list(error_messages)
        }
