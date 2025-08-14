#!/usr/bin/env python3
"""
Test the updated CGPA calculation with duplicate handling for a real student
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import requests
import json

def test_student_with_updated_logic():
    """Test student 23B81A1260 with the updated duplicate handling logic"""
    
    print("=== Testing Updated CGPA Logic for Student 23B81A1260 ===")
    
    try:
        # Test the API endpoint
        url = "http://localhost:5000/api/tnp/register-range"
        params = {
            'start_register': '23B81A1260',
            'end_register': '23B81A1260'
        }
        
        response = requests.get(url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            students = data.get('students', [])
            
            if students:
                student = students[0]
                print(f"Student ID: {student.get('student_id')}")
                print(f"CGPA: {student.get('cgpa')}")
                print(f"Backlogs: {student.get('backlogs')}")
                print(f"Branch: {student.get('branch')}")
                print(f"Regulation: {student.get('regulation')}")
                
                # Check if duplicates were resolved
                duplicates_resolved = student.get('duplicates_resolved', 0)
                if duplicates_resolved > 0:
                    print(f"✅ Duplicates resolved: {duplicates_resolved}")
                    print("✅ Subject consolidation is working!")
                else:
                    print("ℹ️ No duplicates found for this student")
                
                # Check additional metadata
                if 'consolidated_subjects' in student:
                    print(f"Consolidated subjects count: {student.get('consolidated_subjects')}")
                    print(f"Total subjects before consolidation: {student.get('total_subjects', 'N/A')}")
                
                return True
            else:
                print("❌ No students found")
                return False
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing API: {e}")
        return False

if __name__ == "__main__":
    test_student_with_updated_logic()
