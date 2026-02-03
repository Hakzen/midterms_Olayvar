#!/usr/bin/env python3
"""
Test all sample log files for AlertAid upload functionality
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

def test_all_uploads():
    """Test all sample file uploads"""
    client = Client()
    
    sample_files = [
        ('sample_logs/sample_logs/normal_training_run.json', 'Normal Training Run'),
        ('sample_logs/sample_logs/error_prone_run.json', 'Error Prone Run'),
        ('sample_logs/sample_logs/resource_spike_run.json', 'Resource Spike Run'),
        ('sample_logs/sample_logs/inference_run.json', 'Inference Run'),
        ('sample_logs/sample_logs/mixed_scenarios.json', 'Mixed Scenarios'),
        ('sample_logs/sample_logs/sample_logs.csv', 'Sample CSV'),
    ]
    
    total_uploaded = 0
    successful_uploads = 0
    
    print("=== Testing All Sample File Uploads ===\n")
    
    for file_path, description in sample_files:
        print(f"Testing: {description}")
        print(f"File: {file_path}")
        print(f"Exists: {os.path.exists(file_path)}")
        
        if os.path.exists(file_path):
            try:
                with open(file_path, 'rb') as f:
                    file_content = f.read()
                
                # Determine content type
                if file_path.endswith('.json'):
                    content_type = 'application/json'
                elif file_path.endswith('.csv'):
                    content_type = 'text/csv'
                else:
                    content_type = 'text/plain'
                
                uploaded_file = SimpleUploadedFile(
                    os.path.basename(file_path),
                    file_content,
                    content_type=content_type
                )
                
                response = client.post('/upload/', {'file': uploaded_file})
                print(f"Status: {response.status_code}")
                
                if response.status_code == 200:
                    try:
                        result = response.json()
                        count = result.get('count', 0)
                        total_uploaded += count
                        successful_uploads += 1
                        print(f"✅ Success: {count} events uploaded")
                    except:
                        print(f"⚠️  Upload succeeded but response parsing failed")
                        successful_uploads += 1
                else:
                    print(f"❌ Failed: {response.content.decode()}")
                    
            except Exception as e:
                print(f"❌ Exception: {str(e)}")
        else:
            print(f"❌ File not found")
        
        print("-" * 50)
    
    print(f"\n=== Upload Summary ===")
    print(f"Total files tested: {len(sample_files)}")
    print(f"Successful uploads: {successful_uploads}")
    print(f"Total events uploaded: {total_uploaded}")
    
    if successful_uploads == len(sample_files):
        print("🎉 ALL UPLOADS SUCCESSFUL!")
    else:
        print(f"⚠️  {len(sample_files) - successful_uploads} uploads failed")
    
    # Test dashboard after uploads
    print(f"\n=== Testing Dashboard After Uploads ===")
    response = client.get('/')
    print(f"Dashboard Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ Dashboard loads successfully with uploaded data")
    else:
        print("❌ Dashboard failed to load")

if __name__ == "__main__":
    test_all_uploads()
