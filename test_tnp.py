#!/usr/bin/env python3
"""
Test script for TNP-only application
"""
import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_health():
    """Test health check endpoint"""
    try:
        response = requests.get(f'{BASE_URL}/api/health')
        print(f"✅ Health Check: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health Check Failed: {e}")
        return False

def test_login():
    """Test login functionality"""
    try:
        login_data = {
            'email': 'admin@scrreddy.edu.in',
            'password': 'admin123456'
        }
        response = requests.post(f'{BASE_URL}/api/auth/login', json=login_data)
        print(f"✅ Login Test: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.status_code == 200, response.cookies
    except Exception as e:
        print(f"❌ Login Failed: {e}")
        return False, None

def test_tnp_statistics(cookies=None):
    """Test TNP statistics endpoint"""
    try:
        response = requests.get(f'{BASE_URL}/api/tnp/statistics', cookies=cookies)
        print(f"✅ TNP Statistics: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Total Students: {data['statistics']['total_students']}")
            print(f"   Eligible Students: {data['statistics']['eligible_students']}")
            print(f"   Eligibility %: {data['statistics']['eligibility_percentage']}%")
        else:
            print(f"   Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ TNP Statistics Failed: {e}")
        return False

def test_register_range(cookies=None):
    """Test register range query"""
    try:
        params = {'start': '21B81A0101', 'end': '21B81A0105'}
        response = requests.get(f'{BASE_URL}/api/tnp/register-range', params=params, cookies=cookies)
        print(f"✅ Register Range Test: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Found {data['count']} students in range")
            for student in data['students'][:2]:  # Show first 2
                print(f"   - {student['student_id']}: SGPA {student['sgpa']}")
        else:
            print(f"   Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Register Range Failed: {e}")
        return False

def main():
    print("🧪 Testing TNP-Only Application")
    print("=" * 50)
    
    # Test 1: Health Check
    print("\n1. Testing Health Check...")
    health_ok = test_health()
    
    # Test 2: Authentication
    print("\n2. Testing Authentication...")
    login_ok, cookies = test_login()
    
    # Test 3: TNP Statistics (requires auth)
    print("\n3. Testing TNP Statistics...")
    if login_ok:
        stats_ok = test_tnp_statistics(cookies)
    else:
        print("⚠️ Skipping - login failed")
        stats_ok = False
    
    # Test 4: Register Range Query (requires auth)
    print("\n4. Testing Register Range Query...")
    if login_ok:
        range_ok = test_register_range(cookies)
    else:
        print("⚠️ Skipping - login failed")
        range_ok = False
    
    # Summary
    print("\n" + "=" * 50)
    print("🎯 Test Summary:")
    print(f"   Health Check: {'✅' if health_ok else '❌'}")
    print(f"   Authentication: {'✅' if login_ok else '❌'}")
    print(f"   TNP Statistics: {'✅' if stats_ok else '❌'}")
    print(f"   Register Range: {'✅' if range_ok else '❌'}")
    
    all_passed = all([health_ok, login_ok, stats_ok, range_ok])
    print(f"\n🏆 Overall Result: {'ALL TESTS PASSED! 🎉' if all_passed else 'Some tests failed ⚠️'}")

if __name__ == "__main__":
    main()
