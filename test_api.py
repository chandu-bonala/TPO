import requests
import json

try:
    url = "http://127.0.0.1:5001/api/tnp/register-range?start=23B81A1201&end=23B81A1205"
    response = requests.get(url)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Success: {data.get('success')}")
        print(f"Count: {data.get('count')}")
        
        if data.get('students'):
            student = data['students'][0]  # Get first student
            print(f"\nFirst Student:")
            print(f"  ID: {student.get('student_id')}")
            print(f"  Branch: {student.get('branch')}")
            print(f"  CGPA: {student.get('cgpa')}")
            print(f"  Backlogs: {student.get('backlogs')}")
            print(f"  Regulation: {student.get('regulation')}")
            print(f"  Eligible: {student.get('eligible')}")
    else:
        print(f"Error: {response.text}")
        
except Exception as e:
    print(f"Error: {e}")
