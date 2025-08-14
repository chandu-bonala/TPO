#!/usr/bin/env python3

import os
import sys
import json
from firebase_admin import credentials, firestore, initialize_app

# Set up Firebase
try:
    cred_path = os.path.join(os.path.dirname(__file__), 'serviceAccount.json')
    cred = credentials.Certificate(cred_path)
    app = initialize_app(cred)
    db = firestore.client()
    print("🔥 Firebase initialized")
except Exception as e:
    print(f"❌ Firebase initialization failed: {e}")
    sys.exit(1)

def debug_student_23B81A1260():
    """Debug the specific student showing CGPA 8.8 with 10 backlogs"""
    
    student_id = "23B81A1260"
    print(f"\n=== Debugging Student {student_id} ===")
    
    # Query Firebase for this specific student
    docs = db.collection('student_results').where('student_id', '==', student_id).stream()
    
    all_records = []
    for doc in docs:
        data = doc.to_dict()
        all_records.append(data)
        print(f"\nDocument: {doc.id}")
        print(f"Semester: {data.get('semester', 'N/A')}")
        print(f"Exam Type: {data.get('examType', 'N/A')}")
        print(f"Stored SGPA: {data.get('sgpa', 'N/A')}")
        print(f"Stored CGPA: {data.get('cgpa', 'N/A')}")
        
        # Check subjects and grades
        subjects = data.get('subjectGrades', [])
        print(f"Total subjects: {len(subjects)}")
        
        if subjects:
            fail_grades = []
            for i, subject in enumerate(subjects[:5]):  # Show first 5
                grade = subject.get('grade', 'N/A')
                subject_name = subject.get('subject', 'N/A')[:30]
                credits = subject.get('credits', 0)
                print(f"  Subject {i+1}: {subject_name} | Grade: {grade} | Credits: {credits}")
                
                if grade in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']:
                    fail_grades.append(grade)
            
            if len(subjects) > 5:
                print(f"  ... and {len(subjects) - 5} more subjects")
            
            print(f"Failed grades found: {fail_grades} (Count: {len(fail_grades)})")
    
    print(f"\nTotal records for {student_id}: {len(all_records)}")
    
    # Calculate actual backlogs
    total_backlogs = 0
    all_subjects = []
    
    for record in all_records:
        subjects = record.get('subjectGrades', [])
        for subject in subjects:
            grade = subject.get('grade', '').strip().upper()
            subject_code = subject.get('code', '')
            credits = subject.get('credits', 0)
            
            all_subjects.append({
                'code': subject_code,
                'grade': grade,
                'credits': credits,
                'semester': record.get('semester', 'N/A'),
                'examType': record.get('examType', 'regular')
            })
            
            if grade in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']:
                total_backlogs += 1
    
    print(f"\n=== BACKLOG ANALYSIS ===")
    print(f"Total subjects across all semesters: {len(all_subjects)}")
    print(f"Total backlog count (raw): {total_backlogs}")
    
    # Group by subject code to handle supply exams
    subject_groups = {}
    for subject in all_subjects:
        code = subject['code']
        if code not in subject_groups:
            subject_groups[code] = []
        subject_groups[code].append(subject)
    
    print(f"Unique subject codes: {len(subject_groups)}")
    
    # Count actual backlogs after supply consolidation
    actual_backlogs = 0
    for code, attempts in subject_groups.items():
        # Sort by exam type (regular first, then supply)
        attempts.sort(key=lambda x: x['examType'])
        latest = attempts[-1]  # Get latest attempt
        
        if latest['grade'] in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']:
            actual_backlogs += 1
            print(f"  Backlog subject: {code} | Latest grade: {latest['grade']} | Attempts: {len(attempts)}")
    
    print(f"\nActual backlogs after supply consolidation: {actual_backlogs}")
    
    return actual_backlogs

if __name__ == "__main__":
    debug_student_23B81A1260()
