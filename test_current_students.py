#!/usr/bin/env python3
"""
Test with current students (23B81A...)
"""

import json
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import firebase_admin
from firebase_admin import credentials, firestore
from cgpa_calculator import JNTUKCGPACalculator

def test_current_students():
    """Test current student data processing"""
    
    # Initialize Firebase if not already done
    if not firebase_admin._apps:
        if os.path.exists('serviceAccount.json'):
            cred = credentials.Certificate('serviceAccount.json')
            firebase_admin.initialize_app(cred)
            print("🔥 Firebase initialized")
        else:
            print("❌ serviceAccount.json not found")
            return
    
    db = firestore.client()
    calculator = JNTUKCGPACalculator()
    
    # Query for current students (23B81A...)
    docs = db.collection('student_results').where('student_id', '>=', '23B81A1200').where('student_id', '<=', '23B81A1299').limit(5).stream()
    
    found_docs = 0
    for doc in docs:
        found_docs += 1
        print(f"\n=== Document {found_docs}: {doc.id} ===")
        student_data = doc.to_dict()
        
        student_id = student_data.get('student_id', '')
        print(f"Student ID: {student_id}")
        
        # Check subject grades structure
        subject_grades = student_data.get('subjectGrades', [])
        print(f"Subject grades found: {len(subject_grades)}")
        
        if subject_grades:
            print("Subject structures:")
            for i, subject in enumerate(subject_grades[:3]):  # Show first 3
                print(f"  Subject {i+1}: {subject}")
        
        # Check existing stored values
        stored_sgpa = student_data.get('sgpa', 'Not found')
        stored_cgpa = student_data.get('cgpa', 'Not found')
        print(f"Stored SGPA: {stored_sgpa} (type: {type(stored_sgpa)})")
        print(f"Stored CGPA: {stored_cgpa} (type: {type(stored_cgpa)})")
        
        # Test processing
        try:
            branch = "N/A"
            if student_id and len(student_id) >= 7:
                branch_code = student_id[5:7]
                branch_map = {
                    '81': 'CSE', '05': 'ECE', '12': 'EEE', '04': 'MECH', 
                    '03': 'CIVIL', '67': 'IT', '02': 'AERO', '15': 'MINING',
                    '31': 'CSE-AI', '32': 'CSE-DS', '33': 'CSE-CS'
                }
                branch = branch_map.get(branch_code, f"BR-{branch_code}")
            
            regulation = "R23"  # For 23B81A students
            
            print(f"Detected Branch: {branch}")
            print(f"Regulation: {regulation}")
            
            # Try CGPA calculation
            if subject_grades:
                sgpa_result = calculator.calculate_sgpa(subject_grades, regulation)
                print(f"Calculated SGPA: {sgpa_result} (type: {type(sgpa_result)})")
                
                # Check if we have valid credits
                valid_subjects = [s for s in subject_grades if isinstance(s, dict) and s.get('credits', 0) > 0]
                print(f"Valid subjects with credits > 0: {len(valid_subjects)}")
                
                if valid_subjects:
                    print("Sample valid subject:", valid_subjects[0])
            
            # What would be the final result?
            final_cgpa = 0.0
            if isinstance(stored_sgpa, (int, float)) and stored_sgpa > 0:
                final_cgpa = float(stored_sgpa)
            elif sgpa_result and sgpa_result > 0:
                final_cgpa = float(sgpa_result)
            
            result = {
                'student_id': student_id,
                'cgpa': round(final_cgpa, 2),
                'branch': branch,
                'regulation': regulation,
                'source': 'stored' if stored_sgpa else 'calculated'
            }
            
            print("Final result:")
            print(json.dumps(result, indent=2))
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
        
        print("-" * 50)
    
    if found_docs == 0:
        print("❌ No current students (23B81A...) found in Firebase")
        
        # Try broader search
        print("Searching for any 23B81A students...")
        docs = db.collection('student_results').where('student_id', '>=', '23B81A').where('student_id', '<', '23B81B').limit(3).stream()
        
        for doc in docs:
            print(f"Found: {doc.id}")
            data = doc.to_dict()
            print(f"  Student ID: {data.get('student_id')}")
            print(f"  SGPA: {data.get('sgpa')}")

if __name__ == "__main__":
    test_current_students()
