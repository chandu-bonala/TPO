#!/usr/bin/env python3
"""
Debug CGPA calculation to see what's being returned
"""

import json
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from cgpa_calculator import JNTUKCGPACalculator, update_student_with_correct_cgpa

def test_cgpa_calculation():
    """Test CGPA calculation with sample data"""
    
    calculator = JNTUKCGPACalculator()
    
    # Sample student data (similar to what might be in Firebase)
    sample_student = {
        'student_id': '23B81A1201',
        'semester': '1',
        'year': '2023-24',
        'subjectGrades': [
            {'code': '23BS1001', 'subject': 'Mathematics', 'grade': 'A', 'credits': 3},
            {'code': '23CS1002', 'subject': 'Programming', 'grade': 'S', 'credits': 3},
            {'code': '23CS1003', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1},
            {'code': '23BS1004', 'subject': 'Physics', 'grade': 'B+', 'credits': 3},
            {'code': '23EE1005', 'subject': 'Basic Electrical', 'grade': 'A', 'credits': 3}
        ]
    }
    
    print("=== Original Student Data ===")
    print(f"Student ID: {sample_student['student_id']}")
    print(f"Subjects: {len(sample_student['subjectGrades'])}")
    for subject in sample_student['subjectGrades']:
        print(f"  {subject['code']}: {subject['grade']} ({subject['credits']} credits)")
    
    # Test detect regulation
    regulation = calculator.detect_regulation(sample_student['student_id'], sample_student['subjectGrades'])
    print(f"\nDetected Regulation: {regulation}")
    
    # Test SGPA calculation
    sgpa = calculator.calculate_sgpa(sample_student['subjectGrades'], regulation)
    print(f"Calculated SGPA: {sgpa} (type: {type(sgpa)})")
    
    # Test the update function
    updated_student = update_student_with_correct_cgpa(sample_student)
    print(f"\nUpdated Student SGPA: {updated_student.get('sgpa')} (type: {type(updated_student.get('sgpa'))})")
    
    # Test manual calculation
    grade_points_map = calculator.grade_points_r23 if regulation == 'R23' else calculator.grade_points_r20
    total_credits = 0
    total_grade_points = 0
    
    print(f"\n=== Manual Calculation (using {regulation} grade points) ===")
    for subject in sample_student['subjectGrades']:
        grade = subject.get('grade', '').strip().upper()
        credits = float(subject.get('credits', 3.0))
        grade_points = grade_points_map.get(grade, 0.0)
        
        print(f"{subject['code']}: Grade {grade} = {grade_points} points × {credits} credits = {grade_points * credits}")
        
        total_credits += credits
        total_grade_points += (grade_points * credits)
    
    manual_sgpa = total_grade_points / total_credits if total_credits > 0 else 0
    print(f"\nTotal Credits: {total_credits}")
    print(f"Total Grade Points: {total_grade_points}")
    print(f"Manual SGPA: {manual_sgpa:.2f}")
    
    # Test what would be sent to frontend
    processed_data = {
        'student_id': sample_student['student_id'],
        'cgpa': sgpa,
        'branch': 'CSE',  # Based on student ID
        'regulation': regulation,
        'backlogs': 0
    }
    
    print(f"\n=== Data sent to frontend ===")
    print(json.dumps(processed_data, indent=2))
    
    return processed_data

if __name__ == "__main__":
    test_cgpa_calculation()
