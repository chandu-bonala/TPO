import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from firebase_config import get_firestore_client
from cgpa_calculator import JNTUKCGPACalculator

def check_actual_backlogs():
    """Check actual backlog data from Firebase"""
    
    db = get_firestore_client()
    calculator = JNTUKCGPACalculator()
    
    # Check the students from the screenshot
    student_ids = ["23B81A1201", "23B81A1202", "23B81A1203", "23B81A1204", "23B81A1205", "23B81A1206"]
    
    print("=== Direct Firebase Backlog Check ===")
    
    for student_id in student_ids:
        try:
            doc = db.collection('students').document(student_id).get()
            
            if doc.exists:
                data = doc.to_dict()
                print(f"\nStudent: {student_id}")
                
                # Check all semesters for failed subjects
                total_backlogs = 0
                all_failed_subjects = []
                
                if 'semesters' in data:
                    for sem_name, subjects in data['semesters'].items():
                        print(f"  {sem_name}:")
                        
                        for subject in subjects:
                            credits = subject.get('credits', 0)
                            grade = subject.get('grade', '')
                            subject_code = subject.get('subject_code', 'Unknown')
                            
                            # Only count credit-bearing failed subjects
                            if credits > 0 and grade in ['F', 'Ab']:
                                total_backlogs += 1
                                all_failed_subjects.append(f"{subject_code} ({grade}, {credits} credits)")
                                print(f"    ❌ {subject_code}: {grade} ({credits} credits) - BACKLOG")
                            elif credits == 0 and grade in ['F', 'Ab']:
                                print(f"    ⚪ {subject_code}: {grade} ({credits} credits) - NOT COUNTED (0 credits)")
                
                print(f"  Total Credit-bearing Backlogs: {total_backlogs}")
                
                if all_failed_subjects:
                    print(f"  Failed Subjects: {', '.join(all_failed_subjects)}")
                else:
                    print(f"  ✅ No failed credit-bearing subjects found")
                
            else:
                print(f"Student {student_id} not found in database")
                
        except Exception as e:
            print(f"Error checking {student_id}: {e}")

if __name__ == "__main__":
    check_actual_backlogs()
