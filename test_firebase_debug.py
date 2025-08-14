#!/usr/bin/env python3
"""
Test Firebase data structure and processing
"""

import json
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import firebase_admin
from firebase_admin import credentials, firestore
from cgpa_calculator import JNTUKCGPACalculator

def test_firebase_data():
    """Test actual Firebase data processing"""
    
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
    
    # Get one student document to analyze structure
    docs = db.collection('student_results').limit(3).stream()
    
    for i, doc in enumerate(docs):
        print(f"\n=== Document {i+1}: {doc.id} ===")
        student_data = doc.to_dict()
        
        # Print the raw structure
        print("Raw data keys:", list(student_data.keys()))
        
        student_id = student_data.get('student_id', '') or student_data.get('register_number', '')
        print(f"Student ID: {student_id}")
        
        # Check subject grades structure
        subject_grades = (student_data.get('subjectGrades', []) or 
                         student_data.get('subjects', []) or 
                         student_data.get('subject_grades', []) or [])
        
        print(f"Subject grades found: {len(subject_grades)}")
        if subject_grades:
            print("First subject structure:", subject_grades[0])
        
        # Test the processing function
        try:
            # Extract branch from student ID
            branch = "N/A"
            if student_id and len(student_id) >= 7:
                branch_code = student_id[5:7]
                branch_map = {
                    '81': 'CSE', '05': 'ECE', '12': 'EEE', '04': 'MECH', 
                    '03': 'CIVIL', '67': 'IT', '02': 'AERO', '15': 'MINING',
                    '31': 'CSE-AI', '32': 'CSE-DS', '33': 'CSE-CS'
                }
                branch = branch_map.get(branch_code, f"BR-{branch_code}")
            
            print(f"Detected Branch: {branch}")
            
            # Detect regulation
            regulation = "N/A"
            if student_id and len(student_id) >= 2:
                year_prefix = student_id[:2]
                if year_prefix in ['23', '24']:
                    regulation = 'R23'
                elif year_prefix in ['20', '21', '22']:
                    regulation = 'R20'
                elif year_prefix in ['19']:
                    regulation = 'R19'
            
            print(f"Detected Regulation: {regulation}")
            
            # Calculate CGPA/SGPA
            cgpa = 0.0
            if subject_grades and len(subject_grades) > 0:
                sgpa_result = calculator.calculate_sgpa(subject_grades, regulation)
                print(f"SGPA Result: {sgpa_result} (type: {type(sgpa_result)})")
                
                if isinstance(sgpa_result, (int, float)) and sgpa_result > 0:
                    cgpa = float(sgpa_result)
                else:
                    print("SGPA calculation failed, trying fallback...")
                    # Fallback calculation
                    total_credits = 0
                    total_grade_points = 0
                    
                    grade_points_map = calculator.grade_points_r23 if regulation == 'R23' else calculator.grade_points_r20
                    
                    for subject in subject_grades:
                        if not isinstance(subject, dict):
                            continue
                        
                        grade = subject.get('grade', '').strip().upper()
                        credits = float(subject.get('credits', 3.0))
                        grade_points = grade_points_map.get(grade, 0.0)
                        
                        total_credits += credits
                        total_grade_points += (grade_points * credits)
                        print(f"  {subject.get('code', 'N/A')}: {grade} = {grade_points} × {credits}")
                    
                    if total_credits > 0:
                        cgpa = total_grade_points / total_credits
                        print(f"Fallback CGPA: {cgpa}")
            
            print(f"Final CGPA: {cgpa} (type: {type(cgpa)})")
            
            # Test what gets returned
            processed_result = {
                'student_id': student_id,
                'cgpa': round(cgpa, 2) if cgpa > 0 else 0.0,
                'branch': branch,
                'regulation': regulation
            }
            
            print("Processed result:")
            print(json.dumps(processed_result, indent=2))
            
        except Exception as e:
            print(f"Error processing: {e}")
            import traceback
            traceback.print_exc()
        
        print("-" * 50)

if __name__ == "__main__":
    test_firebase_data()
