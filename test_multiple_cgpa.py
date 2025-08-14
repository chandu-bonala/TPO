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

def test_multiple_students():
    """Test CGPA calculation for multiple students"""
    
    print(f"\n=== Testing CGPA for Multiple Students ===")
    
    # Query Firebase for students in range
    docs = db.collection('student_results').where('student_id', '>=', '23B81A1201').where('student_id', '<=', '23B81A1210').limit(5).stream()
    
    calculator = JNTUKCGPACalculator()
    
    for doc in docs:
        data = doc.to_dict()
        student_id = data.get('student_id', 'N/A')
        stored_sgpa = data.get('sgpa', 'N/A')
        
        print(f"\n--- Student: {student_id} ---")
        print(f"Stored SGPA: {stored_sgpa}")
        
        # Get subjects
        subjects = data.get('subjectGrades', [])
        print(f"Total subjects: {len(subjects)}")
        
        # Count credit-bearing subjects
        credit_subjects = [s for s in subjects if float(s.get('credits', 0)) > 0]
        print(f"Credit-bearing subjects: {len(credit_subjects)}")
        
        if credit_subjects:
            # Show sample credit subjects
            for i, subject in enumerate(credit_subjects[:3]):
                print(f"  Subject {i+1}: Grade {subject.get('grade', 'N/A')}, Credits {subject.get('credits', 0)}")
        
        # Test CGPA calculation
        try:
            regulation = 'R23'
            calculated_cgpa = calculator.calculate_sgpa(subjects, regulation)
            print(f"Calculated CGPA: {calculated_cgpa} (type: {type(calculated_cgpa)})")
            
            # Test the condition from process_student_data
            if isinstance(calculated_cgpa, (int, float)) and calculated_cgpa >= 0:
                final_cgpa = float(calculated_cgpa)
                print(f"✅ Final CGPA (would be used): {final_cgpa}")
            else:
                print(f"❌ CGPA validation failed, would use stored: {stored_sgpa}")
                
        except Exception as e:
            print(f"❌ CGPA calculation error: {e}")
            print(f"Would fallback to stored SGPA: {stored_sgpa}")

if __name__ == "__main__":
    test_multiple_students()
