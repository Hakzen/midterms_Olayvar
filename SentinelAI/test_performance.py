#!/usr/bin/env python3
import os
import django
import time

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Sentinel_AI.settings')
django.setup()

from django.test import Client
from events.performance_optimizer import QueryOptimizer, BackgroundTaskManager

# Create test client
c = Client()

# Test optimized dashboard
print("Testing optimized dashboard...")
start_time = time.time()
response = c.get('/')
end_time = time.time()

print(f"Dashboard Status: {response.status_code}")
print(f"Response Time: {end_time - start_time:.3f}s")

if response.status_code == 200:
    print("✅ Optimized dashboard loads successfully")
else:
    print(f"❌ Error: {response.content.decode('utf-8')[:200]}")

# Test QueryOptimizer directly
print("\nTesting QueryOptimizer...")
try:
    # Test cached metrics
    metrics = QueryOptimizer.get_optimized_metrics(24)
    print(f"✅ Metrics retrieved: {len(metrics)} fields")
    
    # Test resource trends
    trends = QueryOptimizer.get_resource_trends(24, 60)
    print(f"✅ Resource trends: {len(trends)} data points")
    
    # Test top models
    models = QueryOptimizer.get_top_models(10, 24)
    print(f"✅ Top models: {len(models)} models")
    
    # Test error distribution
    errors = QueryOptimizer.get_error_distribution(10, 24)
    print(f"✅ Error distribution: {len(errors)} categories")
    
    # Test performance monitoring
    slow_queries = QueryOptimizer.monitor_query_performance()
    print(f"✅ Performance monitoring: {len(slow_queries)} slow queries")
    
    # Test database stats
    db_stats = QueryOptimizer.get_database_stats()
    print(f"✅ Database stats: {db_stats['total_events']} total events")
    
except Exception as e:
    print(f"❌ QueryOptimizer error: {e}")

# Test background tasks
print("\nTesting BackgroundTaskManager...")
try:
    result = BackgroundTaskManager.schedule_cache_warmup()
    print(f"✅ Cache warmup completed")
    
    result = BackgroundTaskManager.schedule_maintenance()
    print(f"✅ Maintenance: {result}")
    
except Exception as e:
    print(f"❌ BackgroundTaskManager error: {e}")

print("\n🚀 Performance optimization implementation complete!")
