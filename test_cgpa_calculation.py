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

def test_cgpa_calculation():
    """Test CGPA calculation for student 23B81A1260"""
    
    student_id = "23B81A1260"
    print(f"\n=== Testing CGPA Calculation for {student_id} ===")
    
    # Query Firebase for this specific student
    docs = db.collection('student_results').where('student_id', '==', student_id).stream()
    
    calculator = JNTUKCGPACalculator()
    
    for doc in docs:
        data = doc.to_dict()
        print(f"\nDocument: {doc.id}")
        print(f"Stored SGPA: {data.get('sgpa', 'N/A')}")
        
        # Get subjects
        subjects = data.get('subjectGrades', [])
        print(f"Number of subjects: {len(subjects)}")
        
        # Show first few subjects with grades
        for i, subject in enumerate(subjects[:5]):
            print(f"  Subject {i+1}: {subject.get('subject', 'N/A')[:30]} | Grade: {subject.get('grade', 'N/A')} | Credits: {subject.get('credits', 0)}")
        
        # Test CGPA calculation
        try:
            regulation = 'R23'  # Student ID starts with 23
            calculated_cgpa = calculator.calculate_sgpa(subjects, regulation)
            print(f"\n✅ Calculated CGPA: {calculated_cgpa} (type: {type(calculated_cgpa)})")
            
            # Test validation
            if isinstance(calculated_cgpa, (int, float)) and calculated_cgpa >= 0:
                print(f"✅ CGPA validation: PASSED")
                final_cgpa = float(calculated_cgpa)
                print(f"✅ Final CGPA: {final_cgpa}")
            else:
                print(f"❌ CGPA validation: FAILED - {calculated_cgpa}")
                
        except Exception as e:
            print(f"❌ CGPA calculation error: {e}")
            
        # Test manual calculation
        print(f"\n=== Manual Calculation Check ===")
        valid_subjects = [s for s in subjects if s.get('credits', 0) > 0]
        print(f"Valid subjects (credits > 0): {len(valid_subjects)}")
        
        if valid_subjects:
            total_credits = 0
            total_grade_points = 0
            
            grade_points_r23 = {'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C+': 5, 'C': 4, 'D': 3, 'F': 0}
            
            for subject in valid_subjects:
                grade = subject.get('grade', 'F').strip().upper()
                credits = float(subject.get('credits', 3.0))
                points = grade_points_r23.get(grade, 0)
                
                total_credits += credits
                total_grade_points += (points * credits)
                
                print(f"  {subject.get('code', 'N/A')}: {grade} = {points} × {credits} = {points * credits}")
            
            if total_credits > 0:
                manual_cgpa = total_grade_points / total_credits
                print(f"\nManual CGPA: {manual_cgpa:.2f}")
            else:
                print(f"\nNo valid credits found")
        
        break  # Only process first document

if __name__ == "__main__":
    test_cgpa_calculation()
