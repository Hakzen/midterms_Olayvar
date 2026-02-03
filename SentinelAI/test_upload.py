#!/usr/bin/env python3
"""
Test script for AlertAid file upload functionality
"""

import os
import sys
import django
from django.conf import settings
from django.test import Client
from django.core.files.uploadedfile import SimpleUploadedFile

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AlertAid.settings')
django.setup()

def test_upload():
    """Test file upload functionality"""
    client = Client()
    
    # Test JSON upload
    json_path = 'sample_logs/sample_logs/normal_training_run.json'
    print(f"Testing JSON upload: {json_path}")
    print(f"File exists: {os.path.exists(json_path)}")
    
    if os.path.exists(json_path):
        with open(json_path, 'rb') as f:
            uploaded_file = SimpleUploadedFile(
                'normal_training_run.json',
                f.read(),
                content_type='application/json'
            )
        
        response = client.post('/upload/', {'file': uploaded_file})
        print(f"JSON Upload Status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"JSON Upload Result: {result}")
                print(f"Events uploaded: {result.get('count', 'unknown')}")
            except:
                print(f"JSON Upload Response: {response.content.decode()}")
        else:
            print(f"JSON Upload Error: {response.content.decode()}")
    else:
        print(f"JSON file not found: {json_path}")
    
    # Test CSV upload
    csv_path = 'sample_logs/sample_logs/sample_logs.csv'
    print(f"\nTesting CSV upload: {csv_path}")
    print(f"File exists: {os.path.exists(csv_path)}")
    
    if os.path.exists(csv_path):
        with open(csv_path, 'rb') as f:
            uploaded_csv = SimpleUploadedFile(
                'sample_logs.csv',
                f.read(),
                content_type='text/csv'
            )
        
        response = client.post('/upload/', {'file': uploaded_csv})
        print(f"CSV Upload Status: {response.status_code}")
        
        if response.status_code == 200:
            try:
                result = response.json()
                print(f"CSV Upload Result: {result}")
                print(f"Events uploaded: {result.get('count', 'unknown')}")
            except:
                print(f"CSV Upload Response: {response.content.decode()}")
        else:
            print(f"CSV Upload Error: {response.content.decode()}")
    else:
        print(f"CSV file not found: {csv_path}")

if __name__ == "__main__":
    test_upload()
