#!/usr/bin/env python3
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Sentinel_AI.settings')
django.setup()

from django.test import Client
from events.models_extended import AlertThreshold, SystemSettings, create_default_settings

# Create test client
c = Client()

# Test alert thresholds page
response = c.get('/alerts/')
print(f'Alert Thresholds Status: {response.status_code}')
if response.status_code == 200:
    print('✅ Alert thresholds page loads successfully')
else:
    print(f'❌ Error: {response.content.decode("utf-8")[:200]}')

# Test settings page
response = c.get('/settings/')
print(f'Settings Page Status: {response.status_code}')
if response.status_code == 200:
    print('✅ Settings page loads successfully')
else:
    print(f'❌ Error: {response.content.decode("utf-8")[:200]}')

# Create a test threshold
try:
    create_default_settings()
    threshold = AlertThreshold.objects.create(
        name="Test CPU Alert",
        threshold_type="cpu",
        value=80.0,
        operator=">",
        severity="warning"
    )
    print(f'✅ Created test threshold: {threshold}')
except Exception as e:
    print(f'❌ Error creating threshold: {e}')

# Test creating threshold via form
response = c.post('/alerts/', {
    'name': 'High RAM Alert',
    'threshold_type': 'ram',
    'value': 10.0,
    'operator': '>',
    'severity': 'critical'
})
print(f'Create Threshold Status: {response.status_code}')
if response.status_code == 302:  # Redirect after successful creation
    print('✅ Threshold creation successful')
else:
    print(f'❌ Threshold creation failed')

# Check total thresholds
total_thresholds = AlertThreshold.objects.filter(is_active=True).count()
print(f'Total active thresholds: {total_thresholds}')
