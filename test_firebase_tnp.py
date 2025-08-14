#!/usr/bin/env python3
"""
Test Firebase integration in TNP application
"""
import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_health_with_firebase():
    """Test health endpoint with Firebase status"""
    try:
        response = requests.get(f'{BASE_URL}/api/health')
        print(f"✅ Health Check: {response.status_code}")
        data = response.json()
        print(f"   Firebase Available: {data.get('firebase_available')}")
        print(f"   Data Sources: {data.get('data_sources')}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health Check Failed: {e}")
        return False

def test_firebase_login():
    """Test login and get session"""
    try:
        session = requests.Session()
        login_data = {
            'email': 'admin@scrreddy.edu.in',
            'password': 'admin123456'
        }
        response = session.post(f'{BASE_URL}/api/auth/login', json=login_data)
        print(f"✅ Firebase Login: {response.status_code}")
        return response.status_code == 200, session
    except Exception as e:
        print(f"❌ Login Failed: {e}")
        return False, None

def test_firebase_statistics(session):
    """Test statistics with Firebase"""
    try:
        response = session.get(f'{BASE_URL}/api/tnp/statistics')
        print(f"✅ Firebase Statistics: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Data Source: {data.get('data_source')}")
            print(f"   Firebase Available: {data.get('firebase_available')}")
            stats = data.get('statistics', {})
            print(f"   Total Students: {stats.get('total_students')}")
            print(f"   Eligible Students: {stats.get('eligible_students')}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Statistics Failed: {e}")
        return False

def main():
    print("🔥 Testing Firebase-Enhanced TNP Application")
    print("=" * 60)
    
    # Test 1: Health with Firebase status
    print("\n1. Testing Health Check with Firebase Status...")
    health_ok = test_health_with_firebase()
    
    # Test 2: Login
    print("\n2. Testing Login...")
    login_ok, session = test_firebase_login()
    
    # Test 3: Statistics with Firebase
    print("\n3. Testing Statistics with Firebase...")
    if login_ok:
        stats_ok = test_firebase_statistics(session)
    else:
        print("⚠️ Skipping - login failed")
        stats_ok = False
    
    # Summary
    print("\n" + "=" * 60)
    print("🎯 Firebase Integration Test Summary:")
    print(f"   Health Check: {'✅' if health_ok else '❌'}")
    print(f"   Authentication: {'✅' if login_ok else '❌'}")
    print(f"   Firebase Statistics: {'✅' if stats_ok else '❌'}")
    
    all_passed = all([health_ok, login_ok, stats_ok])
    print(f"\n🏆 Firebase Integration: {'WORKING PERFECTLY! 🔥' if all_passed else 'Some issues found ⚠️'}")

if __name__ == "__main__":
    main()
