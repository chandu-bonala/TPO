#!/usr/bin/env python3
"""
Test script for multi-semester CGPA calculation with R23/R20 support
"""

import json
import sys
import os
from cgpa_calculator import JNTUKCGPACalculator

def test_multi_semester_cgpa():
    """Test multi-semester CGPA calculation"""
    
    print("=== Multi-Semester CGPA Calculation Test ===")
    
    # Initialize calculator
    calculator = JNTUKCGPACalculator()
    
    # Test data for R23 student across multiple semesters
    print("\n1. Testing R23 Student (23B81A1201) - Multi-Semester")
    
    semester_1_data = {
        'student_id': '23B81A1201',
        'semester': '1',
        'subjectGrades': [
            {'code': '23BS1001', 'subject': 'Mathematics-I', 'grade': 'A', 'credits': 3.0},
            {'code': '23CS1002', 'subject': 'Programming for Problem Solving', 'grade': 'S', 'credits': 3.0},
            {'code': '23CS1003', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1.0},
            {'code': '23EE1001', 'subject': 'Basic Electrical Engineering', 'grade': 'A', 'credits': 3.0},
            {'code': '23ME1001', 'subject': 'Engineering Mechanics', 'grade': 'B+', 'credits': 3.0}
        ]
    }
    
    semester_2_data = {
        'student_id': '23B81A1201',
        'semester': '2',
        'subjectGrades': [
            {'code': '23BS1002', 'subject': 'Mathematics-II', 'grade': 'A+', 'credits': 3.0},
            {'code': '23CS1004', 'subject': 'Data Structures', 'grade': 'S', 'credits': 3.0},
            {'code': '23CS1005', 'subject': 'Data Structures Lab', 'grade': 'A+', 'credits': 1.0},
            {'code': '23EC1001', 'subject': 'Electronics Engineering', 'grade': 'A', 'credits': 3.0},
            {'code': '23BS1003', 'subject': 'Physics', 'grade': 'A', 'credits': 3.0}
        ]
    }
    
    # Test single semester SGPA calculation
    regulation = calculator.detect_regulation('23B81A1201', semester_1_data['subjectGrades'])
    print(f"Detected Regulation: {regulation}")
    
    sem1_sgpa = calculator.calculate_sgpa(semester_1_data['subjectGrades'], regulation)
    sem2_sgpa = calculator.calculate_sgpa(semester_2_data['subjectGrades'], regulation)
    
    print(f"Semester 1 SGPA: {sem1_sgpa}")
    print(f"Semester 2 SGPA: {sem2_sgpa}")
    
    # Test multi-semester CGPA calculation
    multi_semester_data = [semester_1_data, semester_2_data]
    cgpa_result, detailed_info = calculator.calculate_cgpa(multi_semester_data)
    
    print(f"Overall CGPA: {cgpa_result}")
    print(f"Detailed Info: {json.dumps(detailed_info, indent=2)}")
    
    # Manual calculation for verification
    print("\n=== Manual Verification ===")
    total_credits = 0
    total_grade_points = 0
    
    grade_points_map = calculator.grade_points_r23
    
    for semester in multi_semester_data:
        print(f"\nSemester {semester['semester']}:")
        semester_credits = 0
        semester_points = 0
        
        for subject in semester['subjectGrades']:
            grade = subject['grade']
            credits = subject['credits']
            points = grade_points_map.get(grade, 0)
            
            semester_credits += credits
            semester_points += (points * credits)
            total_credits += credits
            total_grade_points += (points * credits)
            
            print(f"  {subject['subject']}: Grade {grade} × {credits} credits = {points * credits} points")
        
        sem_sgpa = semester_points / semester_credits if semester_credits > 0 else 0
        print(f"  Semester SGPA: {sem_sgpa:.2f}")
    
    manual_cgpa = total_grade_points / total_credits if total_credits > 0 else 0
    print(f"\nManual Overall CGPA: {manual_cgpa:.2f}")
    
    # Test R20 student
    print("\n\n2. Testing R20 Student (20B81A1201) - Multi-Semester")
    
    r20_sem1_data = {
        'student_id': '20B81A1201',
        'semester': '1',
        'subjectGrades': [
            {'code': 'BS101', 'subject': 'Mathematics-I', 'grade': 'A', 'credits': 4.0},
            {'code': 'CS101', 'subject': 'Programming', 'grade': 'O', 'credits': 4.0},
            {'code': 'CS102', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1.5},
            {'code': 'EE101', 'subject': 'Electrical Engineering', 'grade': 'A', 'credits': 4.0}
        ]
    }
    
    r20_regulation = calculator.detect_regulation('20B81A1201', r20_sem1_data['subjectGrades'])
    print(f"Detected Regulation: {r20_regulation}")
    
    r20_sgpa = calculator.calculate_sgpa(r20_sem1_data['subjectGrades'], r20_regulation)
    print(f"R20 Semester 1 SGPA: {r20_sgpa}")
    
    # Test grade classification
    print(f"\nR23 Grade Classification for CGPA {cgpa_result}: {calculator.get_grade_classification(cgpa_result, 'R23')}")
    print(f"R20 Grade Classification for CGPA {r20_sgpa}: {calculator.get_grade_classification(r20_sgpa, 'R20')}")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_multi_semester_cgpa()
