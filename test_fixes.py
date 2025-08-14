#!/usr/bin/env python3
"""
Test the fixed branch detection and data processing
"""

def test_branch_detection():
    """Test branch detection logic"""
    
    test_student_ids = [
        '23B81A1201',  # Should be CSE (81)
        '23B05A0101',  # Should be ECE (05)  
        '23B12A0101',  # Should be EEE (12)
        '23B04A0101',  # Should be MECH (04)
        '23B03A0101',  # Should be CIVIL (03)
        '23B67A0101',  # Should be IT (67)
    ]
    
    branch_map = {
        '81': 'CSE', '05': 'ECE', '12': 'EEE', '04': 'MECH', 
        '03': 'CIVIL', '67': 'IT', '02': 'AERO', '15': 'MINING',
        '31': 'CSE-AI', '32': 'CSE-DS', '33': 'CSE-CS'
    }
    
    print("=== Branch Detection Test ===")
    for student_id in test_student_ids:
        if len(student_id) >= 5:
            branch_code = student_id[3:5]  # Extract from position 3-4
            branch = branch_map.get(branch_code, f"BR-{branch_code}")
            print(f"{student_id} -> Branch Code: {branch_code} -> Branch: {branch}")
        else:
            print(f"{student_id} -> Invalid format")

def test_data_processing():
    """Test data processing to ensure simple types"""
    
    sample_data = {
        'student_id': '23B81A1201',
        'semester': '1',
        'year': '2023-24',
        'sgpa': 4.0,  # This should be preserved as-is
        'subjectGrades': [
            {'subject': 'Math', 'grade': 'A', 'credits': 3.0},
            {'subject': 'Physics', 'grade': 'F', 'credits': 3.0},  # Backlog
        ]
    }
    
    # Simulate processing logic
    student_id = sample_data.get('student_id', '')
    
    # Branch detection
    branch = "N/A"
    if student_id and len(student_id) >= 5:
        branch_code = student_id[3:5]
        branch_map = {
            '81': 'CSE', '05': 'ECE', '12': 'EEE', '04': 'MECH', 
            '03': 'CIVIL', '67': 'IT', '02': 'AERO', '15': 'MINING',
            '31': 'CSE-AI', '32': 'CSE-DS', '33': 'CSE-CS'
        }
        branch = branch_map.get(branch_code, f"BR-{branch_code}")
    
    # Regulation detection
    regulation = "N/A"
    if student_id and len(student_id) >= 2:
        year_prefix = student_id[:2]
        if year_prefix in ['23', '24']:
            regulation = 'R23'
        elif year_prefix in ['20', '21', '22']:
            regulation = 'R20'
    
    # CGPA processing
    cgpa = 0.0
    stored_sgpa = sample_data.get('sgpa')
    if isinstance(stored_sgpa, (int, float)) and stored_sgpa > 0:
        cgpa = float(stored_sgpa)
    
    # Backlogs
    backlogs = 0
    subjects = sample_data.get('subjectGrades', [])
    for subject in subjects:
        if isinstance(subject, dict):
            grade = subject.get('grade', '').strip().upper()
            if grade in ['F', 'AB', 'MP', 'W', 'ABSENT', 'FAIL']:
                backlogs += 1
    
    # Final result
    result = {
        'student_id': str(student_id),
        'year': str(sample_data.get('year', 'N/A')),
        'semester': str(sample_data.get('semester', 'N/A')),
        'sgpa': round(cgpa, 2),
        'cgpa': round(cgpa, 2),
        'branch': str(branch),
        'regulation': str(regulation),
        'backlogs': int(backlogs),
        'examType': str(sample_data.get('examType', 'regular')),
        'source': 'firebase'
    }
    
    print("\n=== Data Processing Test ===")
    print("Input data:", sample_data)
    print("\nProcessed result:")
    import json
    print(json.dumps(result, indent=2))
    
    print("\nData types check:")
    for key, value in result.items():
        print(f"  {key}: {value} (type: {type(value).__name__})")

if __name__ == "__main__":
    test_branch_detection()
    test_data_processing()
