#!/usr/bin/env python3

import os
import sys
import json
from firebase_admin import credentials, firestore, initialize_app

# Add the current directory to sys.path to import cgpa_calculator
sys.path.append(os.path.dirname(__file__))
from cgpa_calculator import JNTUKCGPACalculator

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

def test_backlog_calculation():
    """Test backlog calculation for student 23B81A1260"""
    
    student_id = "23B81A1260"
    print(f"\n=== Testing Backlog Calculation for {student_id} ===")
    
    # Query Firebase for this specific student
    docs = db.collection('student_results').where('student_id', '==', student_id).stream()
    
    for doc in docs:
        data = doc.to_dict()
        print(f"\nDocument: {doc.id}")
        
        # Get subjects
        subjects = data.get('subjectGrades', [])
        print(f"Total subjects: {len(subjects)}")
        
        # Count backlogs - old way (all subjects)
        old_backlogs = 0
        for subject in subjects:
            grade = subject.get('grade', '').strip().upper()
            if grade in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']:
                old_backlogs += 1
        
        # Count backlogs - new way (only credit-bearing subjects)
        new_backlogs = 0
        credit_bearing_subjects = []
        non_credit_subjects = []
        
        for subject in subjects:
            grade = subject.get('grade', '').strip().upper()
            credits = float(subject.get('credits', 0))
            
            if credits > 0:
                credit_bearing_subjects.append(subject)
                if grade in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']:
                    new_backlogs += 1
            else:
                non_credit_subjects.append(subject)
        
        print(f"\n=== Backlog Analysis ===")
        print(f"Credit-bearing subjects: {len(credit_bearing_subjects)}")
        print(f"Non-credit subjects: {len(non_credit_subjects)}")
        print(f"Old backlog count (all subjects): {old_backlogs}")
        print(f"New backlog count (credit-bearing only): {new_backlogs}")
        
        print(f"\n=== Credit-bearing Subjects ===")
        for subject in credit_bearing_subjects:
            grade = subject.get('grade', 'N/A')
            credits = subject.get('credits', 0)
            code = subject.get('code', 'N/A')
            print(f"  {code}: Grade {grade}, Credits {credits}")
        
        print(f"\n=== Non-credit Subjects ===")
        for subject in non_credit_subjects:
            grade = subject.get('grade', 'N/A')
            credits = subject.get('credits', 0)
            code = subject.get('code', 'N/A')
            subject_name = subject.get('subject', 'N/A')[:40]
            print(f"  {code}: Grade {grade}, Credits {credits} ({subject_name})")
        
        break  # Only process first document

if __name__ == "__main__":
    test_backlog_calculation()
