#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from firebase_config import get_firestore_client
from cgpa_calculator import JNTUKCGPACalculator
import json

def test_backlog_calculation_with_f_grades():
    """
    Test case to fetch student results and identify backlogs correctly
    Any subject with 'F' grade should be counted as a backlog
    """
    
    print("=" * 60)
    print("BACKLOG CALCULATION TEST - F GRADES AS BACKLOGS")
    print("=" * 60)
    
    try:
        db = get_firestore_client()
        calculator = JNTUKCGPACalculator()
        
        # Test with a range of students
        test_students = ["23B81A1201", "23B81A1202", "23B81A1203", "23B81A1204", "23B81A1205"]
        
        for student_id in test_students:
            print(f"\n🔍 Testing Student: {student_id}")
            print("-" * 40)
            
            # Fetch from Firebase
            doc = db.collection('students').document(student_id).get()
            
            if not doc.exists:
                print(f"❌ Student {student_id} not found in database")
                continue
                
            data = doc.to_dict()
            
            # Get subject grades
            subject_grades = (data.get('subjectGrades', []) or 
                            data.get('subjects', []) or 
                            data.get('subject_grades', []) or 
                            data.get('grades', []))
            
            if not subject_grades:
                print(f"❌ No subject grades found for {student_id}")
                continue
            
            print(f"📚 Total subjects found: {len(subject_grades)}")
            
            # Method 1: Current logic (only credit-bearing F grades)
            current_backlogs = 0
            current_backlog_subjects = []
            
            # Method 2: All F grades regardless of credits
            all_f_backlogs = 0
            all_f_backlog_subjects = []
            
            # Method 3: Consolidated subjects with F grades
            consolidated_f_backlogs = 0
            consolidated_backlog_subjects = []
            
            print("\n📋 Subject Analysis:")
            
            # Consolidate subjects first (remove duplicates, keep best grade)
            subject_dict = {}
            
            for subject in subject_grades:
                if not isinstance(subject, dict):
                    continue
                    
                code = subject.get('code', subject.get('subject_code', '')).strip()
                name = subject.get('subject', subject.get('subject_name', '')).strip()
                grade = subject.get('grade', '').strip().upper()
                credits = float(subject.get('credits', 0))
                
                # Create unique key
                key = code if code else name
                if not key:
                    continue
                
                # Grade hierarchy for comparison (higher is better)
                grade_hierarchy = {'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C+': 5, 'C': 4, 'D': 3, 'F': 0, 'AB': 0, 'MP': 0}
                grade_points = grade_hierarchy.get(grade, 0)
                
                # If subject already exists, keep the better grade
                if key in subject_dict:
                    existing_grade_points = grade_hierarchy.get(subject_dict[key]['grade'], 0)
                    if grade_points > existing_grade_points:
                        subject_dict[key] = {
                            'code': code,
                            'subject': name,
                            'grade': grade,
                            'credits': credits,
                            'is_duplicate': True
                        }
                else:
                    subject_dict[key] = {
                        'code': code,
                        'subject': name,
                        'grade': grade,
                        'credits': credits,
                        'is_duplicate': False
                    }
                
                # Method 1: Current logic - only credit-bearing F grades
                if credits > 0 and grade == 'F':
                    current_backlogs += 1
                    current_backlog_subjects.append(f"{code} ({credits} credits)")
                
                # Method 2: All F grades regardless of credits
                if grade == 'F':
                    all_f_backlogs += 1
                    all_f_backlog_subjects.append(f"{code} ({credits} credits)")
            
            # Method 3: Check consolidated subjects for F grades
            consolidated_subjects = list(subject_dict.values())
            for subject in consolidated_subjects:
                if subject['grade'] == 'F':
                    consolidated_f_backlogs += 1
                    consolidated_backlog_subjects.append(f"{subject['code']} ({subject['credits']} credits)")
            
            # Show sample subjects
            print("   Sample subjects (first 10):")
            for i, subject in enumerate(subject_grades[:10]):
                if isinstance(subject, dict):
                    code = subject.get('code', subject.get('subject_code', 'Unknown'))
                    grade = subject.get('grade', 'N/A')
                    credits = subject.get('credits', 0)
                    status = "🔴 BACKLOG" if grade.upper() == 'F' else "✅ PASS"
                    print(f"     {code}: {grade} ({credits} credits) - {status}")
            
            if len(subject_grades) > 10:
                print(f"     ... and {len(subject_grades) - 10} more subjects")
            
            # Display results
            print("\n📊 BACKLOG CALCULATION RESULTS:")
            print(f"   Method 1 - Current Logic (Credit-bearing F only): {current_backlogs}")
            if current_backlog_subjects:
                print(f"     Subjects: {', '.join(current_backlog_subjects[:5])}")
                if len(current_backlog_subjects) > 5:
                    print(f"     ... and {len(current_backlog_subjects) - 5} more")
            
            print(f"   Method 2 - All F grades (including 0-credit): {all_f_backlogs}")
            if all_f_backlog_subjects:
                print(f"     Subjects: {', '.join(all_f_backlog_subjects[:5])}")
                if len(all_f_backlog_subjects) > 5:
                    print(f"     ... and {len(all_f_backlog_subjects) - 5} more")
            
            print(f"   Method 3 - Consolidated F grades (no duplicates): {consolidated_f_backlogs}")
            if consolidated_backlog_subjects:
                print(f"     Subjects: {', '.join(consolidated_backlog_subjects[:5])}")
                if len(consolidated_backlog_subjects) > 5:
                    print(f"     ... and {len(consolidated_backlog_subjects) - 5} more")
            
            print(f"\n📈 Duplicates removed: {len(subject_grades) - len(consolidated_subjects)}")
            
            # Recommendation
            if all_f_backlogs == 0:
                print("✅ No F grades found - student has no backlogs")
            else:
                print(f"⚠️  Student has {all_f_backlogs} F grades total")
                if consolidated_f_backlogs < all_f_backlogs:
                    print(f"📝 After removing duplicates: {consolidated_f_backlogs} unique F grades")
        
        print("\n" + "=" * 60)
        print("RECOMMENDATION:")
        print("For accurate backlog calculation, use Method 3:")
        print("- Count all F grades (regardless of credits)")
        print("- Remove duplicates (keep best grade per subject)")
        print("- This gives the most accurate placement-ready backlog count")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

