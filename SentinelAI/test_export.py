#!/usr/bin/env python3
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Sentinel_AI.settings')
django.setup()

from django.test import Client

# Create test client
c = Client()

# Test export data endpoint
response = c.get('/export/data/')
print(f'Export Data Status: {response.status_code}')
if response.status_code == 200:
    print(f'Content-Type: {response.get("Content-Type")}')
    print(f'Content-Disposition: {response.get("Content-Disposition")}')
    print(f'Response Size: {len(response.content)} bytes')
    # Show first few lines
    content = response.content.decode('utf-8')
    lines = content.split('\n')[:5]
    print('First 5 lines:')
    for i, line in enumerate(lines):
        print(f'{i+1}: {line}')
else:
    print(f'Error: {response.content.decode("utf-8")[:200]}')

print('\n' + '='*50 + '\n')

# Test export summary endpoint
response = c.get('/export/summary/')
print(f'Export Summary Status: {response.status_code}')
if response.status_code == 200:
    print(f'Content-Type: {response.get("Content-Type")}')
    print(f'Content-Disposition: {response.get("Content-Disposition")}')
    print(f'Response Size: {len(response.content)} bytes')
    # Show first few lines
    content = response.content.decode('utf-8')
    lines = content.split('\n')[:5]
    print('First 5 lines:')
    for i, line in enumerate(lines):
        print(f'{i+1}: {line}')
else:
    print(f'Error: {response.content.decode("utf-8")[:200]}')
