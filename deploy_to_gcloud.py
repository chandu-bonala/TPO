#!/usr/bin/env python3
"""
Google Cloud Deployment Script for TNP System
This script helps deploy the TNP application to Google Cloud App Engine
"""

import os
import sys
import json
import subprocess
import zipfile
from pathlib import Path

def check_gcloud_installation():
    """Check if gcloud CLI is installed"""
    try:
        result = subprocess.run(['gcloud', '--version'], 
                              capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            print("✅ Google Cloud SDK is installed")
            print(result.stdout)
            return True
        else:
            print("❌ Google Cloud SDK not found")
            return False
    except FileNotFoundError:
        print("❌ Google Cloud SDK not found")
        return False

def install_gcloud_sdk():
    """Instructions to install Google Cloud SDK"""
    print("\n🔧 Please install Google Cloud SDK manually:")
    print("1. Download from: https://cloud.google.com/sdk/docs/install-sdk#windows")
    print("2. Run the installer and follow the setup wizard")
    print("3. Restart your terminal/PowerShell")
    print("4. Run this script again")
    return False

def authenticate_gcloud():
    """Authenticate with Google Cloud"""
    try:
        print("🔐 Authenticating with Google Cloud...")
        print("⚠️  IMPORTANT: Use the same Google account that owns Firebase project 'plant-ec218'")
        print("   Your Firebase service account is: firebase-adminsdk-fbsvc@plant-ec218.iam.gserviceaccount.com")
        
        subprocess.run(['gcloud', 'auth', 'login'], shell=True, check=True)
        
        print("🎯 Setting project to plant-ec218 (same as Firebase)...")
        subprocess.run(['gcloud', 'config', 'set', 'project', 'plant-ec218'], 
                      shell=True, check=True)
        
        # Verify the account has access
        print("🔍 Verifying account access...")
        result = subprocess.run(['gcloud', 'projects', 'describe', 'plant-ec218'], 
                              capture_output=True, text=True, shell=True)
        if result.returncode != 0:
            print("❌ Your account doesn't have access to project 'plant-ec218'")
            print("   Please use the Google account that owns the Firebase project")
            return False
        
        print("✅ Authentication successful!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Authentication failed: {e}")
        print("💡 Make sure you're using the Google account that owns Firebase project 'plant-ec218'")
        return False

def enable_apis():
    """Enable required Google Cloud APIs"""
    apis = [
        'appengine.googleapis.com',
        'cloudbuild.googleapis.com',
        'firestore.googleapis.com'
    ]
    
    print("🔌 Enabling required APIs...")
    for api in apis:
        try:
            subprocess.run(['gcloud', 'services', 'enable', api], 
                          shell=True, check=True)
            print(f"✅ Enabled {api}")
        except subprocess.CalledProcessError:
            print(f"⚠️ Failed to enable {api} (might already be enabled)")

def initialize_app_engine():
    """Initialize App Engine application"""
    try:
        print("🏗️ Initializing App Engine...")
        result = subprocess.run(['gcloud', 'app', 'describe'], 
                              capture_output=True, text=True, shell=True)
        
        if result.returncode == 0:
            print("✅ App Engine already initialized")
            return True
        else:
            print("Creating new App Engine application...")
            subprocess.run(['gcloud', 'app', 'create', '--region=us-central1'], 
                          shell=True, check=True)
            print("✅ App Engine initialized successfully!")
            return True
    except subprocess.CalledProcessError as e:
        print(f"❌ App Engine initialization failed: {e}")
        return False

def deploy_application():
    """Deploy the application to App Engine"""
    try:
        print("🚀 Deploying application to Google Cloud...")
        print("This may take 2-5 minutes...")
        
        # Change to project directory
        project_dir = Path(__file__).parent
        os.chdir(project_dir)
        
        # Deploy with app.yaml
        subprocess.run(['gcloud', 'app', 'deploy', 'app.yaml', '--quiet'], 
                      shell=True, check=True)
        
        print("✅ Deployment successful!")
        
        # Get the deployed URL
        result = subprocess.run(['gcloud', 'app', 'browse', '--no-launch-browser'], 
                              capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            print(f"🌐 Your application is live at: {result.stdout.strip()}")
        
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Deployment failed: {e}")
        return False

def main():
    """Main deployment function"""
    print("🚀 Google Cloud Deployment Script for TNP System")
    print("=" * 50)
    
    # Check if gcloud is installed
    if not check_gcloud_installation():
        install_gcloud_sdk()
        return False
    
    # Authenticate
    if not authenticate_gcloud():
        return False
    
    # Enable APIs
    enable_apis()
    
    # Initialize App Engine
    if not initialize_app_engine():
        return False
    
    # Deploy application
    if not deploy_application():
        return False
    
    print("\n🎉 Deployment completed successfully!")
    print("Your TNP system is now live on Google Cloud!")
    print("URL: https://plant-ec218.uc.r.appspot.com")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
