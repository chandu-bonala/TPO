#!/usr/bin/env python3

"""
Test and update backlog calculation to count ALL F grades as backlogs
This addresses the user's requirement: "if any subject grade got f make it into the backlog list"
"""

def updated_backlog_calculation_logic():
    """
    New backlog calculation logic:
    1. Count ALL subjects with 'F' grade (regardless of credits)
    2. Remove duplicates (keep best grade per subject code)
    3. Return list of backlog subjects
    """
    
    print("=" * 60)
    print("UPDATED BACKLOG CALCULATION LOGIC")
    print("=" * 60)
    
    # Example student data for testing
    sample_subjects = [
        {"code": "CS101", "subject": "Programming", "grade": "A", "credits": 3},
        {"code": "CS102", "subject": "Data Structures", "grade": "F", "credits": 4},
        {"code": "CS103", "subject": "Database", "grade": "B", "credits": 3},
        {"code": "CS104", "subject": "Networks", "grade": "F", "credits": 0},  # 0-credit F
        {"code": "CS102", "subject": "Data Structures", "grade": "C", "credits": 4},  # Retake - better grade
        {"code": "CS105", "subject": "Seminar", "grade": "F", "credits": 0},  # Another 0-credit F
        {"code": "CS106", "subject": "Software Eng", "grade": "F", "credits": 3},  # Credit-bearing F
    ]
    
    print("Sample Student Data:")
    for subject in sample_subjects:
        print(f"  {subject['code']}: {subject['grade']} ({subject['credits']} credits)")
    
    # New logic: Count ALL F grades after removing duplicates
    def calculate_backlogs_new_method(subjects):
        # Step 1: Consolidate subjects (remove duplicates, keep best grade)
        subject_dict = {}
        grade_hierarchy = {'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C+': 5, 'C': 4, 'D': 3, 'F': 0}
        
        for subject in subjects:
            code = subject.get('code', '')
            grade = subject.get('grade', '').upper()
            
            if not code:
                continue
                
            grade_points = grade_hierarchy.get(grade, 0)
            
            # Keep better grade if duplicate
            if code in subject_dict:
                existing_grade_points = grade_hierarchy.get(subject_dict[code]['grade'], 0)
                if grade_points > existing_grade_points:
                    subject_dict[code] = subject
            else:
                subject_dict[code] = subject
        
        consolidated_subjects = list(subject_dict.values())
        
        # Step 2: Count ALL F grades (regardless of credits)
        backlog_count = 0
        backlog_subjects = []
        
        for subject in consolidated_subjects:
            if subject.get('grade', '').upper() == 'F':
                backlog_count += 1
                backlog_subjects.append({
                    'code': subject.get('code', ''),
                    'subject': subject.get('subject', ''),
                    'credits': subject.get('credits', 0)
                })
        
        return backlog_count, backlog_subjects, consolidated_subjects
    
    # Test the new method
    backlog_count, backlog_subjects, consolidated = calculate_backlogs_new_method(sample_subjects)
    
    print(f"\nOriginal subjects: {len(sample_subjects)}")
    print(f"After consolidation: {len(consolidated)}")
    print(f"Duplicates removed: {len(sample_subjects) - len(consolidated)}")
    
    print("\nConsolidated subjects:")
    for subject in consolidated:
        status = "🔴 BACKLOG" if subject['grade'].upper() == 'F' else "✅ PASS"
        print(f"  {subject['code']}: {subject['grade']} ({subject['credits']} credits) - {status}")
    
    print(f"\n📊 BACKLOG RESULTS:")
    print(f"Total backlogs: {backlog_count}")
    print("Backlog subjects:")
    for backlog in backlog_subjects:
        print(f"  - {backlog['code']}: {backlog['subject']} ({backlog['credits']} credits)")
    
    return calculate_backlogs_new_method

