import requests
import json

# Test if the duplicate subject consolidation is working correctly
def test_student_cgpa_calculation():
    url = "http://127.0.0.1:5001/tnp/register-range"
    
    # Test student 23B81A1201 (showing CGPA 5.64 in the screenshot)
    data = {
        "start_register": "23B81A1201",
        "end_register": "23B81A1201"
    }
    
    try:
        response = requests.post(url, json=data)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            if result['students']:
                student = result['students'][0]
                print(f"\n=== Student {student['student_id']} ===")
                print(f"CGPA: {student['cgpa']}")
                print(f"Backlogs: {student['backlogs']}")
                print(f"Total Subjects: {len(student.get('all_subjects', []))}")
                
                # Check if there are any duplicate subject codes
                subject_codes = []
                for subject in student.get('all_subjects', []):
                    subject_codes.append(subject.get('subject_code', ''))
                
                unique_codes = set(subject_codes)
                print(f"Unique Subject Codes: {len(unique_codes)}")
                print(f"Total Subject Entries: {len(subject_codes)}")
                
                if len(unique_codes) < len(subject_codes):
                    print("⚠️  Duplicate subjects detected in response!")
                    duplicates = [code for code in subject_codes if subject_codes.count(code) > 1]
                    print(f"Duplicate codes: {set(duplicates)}")
                else:
                    print("✅ No duplicate subjects in response - consolidation working!")
                
        else:
            print(f"Error: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_student_cgpa_calculation()