def test_api_backlog_calculation():
    """Test the current API to see what it returns vs what we calculate"""
    
    print("\n" + "=" * 60)
    print("API vs MANUAL CALCULATION COMPARISON")
    print("=" * 60)
    
    try:
        import requests
        
        url = "http://127.0.0.1:5001/tnp/register-range"
        data = {
            "start_register": "23B81A1201",
            "end_register": "23B81A1205"
        }
        
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            students = response.json()
            
            print(f"🌐 API returned {len(students)} students")
            
            for student in students:
                student_id = student.get('student_id', 'Unknown')
                api_backlogs = student.get('backlogs', 0)
                api_cgpa = student.get('cgpa', 0)
                
                print(f"\n👤 {student_id}:")
                print(f"   API Backlogs: {api_backlogs}")
                print(f"   API CGPA: {api_cgpa}")
                
                # Check if student has any F grades in raw data
                if 'semesters' in student:
                    f_count = 0
                    for sem_name, subjects in student['semesters'].items():
                        for subject in subjects:
                            if subject.get('grade', '').upper() == 'F':
                                f_count += 1
                    print(f"   Raw F grades found: {f_count}")
                
        else:
            print(f"❌ API Error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API - make sure server is running on port 5001")
    except Exception as e:
        print(f"❌ API Test Error: {e}")

if __name__ == "__main__":
    # Run both tests
    test_backlog_calculation_with_f_grades()
    test_api_backlog_calculation()
