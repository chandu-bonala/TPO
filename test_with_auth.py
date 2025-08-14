#!/usr/bin/env python3

import requests
import json

def test_with_auth():
    """Test the API with authentication"""
    
    base_url = 'http://127.0.0.1:5001'
    
    # First, login to get session
    login_url = f'{base_url}/api/auth/login'
    login_data = {
        'username': 'admin',
        'password': 'admin123'  # Default admin password
    }
    
    session = requests.Session()
    
    print("=== Attempting Login ===")
    login_response = session.post(login_url, json=login_data)
    print(f"Login Status: {login_response.status_code}")
    
    if login_response.status_code != 200:
        print(f"❌ Login failed: {login_response.text}")
        return
    
    print("✅ Login successful!")
    
    # Now test the placement analysis endpoint
    api_url = f'{base_url}/api/placement/students-analysis'
    
    # Test 1: Student 23B81A1260 (was showing 8.8 CGPA with 10 backlogs)
    print("\n=== Testing Student 23B81A1260 (CGPA/Backlog Fix) ===")
    params = {
        'start': '23B81A1260', 
        'end': '23B81A1260', 
        'min_cgpa': 0, 
        'max_backlogs': 20
    }
    
    try:
        response = session.get(api_url, params=params, timeout=30)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            students = data.get('students', [])
            print(f"Students returned: {len(students)}")
            
            if students:
                student = students[0]
                print(f"Student ID: {student['student_id']}")
                print(f"CGPA: {student['cgpa']} (should be low, not 8.8)")
                print(f"Backlogs: {student['backlogs']} (should be 5, not 10)")
                print(f"Eligibility: {student.get('eligibility', 'N/A')}")
                print(f"Branch: {student.get('branch', 'N/A')}")
                print(f"Regulation: {student.get('regulation', 'N/A')}")
                
                # Check if the fix worked
                if student['cgpa'] != 8.8:
                    print("✅ CGPA fix working - no longer showing false 8.8")
                else:
                    print("❌ CGPA still showing wrong value 8.8")
                    
                if student['backlogs'] == 5:
                    print("✅ Backlog fix working - showing 5 instead of 10")
                else:
                    print(f"❌ Backlog count still wrong: {student['backlogs']}")
            else:
                print("❌ No students found")
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    print("\n" + "="*60)
    
    # Test 2: Check eligibility filters - students with CGPA >= 7 and backlogs <= 0
    print("=== Testing Eligibility Filter (Min CGPA 7, Max Backlogs 0) ===")
    params = {
        'start': '23B81A1201', 
        'end': '23B81A1266', 
        'min_cgpa': 7.0, 
        'max_backlogs': 0
    }
    
    try:
        response = session.get(api_url, params=params, timeout=30)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            students = data.get('students', [])
            print(f"Students returned with filters (CGPA≥7, Backlogs≤0): {len(students)}")
            
            for i, student in enumerate(students[:5]):  # Show first 5
                cgpa = student['cgpa']
                backlogs = student['backlogs']
                eligibility = student.get('eligibility', 'N/A')
                
                print(f"  Student {i+1}: {student['student_id']}")
                print(f"    CGPA: {cgpa} | Backlogs: {backlogs} | Eligibility: {eligibility}")
                
                # Check if logic is correct
                if cgpa >= 7.0 and backlogs <= 0:
                    if eligibility == 'Eligible':
                        print(f"    ✅ Correct: Meets criteria and shows Eligible")
                    else:
                        print(f"    ❌ Wrong: Meets criteria but shows {eligibility}")
                else:
                    print(f"    ❌ Student shouldn't be in filtered results!")
                    
            # Summary
            eligible_count = len([s for s in students if s.get('eligibility') == 'Eligible'])
            not_eligible_count = len([s for s in students if s.get('eligibility') == 'Not Eligible'])
            
            print(f"\nSummary for filtered students:")
            print(f"  Total returned: {len(students)}")
            print(f"  Showing 'Eligible': {eligible_count}")
            print(f"  Showing 'Not Eligible': {not_eligible_count}")
            
            if not_eligible_count > 0:
                print("❌ ERROR: Some filtered students still showing as 'Not Eligible'!")
                print("   This means the filter vs eligibility logic is broken.")
            else:
                print("✅ SUCCESS: All filtered students correctly show as 'Eligible'")
                
        else:
            print(f"❌ Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_with_auth()
