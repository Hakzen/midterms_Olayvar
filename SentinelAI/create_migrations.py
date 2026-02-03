#!/usr/bin/env python3
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Sentinel_AI.settings')
django.setup()

from django.core.management import execute_from_command_line

# Create migrations for the new models
execute_from_command_line(['manage.py', 'makemigrations', 'events'])

# Apply migrations
execute_from_command_line(['manage.py', 'migrate'])

print("✅ Database migrations completed!")
