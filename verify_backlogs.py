import requests
import json

def test_backlog_calculation():
    """Test actual backlog calculation for a few students"""
    
    # Test with the range shown in the screenshot
    url = "http://127.0.0.1:5001/tnp/register-range"
    data = {
        "start_register": "23B81A1201",
        "end_register": "23B81A1210"
    }
    
    response = requests.post(url, json=data)
    
    if response.status_code == 200:
        students = response.json()
        
        print("=== Backlog Verification ===")
        print(f"Total students: {len(students)}")
        print()
        
        for i, student in enumerate(students[:5]):  # Check first 5 students
            print(f"Student {i+1}: {student['student_id']}")
            print(f"  CGPA: {student['cgpa']}")
            print(f"  Backlogs: {student['backlogs']}")
            print(f"  Branch: {student['branch']}")
            
            # Check if this student has any failed subjects
            if 'semesters' in student:
                total_failed_subjects = 0
                for sem_name, subjects in student['semesters'].items():
                    failed_in_sem = 0
                    for subject in subjects:
                        # Check if subject has credits and failed grade
                        credits = subject.get('credits', 0)
                        grade = subject.get('grade', '')
                        
                        if credits > 0 and grade in ['F', 'Ab']:
                            failed_in_sem += 1
                            total_failed_subjects += 1
                            print(f"    {sem_name}: {subject['subject_code']} - {grade} ({credits} credits)")
                
                print(f"  Total failed credit-bearing subjects: {total_failed_subjects}")
                
                if total_failed_subjects != student['backlogs']:
                    print(f"  ⚠️  MISMATCH: API shows {student['backlogs']} but calculated {total_failed_subjects}")
                else:
                    print(f"  ✅ Backlog count matches")
            
            print("-" * 50)
    
    else:
        print(f"Error: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    test_backlog_calculation()
