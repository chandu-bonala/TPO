#!/usr/bin/env python3
"""
Test the TNP API endpoints to verify CGPA calculation
"""

import requests
import json

def test_tnp_api():
    """Test TNP API endpoints"""
    
    print("=== Testing TNP API Endpoints ===")
    
    base_url = "http://127.0.0.1:5001"
    
    # First, test Firebase connection
    print("\n1. Testing Firebase Connection")
    try:
        response = requests.get(f"{base_url}/api/firebase-test")
        print(f"Firebase Test Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Firebase Available: {data.get('firebase_available')}")
            print(f"Documents Found: {data.get('documents_found')}")
            print(f"Sample Students: {len(data.get('sample_students', []))}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Firebase test failed: {e}")
    
    # Test placement analysis (requires login)
    print("\n2. Testing Login")
    session = requests.Session()
    
    try:
        # Login first
        login_data = {
            "email": "admin@scrreddy.edu.in",
            "password": "admin123456"
        }
        
        login_response = session.post(f"{base_url}/api/auth/login", json=login_data)
        print(f"Login Status: {login_response.status_code}")
        
        if login_response.status_code == 200:
            print("Login successful!")
            
            # Test placement analysis
            print("\n3. Testing Placement Analysis API")
            analysis_response = session.get(f"{base_url}/api/placement/students-analysis")
            print(f"Analysis Status: {analysis_response.status_code}")
            
            if analysis_response.status_code == 200:
                data = analysis_response.json()
                
                if data.get('success'):
                    students = data.get('students', [])
                    statistics = data.get('statistics', {})
                    
                    print(f"Total Students: {statistics.get('total_students')}")
                    print(f"Eligible Students: {statistics.get('eligible_students')}")
                    print(f"Average CGPA: {statistics.get('average_cgpa')}")
                    print(f"Regulation Distribution: {statistics.get('regulation_distribution')}")
                    print(f"Branch Statistics: {json.dumps(statistics.get('branch_statistics', {}), indent=2)}")
                    
                    # Show sample students
                    print(f"\nSample Students (first 3):")
                    for i, student in enumerate(students[:3]):
                        print(f"  {i+1}. ID: {student.get('student_id')}")
                        print(f"     Branch: {student.get('branch')}")
                        print(f"     Regulation: {student.get('regulation')}")
                        print(f"     CGPA: {student.get('cgpa')}")
                        print(f"     Backlogs: {student.get('backlogs')}")
                        print(f"     Eligible: {student.get('eligible')}")
                        print(f"     Calculation Method: {student.get('calculation_method')}")
                        print()
                else:
                    print(f"API Error: {data.get('error')}")
            else:
                print(f"Analysis failed: {analysis_response.text}")
        else:
            print(f"Login failed: {login_response.text}")
    
    except Exception as e:
        print(f"API test failed: {e}")
    
    print("\n=== API Test Complete ===")

if __name__ == "__main__":
    test_tnp_api()
