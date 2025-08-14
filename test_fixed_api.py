#!/usr/bin/env python3

import requests
import json

def test_student_fix():
    """Test if the CGPA and eligibility fixes work"""
    
    url = 'http://127.0.0.1:5001/api/placement/students-analysis'
    
    # Test 1: Student 23B81A1260 (was showing 8.8 CGPA with 10 backlogs)
    print("=== Testing Student 23B81A1260 (CGPA/Backlog Fix) ===")
    params = {
        'start': '23B81A1260', 
        'end': '23B81A1260', 
        'min_cgpa': 0, 
        'max_backlogs': 20
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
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
            else:
                print("❌ No students found")
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
    
    print("\n" + "="*50)
    
    # Test 2: Check eligibility filters
    print("=== Testing Eligibility Filter (Min CGPA 7, Max Backlogs 0) ===")
    params = {
        'start': '23B81A1201', 
        'end': '23B81A1266', 
        'min_cgpa': 7.0, 
        'max_backlogs': 0
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            students = data.get('students', [])
            print(f"Students returned with filters: {len(students)}")
            
            for i, student in enumerate(students[:3]):  # Show first 3
                print(f"  Student {i+1}: {student['student_id']}")
                print(f"    CGPA: {student['cgpa']}")
                print(f"    Backlogs: {student['backlogs']}")
                print(f"    Eligibility: {student.get('eligibility', 'N/A')}")
                
            # Check if any students meet criteria but show as "Not Eligible"
            eligible_count = len([s for s in students if s.get('eligibility') == 'Eligible'])
            not_eligible_count = len([s for s in students if s.get('eligibility') == 'Not Eligible'])
            
            print(f"\nSummary:")
            print(f"  Eligible: {eligible_count}")
            print(f"  Not Eligible: {not_eligible_count}")
            
            if not_eligible_count > 0:
                print("❌ Some students still showing as 'Not Eligible' despite passing filters!")
            else:
                print("✅ All filtered students showing as 'Eligible'")
                
        else:
            print(f"❌ Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_student_fix()
