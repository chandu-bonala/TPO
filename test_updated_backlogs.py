#!/usr/bin/env python3

import requests
import json

def test_updated_backlog_calculation():
    """Test the updated backlog calculation that counts ALL F grades"""
    
    print("=" * 60)
    print("TESTING UPDATED BACKLOG CALCULATION")
    print("ALL F GRADES NOW COUNT AS BACKLOGS (REGARDLESS OF CREDITS)")
    print("=" * 60)
    
    try:
        # Test with the same range as shown in the screenshot
        url = "http://127.0.0.1:5001/tnp/register-range"
        data = {
            "start_register": "23B81A1201",
            "end_register": "23B81A1210"
        }
        
        print("Sending request to API...")
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            students = response.json()
            
            print(f"✅ API Response: {len(students)} students found")
            print("\n📊 UPDATED BACKLOG RESULTS:")
            print("-" * 40)
            
            total_students_with_backlogs = 0
            backlog_distribution = {}
            
            for student in students:
                student_id = student.get('student_id', 'Unknown')
                cgpa = student.get('cgpa', 0)
                backlogs = student.get('backlogs', 0)
                branch = student.get('branch', 'N/A')
                eligibility = student.get('eligibility', 'Unknown')
                
                # Track backlog distribution
                if backlogs in backlog_distribution:
                    backlog_distribution[backlogs] += 1
                else:
                    backlog_distribution[backlogs] = 1
                
                if backlogs > 0:
                    total_students_with_backlogs += 1
                
                # Show first 10 students
                if len([s for s in students if students.index(s) < student.get('student_id', '').split('A')[-1]]) < 10:
                    status = "🔴" if backlogs > 0 else "✅"
                    print(f"{status} {student_id}: CGPA {cgpa}, Backlogs {backlogs}, {eligibility}")
            
            print(f"\n📈 SUMMARY:")
            print(f"Total students: {len(students)}")
            print(f"Students with backlogs: {total_students_with_backlogs}")
            print(f"Students with 0 backlogs: {len(students) - total_students_with_backlogs}")
            
            print(f"\n📊 Backlog Distribution:")
            for backlog_count in sorted(backlog_distribution.keys()):
                count = backlog_distribution[backlog_count]
                print(f"  {backlog_count} backlogs: {count} students")
            
            # Calculate average
            total_backlogs = sum(backlogs * count for backlogs, count in backlog_distribution.items())
            avg_backlogs = total_backlogs / len(students) if students else 0
            print(f"\n📊 Average backlogs per student: {avg_backlogs:.2f}")
            
            if total_students_with_backlogs == 0:
                print("\n⚠️  Still showing 0 backlogs for all students!")
                print("This could mean:")
                print("1. These students genuinely have no F grades")
                print("2. Server restart may be needed to apply changes")
                print("3. Data consolidation is removing all F grades")
            else:
                print(f"\n✅ Success! Now showing backlogs correctly")
                print(f"   {total_students_with_backlogs} students have backlogs")
        
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API")
        print("Please make sure the Flask server is running on port 5001")
        print("Run: python app_tnp_only.py")
    except Exception as e:
        print(f"❌ Test Error: {e}")

def test_specific_student_with_details():
    """Test a specific student to see detailed subject breakdown"""
    
    print("\n" + "=" * 60)
    print("DETAILED STUDENT ANALYSIS")
    print("=" * 60)
    
    try:
        # Test with one specific student
        url = "http://127.0.0.1:5001/tnp/register-range"
        data = {
            "start_register": "23B81A1201",
            "end_register": "23B81A1201"  # Single student
        }
        
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            students = response.json()
            
            if students:
                student = students[0]
                student_id = student.get('student_id')
                
                print(f"🔍 Analyzing Student: {student_id}")
                print(f"CGPA: {student.get('cgpa', 'N/A')}")
                print(f"Backlogs: {student.get('backlogs', 'N/A')}")
                print(f"Branch: {student.get('branch', 'N/A')}")
                print(f"Regulation: {student.get('regulation', 'N/A')}")
                
                # Check if we have subject details
                if 'semesters' in student:
                    print(f"\n📚 Subject Breakdown:")
                    total_subjects = 0
                    f_grades = 0
                    
                    for sem_name, subjects in student['semesters'].items():
                        print(f"\n  {sem_name}:")
                        for subject in subjects:
                            code = subject.get('subject_code', subject.get('code', 'Unknown'))
                            grade = subject.get('grade', 'N/A')
                            credits = subject.get('credits', 0)
                            
                            total_subjects += 1
                            if grade.upper() == 'F':
                                f_grades += 1
                                print(f"    🔴 {code}: {grade} ({credits} credits) - BACKLOG")
                            else:
                                print(f"    ✅ {code}: {grade} ({credits} credits)")
                    
                    print(f"\n📊 Summary for {student_id}:")
                    print(f"Total subjects: {total_subjects}")
                    print(f"F grades found: {f_grades}")
                    print(f"API reported backlogs: {student.get('backlogs', 0)}")
                    
                    if f_grades != student.get('backlogs', 0):
                        print(f"⚠️  MISMATCH: Found {f_grades} F grades but API shows {student.get('backlogs', 0)} backlogs")
                    else:
                        print(f"✅ MATCH: F grades = reported backlogs")
                
        else:
            print(f"❌ API Error: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Detailed test error: {e}")

if __name__ == "__main__":
    test_updated_backlog_calculation()
    test_specific_student_with_details()
    
    print("\n" + "=" * 60)
    print("WHAT TO EXPECT:")
    print("- If students have F grades, backlogs should now be > 0")
    print("- If still showing 0, restart the Flask server")
    print("- The change counts ALL F grades (including 0-credit subjects)")
    print("=" * 60)
