from django.core.cache import cache
from django.db import connection
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
import time

class QueryOptimizer:
    """Advanced query optimization and caching utilities"""
    
    @staticmethod
    def get_cached_data(cache_key, query_func, timeout=300):
        """Get data from cache or execute query and cache result"""
        cached_data = cache.get(cache_key)
        if cached_data is not None:
            return cached_data
        
        # Execute query and cache result
        data = query_func()
        cache.set(cache_key, data, timeout)
        return data
    
    @staticmethod
    def invalidate_cache_pattern(pattern):
        """Invalidate cache keys matching a pattern"""
        # This is a simplified version - in production you might use Redis patterns
        keys_to_delete = []
        # Note: Django's default cache backend doesn't support pattern matching
        # This would work better with Redis backend
        for key in cache._cache.keys() if hasattr(cache, '_cache') else []:
            if pattern in str(key):
                keys_to_delete.append(key)
        
        for key in keys_to_delete:
            cache.delete(key)
    
    @staticmethod
    def get_optimized_metrics(time_range_hours=24):
        """Get optimized metrics with smart caching"""
        cache_key = f'optimized_metrics_{time_range_hours}h'
        
        def calculate_metrics():
            from django.db.models import Count, Avg, Max, Min, Q
            from events.models import EventLog
            
            cutoff = timezone.now() - timedelta(hours=time_range_hours)
            queryset = EventLog.objects.filter(timestamp__gte=cutoff)
            
            # Use select_related and prefetch_related for optimization
            metrics = queryset.aggregate(
                total_events=Count('id'),
                error_count=Count('id', filter=Q(status='error')),
                warning_count=Count('id', filter=Q(status='warning')),
                avg_cpu=Avg('cpu'),
                avg_ram=Avg('ram'),
                avg_gpu=Avg('gpu'),
                avg_vram=Avg('vram'),
                max_cpu=Max('cpu'),
                max_ram=Max('ram'),
                max_gpu=Max('gpu'),
                max_vram=Max('vram'),
            )
            
            # Calculate error rate
            total = metrics['total_events']
            metrics['error_rate'] = (metrics['error_count'] / max(total, 1)) * 100
            
            # Get active runs count
            metrics['active_runs'] = queryset.values('run_id').distinct().count()
            
            return metrics
        
        return QueryOptimizer.get_cached_data(cache_key, calculate_metrics, timeout=300)
    
    @staticmethod
    def get_resource_trends(time_range_hours=24, sample_interval=60):
        """Get resource trends with sampling for performance"""
        cache_key = f'resource_trends_{time_range_hours}h_{sample_interval}m'
        
        def calculate_trends():
            from django.db.models import Avg
            from django.db.models.functions import TruncMinute
            from events.models import EventLog
            
            cutoff = timezone.now() - timedelta(hours=time_range_hours)
            
            # Use database-level truncation for better performance
            trends = EventLog.objects.filter(
                timestamp__gte=cutoff
            ).annotate(
                time_bucket=TruncMinute('timestamp')
            ).values('time_bucket').annotate(
                avg_cpu=Avg('cpu'),
                avg_ram=Avg('ram'),
                avg_gpu=Avg('gpu'),
                avg_vram=Avg('vram')
            ).order_by('time_bucket')
            
            # Sample data to reduce payload size
            if len(trends) > 100:
                step = len(trends) // 100
                trends = trends[::step]
            
            return list(trends)
        
        return QueryOptimizer.get_cached_data(cache_key, calculate_trends, timeout=300)
    
    @staticmethod
    def get_top_models(limit=10, time_range_hours=24):
        """Get top models with optimized query"""
        cache_key = f'top_models_{limit}_{time_range_hours}h'
        
        def calculate_top_models():
            from django.db.models import Count, Q
            from events.models import EventLog
            
            cutoff = timezone.now() - timedelta(hours=time_range_hours)
            
            return list(EventLog.objects.filter(
                timestamp__gte=cutoff,
                model_name__isnull=False
            ).values('model_name').annotate(
                event_count=Count('id'),
                error_count=Count('id', filter=Q(status='error')),
                avg_cpu=Avg('cpu'),
                avg_ram=Avg('ram')
            ).order_by('-event_count')[:limit])
        
        return QueryOptimizer.get_cached_data(cache_key, calculate_top_models, timeout=600)
    
    @staticmethod
    def get_error_distribution(limit=10, time_range_hours=24):
        """Get error distribution with caching"""
        cache_key = f'error_dist_{limit}_{time_range_hours}h'
        
        def calculate_error_dist():
            from django.db.models import Count
            from events.models import EventLog
            
            cutoff = timezone.now() - timedelta(hours=time_range_hours)
            
            return list(EventLog.objects.filter(
                timestamp__gte=cutoff,
                status='error'
            ).values('event').annotate(
                count=Count('id')
            ).order_by('-count')[:limit])
        
        return QueryOptimizer.get_cached_data(cache_key, calculate_error_dist, timeout=600)
    
    @staticmethod
    def monitor_query_performance():
        """Monitor and log slow queries"""
        queries = connection.queries
        slow_queries = []
        
        for query in queries:
            if float(query['time']) > 0.1:  # Queries taking more than 100ms
                slow_queries.append({
                    'sql': query['sql'][:200] + '...' if len(query['sql']) > 200 else query['sql'],
                    'time': query['time'],
                    'timestamp': timezone.now()
                })
        
        return slow_queries
    
    @staticmethod
    def get_database_stats():
        """Get database performance statistics"""
        from events.models import EventLog
        
        stats = {
            'total_events': EventLog.objects.count(),
            'table_size': 'Unknown',  # Would need DB-specific queries
            'index_usage': 'Unknown',  # Would need DB-specific queries
            'last_updated': timezone.now()
        }
        
        return stats
    
    @staticmethod
    def cleanup_old_data(retention_days=30):
        """Clean up old data based on retention policy"""
        from events.models import EventLog
        
        cutoff = timezone.now() - timedelta(days=retention_days)
        deleted_count = EventLog.objects.filter(timestamp__lt=cutoff).delete()[0]
        
        # Clear relevant caches
        QueryOptimizer.invalidate_cache_pattern('optimized_metrics')
        QueryOptimizer.invalidate_cache_pattern('resource_trends')
        QueryOptimizer.invalidate_cache_pattern('top_models')
        QueryOptimizer.invalidate_cache_pattern('error_dist')
        
        return deleted_count

class BackgroundTaskManager:
    """Manage background tasks for performance optimization"""
    
    @staticmethod
    def schedule_cache_warmup():
        """Schedule cache warming for common queries"""
        # Warm up common cache keys
        QueryOptimizer.get_optimized_metrics(1)    # 1 hour
        QueryOptimizer.get_optimized_metrics(24)   # 24 hours
        QueryOptimizer.get_resource_trends(24, 60)
        QueryOptimizer.get_top_models(10, 24)
        QueryOptimizer.get_error_distribution(10, 24)
    
    @staticmethod
    def schedule_maintenance():
        """Schedule regular maintenance tasks"""
        # Clean up old data
        from events.models_extended import SystemSettings
        
        try:
            settings = SystemSettings.objects.first()
            if settings:
                deleted = QueryOptimizer.cleanup_old_data(settings.data_retention_days)
                return f"Cleaned up {deleted} old records"
        except Exception as e:
            return f"Maintenance error: {e}"
        
        return "Maintenance completed"
