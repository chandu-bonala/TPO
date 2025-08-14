#!/usr/bin/env python3

# Simple test to check what's actually in the data
# Let's manually check a few students to see their grades

try:
    from firebase_config import get_firestore_client
    
    db = get_firestore_client()
    
    # Check the students from the screenshot
    student_ids = ["23B81A1201", "23B81A1202", "23B81A1203"]
    
    print("=== MANUAL BACKLOG VERIFICATION ===")
    print("Checking actual grade data from Firebase...")
    print()
    
    for student_id in student_ids:
        print(f"Student: {student_id}")
        print("-" * 30)
        
        doc = db.collection('students').document(student_id).get()
        
        if doc.exists:
            data = doc.to_dict()
            
            # Look for subject grades
            subject_grades = (data.get('subjectGrades', []) or 
                            data.get('subjects', []) or 
                            data.get('subject_grades', []) or 
                            data.get('grades', []))
            
            if subject_grades:
                print(f"Total subjects found: {len(subject_grades)}")
                
                backlog_count = 0
                zero_credit_failed = 0
                
                for i, subject in enumerate(subject_grades):
                    if isinstance(subject, dict):
                        code = subject.get('code', subject.get('subject_code', 'Unknown'))
                        grade = subject.get('grade', 'N/A')
                        credits = subject.get('credits', 0)
                        
                        # Show first 10 subjects as sample
                        if i < 10:
                            print(f"  {code}: {grade} ({credits} credits)")
                        
                        # Count backlogs
                        if credits > 0 and grade in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']:
                            backlog_count += 1
                        elif credits == 0 and grade in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']:
                            zero_credit_failed += 1
                
                if len(subject_grades) > 10:
                    print(f"  ... and {len(subject_grades) - 10} more subjects")
                
                print()
                print(f"Credit-bearing backlogs: {backlog_count}")
                print(f"Zero-credit failed subjects: {zero_credit_failed}")
                print(f"Total failed subjects: {backlog_count + zero_credit_failed}")
                
                if backlog_count == 0:
                    print("✅ No credit-bearing backlogs found - this is correct!")
                else:
                    print(f"⚠️  Should show {backlog_count} backlogs")
                    
            else:
                print("No subject grades found")
        else:
            print("Student not found")
        
        print()
        print("=" * 50)
        print()

except ImportError:
    print("Firebase not available, checking app logic instead...")
    
    # Alternative: just show the logic
    print("BACKLOG CALCULATION LOGIC:")
    print("1. Only count subjects with credits > 0")
    print("2. Only count if grade is in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']")
    print("3. Each subject code counted only once (best grade)")
    print()
    print("If all students show 0 backlogs, it means:")
    print("- No student has any failed credit-bearing subjects, OR")
    print("- All failed subjects are 0-credit administrative subjects")
    print("- This could be correct for high-performing students")

except Exception as e:
    print(f"Error: {e}")
    print("Unable to check Firebase data")