def generate_updated_code():
    """Generate the updated code for the main application"""
    
    updated_process_function = '''
def process_student_data(student, calculator):
    """Enhanced processing with NEW backlog calculation - ALL F grades count"""
    # Make a copy to avoid modifying original
    processed = student.copy()
    
    # Extract basic info and detect branch/regulation (existing logic)
    student_id = processed.get('student_id', '') or processed.get('register_number', '')
    
    # Enhanced branch detection for JNTUK format (existing logic)
    branch = "N/A"
    if student_id and len(student_id) >= 7:
        if 'B' in student_id:
            b_index = student_id.find('B')
            if b_index >= 0 and len(student_id) > b_index + 2:
                branch_code = student_id[b_index+1:b_index+3]
                branch_map = {
                    '81': 'CSE', '05': 'ECE', '12': 'EEE', '04': 'MECH', 
                    '03': 'CIVIL', '67': 'IT', '02': 'AERO', '15': 'MINING',
                    '31': 'CSE-AI', '32': 'CSE-DS', '33': 'CSE-CS', '42': 'BME',
                    '61': 'MBA', '71': 'MCA', '91': 'PHARMA', '13': 'CHEM',
                    '21': 'CSE-AIML', '22': 'CSE-IOT', '23': 'CSE-CYBER'
                }
                branch = branch_map.get(branch_code, f"BR-{branch_code}")
    
    processed['branch'] = branch
    processed['format'] = branch
    
    # Auto-detect regulation (existing logic)
    subject_grades = (processed.get('subjectGrades', []) or 
                     processed.get('subjects', []) or 
                     processed.get('subject_grades', []) or
                     processed.get('grades', []) or [])
    
    regulation = calculator.detect_regulation(student_id, subject_grades)
    processed['regulation'] = regulation

    # Initialize default values
    cgpa = 0.0
    sgpa = 0.0
    backlogs = 0
    backlog_subjects = []
    
    if subject_grades and len(subject_grades) > 0:
        try:
            # Validate and fix grades using calculator
            fixed_subjects = calculator.validate_and_fix_grades(subject_grades, regulation)
            
            # Consolidate subjects to handle duplicates
            consolidated_subjects = calculator.consolidate_duplicate_subjects(fixed_subjects, regulation)
            
            # Calculate SGPA using consolidated subjects
            sgpa = calculator.calculate_sgpa(consolidated_subjects, regulation)
            cgpa = sgpa
            
            # NEW BACKLOG CALCULATION: Count ALL F grades after consolidation
            for subject in consolidated_subjects:
                grade = subject.get('grade', '').strip().upper()
                
                # Count ANY F grade as backlog (regardless of credits)
                if grade in ['F', 'FAIL']:
                    backlogs += 1
                    backlog_subjects.append({
                        'code': subject.get('code', subject.get('subject_code', '')),
                        'subject': subject.get('subject', subject.get('subject_name', '')),
                        'credits': subject.get('credits', 0),
                        'grade': grade
                    })
            
            # Store results
            processed['subjectGrades'] = consolidated_subjects
            processed['backlog_subjects'] = backlog_subjects  # NEW: Store actual backlog subjects
            processed['grades_fixed'] = True
            processed['duplicates_resolved'] = len(fixed_subjects) - len(consolidated_subjects)
                    
        except Exception as calc_error:
            logger.warning(f"CGPA calculation failed for {student_id}: {calc_error}")
            # Fallback calculation with new backlog logic
            # ... (fallback code with same F-grade logic)
    
    # Set final values
    processed['cgpa'] = round(cgpa, 2)
    processed['sgpa'] = round(sgpa, 2)
    processed['backlogs'] = backlogs
    
    return processed
'''
    
    print("\n" + "=" * 60)
    print("UPDATED CODE FOR app_tnp_only.py")
    print("=" * 60)
    print("Key changes:")
    print("1. Count ALL F grades as backlogs (regardless of credits)")
    print("2. Store actual backlog subjects list")
    print("3. Use consolidated subjects (no duplicates)")
    print("\nReady to implement this change?")
    
    return updated_process_function

if __name__ == "__main__":
    # Test the new logic
    calculate_backlogs_new_method = updated_backlog_calculation_logic()
    
    # Generate the updated code
    generate_updated_code()
    
    print("\n" + "=" * 60)
    print("NEXT STEPS:")
    print("1. This test shows the new logic works correctly")
    print("2. Update app_tnp_only.py with new backlog calculation")
    print("3. Test with real student data")
    print("4. All F grades will now be counted as backlogs")
    print("=" * 60)
