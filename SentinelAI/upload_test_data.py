#!/usr/bin/env python3
import os
import json
import django
from django.conf import settings

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Sentinel_AI.settings')
django.setup()

from django.test import Client
from events.models import EventLog

# Create test client
c = Client()

# Sample log data with resource metrics
sample_data = [
    {
        'timestamp': '2026-02-04T10:00:00Z',
        'run_id': 'test_run_001',
        'event': 'training_step',
        'status': 'info',
        'message': 'Starting training',
        'cpu': 45.2,
        'ram': 8.1,
        'gpu': 78.5,
        'vram': 6.2,
        'model_name': 'test-model',
        'dataset': 'test-data'
    },
    {
        'timestamp': '2026-02-04T10:05:00Z',
        'run_id': 'test_run_001',
        'event': 'training_step',
        'status': 'info',
        'message': 'Training step 1',
        'cpu': 67.8,
        'ram': 9.3,
        'gpu': 85.2,
        'vram': 7.1,
        'model_name': 'test-model',
        'dataset': 'test-data'
    },
    {
        'timestamp': '2026-02-04T10:10:00Z',
        'run_id': 'test_run_001',
        'event': 'training_step',
        'status': 'warning',
        'message': 'High CPU usage',
        'cpu': 92.1,
        'ram': 10.5,
        'gpu': 88.7,
        'vram': 8.3,
        'model_name': 'test-model',
        'dataset': 'test-data'
    }
]

# Create a temporary JSON file
with open('temp_test_data.json', 'w') as f:
    json.dump(sample_data, f)

# Upload the file
with open('temp_test_data.json', 'rb') as f:
    response = c.post('/upload/', {'file': f})

print(f'Upload Status: {response.status_code}')
if response.status_code == 200:
    result = response.json()
    print(f'Uploaded {result.get("count", 0)} logs')

# Clean up
os.remove('temp_test_data.json')

# Check total events in database
total_events = EventLog.objects.count()
print(f'Total events in database: {total_events}')
