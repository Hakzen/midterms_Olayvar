#!/usr/bin/env python3
"""
Sentinel AI Quick Setup Script

This script helps set up Sentinel AI by:
1. Creating and activating virtual environment
2. Installing dependencies
3. Running migrations
4. Generating sample data
5. Starting the development server
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, cwd=None):
    """Run a command and return success status"""
    try:
        result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ {command}")
            return True
        else:
            print(f"✗ {command}")
            print(f"  Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ {command}")
        print(f"  Error: {e}")
        return False

def main():
    print("🚀 Sentinel AI Setup Script")
    print("=" * 50)
    
    # Get current directory
    current_dir = Path(__file__).parent
    print(f"Working directory: {current_dir}")
    
    # Check if we're in the right directory
    if not (current_dir / "manage.py").exists():
        print("❌ Error: manage.py not found. Please run this script from the SentinelAI directory.")
        return False
    
    # Step 1: Create virtual environment
    print("\n📦 Step 1: Creating virtual environment...")
    if not run_command("python -m venv env"):
        print("❌ Failed to create virtual environment")
        return False
    
    # Step 2: Activate virtual environment and install dependencies
    print("\n📦 Step 2: Installing dependencies...")
    if os.name == 'nt':  # Windows
        if not run_command("env\\Scripts\\activate && pip install -r requirements.txt"):
            print("❌ Failed to install dependencies")
            return False
    else:  # macOS/Linux
        if not run_command("source env/bin/activate && pip install -r requirements.txt"):
            print("❌ Failed to install dependencies")
            return False
    
    # Step 3: Run migrations
    print("\n📦 Step 3: Running database migrations...")
    if os.name == 'nt':  # Windows
        if not run_command("env\\Scripts\\activate && python manage.py makemigrations"):
            print("❌ Failed to create migrations")
            return False
        if not run_command("env\\Scripts\\activate && python manage.py migrate"):
            print("❌ Failed to apply migrations")
            return False
    else:  # macOS/Linux
        if not run_command("source env/bin/activate && python manage.py makemigrations"):
            print("❌ Failed to create migrations")
            return False
        if not run_command("source env/bin/activate && python manage.py migrate"):
            print("❌ Failed to apply migrations")
            return False
    
    # Step 4: Generate sample data
    print("\n📦 Step 4: Generating sample data...")
    if os.name == 'nt':  # Windows
        if not run_command("env\\Scripts\\activate && cd sample_logs && python generate_logs.py"):
            print("⚠️ Failed to generate sample data (optional)")
    else:  # macOS/Linux
        if not run_command("source env/bin/activate && cd sample_logs && python generate_logs.py"):
            print("⚠️ Failed to generate sample data (optional)")
    
    # Step 5: Start development server
    print("\n🚀 Step 5: Starting development server...")
    print("🌐 Sentinel AI will be available at: http://127.0.0.1:8000")
    print("📊 Upload sample log files from the 'sample_logs' directory to see the dashboard in action!")
    print("\n" + "=" * 50)
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    if os.name == 'nt':  # Windows
        os.system("env\\Scripts\\activate && python manage.py runserver")
    else:  # macOS/Linux
        os.system("source env/bin/activate && python manage.py runserver")

if __name__ == "__main__":
    main()
