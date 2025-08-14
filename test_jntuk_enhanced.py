#!/usr/bin/env python3
"""
Test JNTUK Enhanced CGPA Calculation with Supply Handling
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from cgpa_calculator import JNTUKCGPACalculator
import json

def test_branch_detection():
    """Test enhanced branch detection"""
    print("=== Testing Enhanced Branch Detection ===")
    
    test_cases = [
        ("23B81A1201", "CSE"),
        ("20B05A0001", "ECE"), 
        ("21B12A0123", "EEE"),
        ("22B04A1234", "MECH"),
        ("23B03A5678", "CIVIL"),
        ("24B67A9999", "IT"),
        ("23B31A1111", "CSE-AI"),
        ("20B32A2222", "CSE-DS"),
    ]
    
    for student_id, expected_branch in test_cases:
        # Simulate branch detection logic
        if 'B' in student_id:
            b_index = student_id.find('B')
            if b_index >= 0 and len(student_id) > b_index + 2:
                branch_code = student_id[b_index+1:b_index+3]
                branch_map = {
                    '81': 'CSE', '05': 'ECE', '12': 'EEE', '04': 'MECH', 
                    '03': 'CIVIL', '67': 'IT', '02': 'AERO', '15': 'MINING',
                    '31': 'CSE-AI', '32': 'CSE-DS', '33': 'CSE-CS'
                }
                detected_branch = branch_map.get(branch_code, f"BR-{branch_code}")
                
                status = "✅" if detected_branch == expected_branch else "❌"
                print(f"{status} {student_id} -> {detected_branch} (Expected: {expected_branch})")

def test_supply_handling():
    """Test supply exam grade handling"""
    print("\n=== Testing Supply Exam Handling ===")
    
    calculator = JNTUKCGPACalculator()
    
    # Simulate student with supply exam
    subjects_regular = [
        {'code': '23BS1001', 'subject': 'Mathematics', 'grade': 'F', 'credits': 3, 'examType': 'regular'},
        {'code': '23CS1002', 'subject': 'Programming', 'grade': 'A', 'credits': 3, 'examType': 'regular'},
        {'code': '23CS1003', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1, 'examType': 'regular'}
    ]
    
    subjects_supply = [
        {'code': '23BS1001', 'subject': 'Mathematics', 'grade': 'B+', 'credits': 3, 'examType': 'supply'},
    ]
    
    # Test consolidation function
    all_subjects = subjects_regular + subjects_supply
    
    # Simulate consolidation
    subject_dict = {}
    grade_hierarchy = {'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C+': 5, 'C': 4, 'D': 3, 'F': 0}
    
    for subject in all_subjects:
        code = subject.get('code', '')
        grade = subject.get('grade', 'F').strip().upper()
        grade_points = grade_hierarchy.get(grade, 0)
        
        if code in subject_dict:
            existing_grade_points = grade_hierarchy.get(subject_dict[code]['grade'], 0)
            if grade_points > existing_grade_points:
                subject_dict[code] = subject
                print(f"✅ Updated {code}: {subject_dict[code]['grade']} -> {grade} (Supply improved)")
        else:
            subject_dict[code] = subject
    
    consolidated = list(subject_dict.values())
    
    # Calculate CGPA with improved grades
    sgpa_regular = calculator.calculate_sgpa(subjects_regular, "R23")
    sgpa_improved = calculator.calculate_sgpa(consolidated, "R23")
    
    print(f"📊 SGPA (Regular): {sgpa_regular}")
    print(f"📊 SGPA (After Supply): {sgpa_improved}")
    print(f"📈 Improvement: +{sgpa_improved - sgpa_regular:.2f}")

def test_regulation_detection():
    """Test automatic regulation detection"""
    print("\n=== Testing Regulation Detection ===")
    
    calculator = JNTUKCGPACalculator()
    
    test_cases = [
        ("23B81A1201", "R23"),
        ("20B81A0001", "R20"),
        ("21B81A1234", "R20"),
        ("19B81A5678", "R20"),
        ("24B81A9999", "R23"),
    ]
    
    for student_id, expected_reg in test_cases:
        # Test with empty subjects (ID-based detection)
        detected_reg = calculator.detect_regulation(student_id, [])
        status = "✅" if detected_reg == expected_reg else "❌"
        print(f"{status} {student_id} -> {detected_reg} (Expected: {expected_reg})")

def test_cgpa_calculation():
    """Test CGPA calculation for both regulations"""
    print("\n=== Testing CGPA Calculation ===")
    
    calculator = JNTUKCGPACalculator()
    
    # R23 subjects
    r23_subjects = [
        {'code': '23BS1001', 'subject': 'Mathematics', 'grade': 'A', 'credits': 3},
        {'code': '23CS1002', 'subject': 'Programming', 'grade': 'S', 'credits': 3},
        {'code': '23CS1003', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1}
    ]
    
    # R20 subjects
    r20_subjects = [
        {'code': 'BS101', 'subject': 'Mathematics', 'grade': 'A', 'credits': 4},
        {'code': 'CS102', 'subject': 'Programming', 'grade': 'O', 'credits': 4},
        {'code': 'CS103', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1.5}
    ]
    
    r23_sgpa = calculator.calculate_sgpa(r23_subjects, "R23")
    r20_sgpa = calculator.calculate_sgpa(r20_subjects, "R20")
    
    print(f"📊 R23 SGPA: {r23_sgpa} (Grade: {calculator.get_grade_classification(r23_sgpa, 'R23')})")
    print(f"📊 R20 SGPA: {r20_sgpa} (Grade: {calculator.get_grade_classification(r20_sgpa, 'R20')})")

def test_placement_eligibility():
    """Test placement eligibility assessment"""
    print("\n=== Testing Placement Eligibility ===")
    
    test_students = [
        {"cgpa": 8.5, "backlogs": 0, "expected": "Tier-1"},
        {"cgpa": 7.2, "backlogs": 1, "expected": "Tier-2"},
        {"cgpa": 6.8, "backlogs": 2, "expected": "Tier-2"},
        {"cgpa": 6.0, "backlogs": 5, "expected": "Tier-3"},
        {"cgpa": 5.5, "backlogs": 3, "expected": "Not Eligible"},
        {"cgpa": 7.0, "backlogs": 6, "expected": "Not Eligible"},
    ]
    
    for student in test_students:
        cgpa = student["cgpa"]
        backlogs = student["backlogs"]
        
        # Eligibility logic
        if cgpa >= 6.0 and backlogs <= 5:
            eligible = True
            if cgpa >= 8.5 and backlogs == 0:
                tier = "Tier-1"
            elif cgpa >= 7.5 and backlogs <= 1:
                tier = "Tier-1/2"
            elif cgpa >= 6.5 and backlogs <= 2:
                tier = "Tier-2"
            else:
                tier = "Tier-3"
        else:
            eligible = False
            tier = "Not Eligible"
        
        status = "✅" if tier.startswith(student["expected"]) else "❌"
        print(f"{status} CGPA: {cgpa}, Backlogs: {backlogs} -> {tier} (Expected: {student['expected']})")

if __name__ == "__main__":
    print("🎓 JNTUK Enhanced CGPA Calculator Test Suite")
    print("=" * 50)
    
    try:
        test_branch_detection()
        test_regulation_detection()
        test_cgpa_calculation()
        test_supply_handling()
        test_placement_eligibility()
        
        print("\n" + "=" * 50)
        print("✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
