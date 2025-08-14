#!/usr/bin/env python3

import requests
import json

def test_student_1260_api():
    """Test the API for student 23B81A1260 specifically"""
    
    print("=== Testing Student 23B81A1260 via API ===")
    
    url = 'http://127.0.0.1:5001/api/tnp/register-range'
    params = {
        'start': '23B81A1260', 
        'end': '23B81A1260'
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
                print(f"CGPA: {student['cgpa']} (should be 8.8)")
                print(f"Backlogs: {student['backlogs']} (should be 0)")
                print(f"Branch: {student.get('branch', 'N/A')}")
                print(f"Regulation: {student.get('regulation', 'N/A')}")
                print(f"Eligibility: {student.get('eligibility', 'N/A')}")
                
                # Check if this matches our calculation
                expected_cgpa = 8.8
                expected_backlogs = 0
                
                if abs(student['cgpa'] - expected_cgpa) < 0.1:
                    print(f"✅ CGPA matches expected value")
                else:
                    print(f"❌ CGPA mismatch: got {student['cgpa']}, expected {expected_cgpa}")
                
                if student['backlogs'] == expected_backlogs:
                    print(f"✅ Backlogs match expected value")
                else:
                    print(f"❌ Backlogs mismatch: got {student['backlogs']}, expected {expected_backlogs}")
            else:
                print("❌ No students found")
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    test_student_1260_api()
