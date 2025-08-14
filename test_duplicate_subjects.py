#!/usr/bin/env python3
"""
Test duplicate subject handling in CGPA calculation
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from cgpa_calculator import JNTUKCGPACalculator

def test_duplicate_subject_consolidation():
    """Test that duplicate subjects are properly consolidated"""
    calculator = JNTUKCGPACalculator()
    
    # Test data with duplicate subject codes and different grades
    test_subjects = [
        {'code': 'CS101', 'subject': 'Programming', 'grade': 'B', 'credits': 3},  # Regular exam
        {'code': 'CS101', 'subject': 'Programming', 'grade': 'A', 'credits': 3, 'examType': 'supply'},  # Supply exam - better grade
        {'code': 'CS102', 'subject': 'Mathematics', 'grade': 'A+', 'credits': 3},  # Only one attempt
        {'code': 'CS103', 'subject': 'Physics', 'grade': 'F', 'credits': 3},  # Regular exam
        {'code': 'CS103', 'subject': 'Physics', 'grade': 'C', 'credits': 3, 'examType': 'supply'},  # Supply exam - better grade
        {'code': 'CS104', 'subject': 'Chemistry', 'grade': 'A', 'credits': 3},  # Regular exam
        {'code': 'CS104', 'subject': 'Chemistry', 'grade': 'B+', 'credits': 3, 'examType': 'supply'},  # Supply exam - worse grade (should not be used)
    ]
    
    print("=== Testing Duplicate Subject Consolidation ===")
    print(f"Original subjects count: {len(test_subjects)}")
    
    # Show original subjects
    print("\nOriginal subjects:")
    for i, subject in enumerate(test_subjects, 1):
        print(f"  {i}. {subject['code']} - {subject['subject']} - Grade: {subject['grade']} ({subject.get('examType', 'regular')})")
    
    # Test R20 regulation
    regulation = "R20"
    consolidated = calculator.consolidate_duplicate_subjects(test_subjects, regulation)
    
    print(f"\nConsolidated subjects count: {len(consolidated)}")
    print(f"Duplicates resolved: {len(test_subjects) - len(consolidated)}")
    
    print(f"\nConsolidated subjects (R20):")
    for i, subject in enumerate(consolidated, 1):
        updated_from = subject.get('updated_from', 'original')
        print(f"  {i}. {subject['code']} - {subject['subject']} - Grade: {subject['grade']} (from: {updated_from})")
    
    # Calculate SGPA with and without consolidation
    print(f"\n=== SGPA Calculation Comparison ===")
    
    # Without consolidation (old way)
    total_points = 0
    total_credits = 0
    grade_points_r20 = {'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C': 5, 'D': 4, 'F': 0, 'MP': 0, 'ABSENT': 0, 'W': 0}
    
    for subject in test_subjects:
        grade = subject['grade']
        credits = subject['credits']
        points = grade_points_r20.get(grade, 0)
        total_points += points * credits
        total_credits += credits
    
    sgpa_without_consolidation = total_points / total_credits if total_credits > 0 else 0
    
    # With consolidation (new way)
    sgpa_with_consolidation = calculator.calculate_sgpa(test_subjects, regulation)
    
    print(f"SGPA without consolidation (counting all attempts): {sgpa_without_consolidation:.2f}")
    print(f"SGPA with consolidation (best grades only): {sgpa_with_consolidation:.2f}")
    
    # Expected behavior verification
    print(f"\n=== Expected Behavior Verification ===")
    
    expected_subjects = {
        'CS101': 'A',  # Should take better grade from supply
        'CS102': 'A+', # Only one attempt
        'CS103': 'C',  # Should take better grade from supply  
        'CS104': 'A'   # Should keep regular grade (better than supply)
    }
    
    consolidated_dict = {s['code']: s['grade'] for s in consolidated}
    
    all_correct = True
    for code, expected_grade in expected_subjects.items():
        actual_grade = consolidated_dict.get(code)
        if actual_grade == expected_grade:
            print(f"✅ {code}: Expected {expected_grade}, Got {actual_grade}")
        else:
            print(f"❌ {code}: Expected {expected_grade}, Got {actual_grade}")
            all_correct = False
    
    if all_correct:
        print("\n🎉 All consolidation tests passed!")
    else:
        print("\n⚠️ Some consolidation tests failed!")
    
    return sgpa_with_consolidation

if __name__ == "__main__":
    test_duplicate_subject_consolidation()
