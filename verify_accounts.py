#!/usr/bin/env python3
"""
Account Verification Script
This script helps verify which Google accounts you're using for Cloud and Firebase
"""

import subprocess
import json

def check_current_gcloud_account():
    """Check currently authenticated Google Cloud account"""
    try:
        result = subprocess.run(['gcloud', 'auth', 'list', '--format=json'], 
                              capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            accounts = json.loads(result.stdout)
            active_account = None
            for account in accounts:
                if account.get('status') == 'ACTIVE':
                    active_account = account['account']
                    break
            
            print("🔍 Current Google Cloud Account:")
            if active_account:
                print(f"   ✅ {active_account}")
                return active_account
            else:
                print("   ❌ No active account found")
                return None
        else:
            print("❌ Google Cloud SDK not found or not authenticated")
            return None
    except Exception as e:
        print(f"❌ Error checking account: {e}")
        return None

def check_firebase_project():
    """Check Firebase service account details"""
    try:
        with open('serviceAccount.json', 'r') as f:
            service_account = json.load(f)
        
        print("\n🔍 Firebase Service Account Details:")
        print(f"   Project ID: {service_account.get('project_id')}")
        print(f"   Client Email: {service_account.get('client_email')}")
        
        return service_account.get('project_id')
    except Exception as e:
        print(f"❌ Error reading Firebase service account: {e}")
        return None

def check_project_access(project_id):
    """Check if current account has access to the project"""
    try:
        result = subprocess.run(['gcloud', 'projects', 'describe', project_id], 
                              capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            print(f"   ✅ You have access to project '{project_id}'")
            return True
        else:
            print(f"   ❌ You don't have access to project '{project_id}'")
            return False
    except Exception as e:
        print(f"❌ Error checking project access: {e}")
        return False

def main():
    """Main verification function"""
    print("🔍 Google Cloud & Firebase Account Verification")
    print("=" * 50)
    
    # Check current Google Cloud account
    gcloud_account = check_current_gcloud_account()
    
    # Check Firebase project
    firebase_project = check_firebase_project()
    
    if gcloud_account and firebase_project:
        print(f"\n🔍 Checking access to Firebase project '{firebase_project}'...")
        has_access = check_project_access(firebase_project)
        
        if has_access:
            print("\n✅ ACCOUNT CONFIGURATION IS CORRECT!")
            print("   You can proceed with deployment.")
            print(f"   Your app will be deployed to: https://{firebase_project}.uc.r.appspot.com")
        else:
            print("\n❌ ACCOUNT MISMATCH DETECTED!")
            print("   Solutions:")
            print("   1. Login with the Google account that owns Firebase project")
            print("   2. Or add your current account as owner to the Firebase project")
            print("   3. Or create a new Firebase project in your current account")
    else:
        print("\n❌ Cannot verify account configuration")
        print("   Please ensure Google Cloud SDK is installed and you're authenticated")

if __name__ == "__main__":
    main()
