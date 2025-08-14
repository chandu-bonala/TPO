#!/usr/bin/env python3

"""
Test the updated TNP filter logic:
1. CGPA >= specified value
2. Backlogs <= specified value  
3. Only show ELIGIBLE students (no "Not Eligible" students shown)
"""

import requests
import json

def test_tnp_filter_logic():
    """Test the TNP filter logic with various scenarios"""
    
    print("=" * 60)
    print("TESTING TNP FILTER LOGIC")
    print("CGPA >= min AND Backlogs <= max (ELIGIBLE ONLY)")
    print("=" * 60)
    
    # First, get some students to work with
    url = "http://127.0.0.1:5001/tnp/register-range"
    data = {
        "start_register": "23B81A1201",
        "end_register": "23B81A1220"
    }
    
    try:
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            students = response.json()
            
            print(f"✅ Fetched {len(students)} students for testing")
            
            # Show sample student data
            print("\n📊 Sample Student Data:")
            print("-" * 40)
            for i, student in enumerate(students[:5]):
                print(f"{student['student_id']}: CGPA {student['cgpa']}, Backlogs {student['backlogs']}")
            
            if len(students) > 5:
                print(f"... and {len(students) - 5} more students")
            
            # Test different filter scenarios
            test_scenarios = [
                {"min_cgpa": 5.0, "max_backlogs": 5, "description": "Lenient criteria (CGPA >= 5.0, Backlogs <= 5)"},
                {"min_cgpa": 6.0, "max_backlogs": 2, "description": "Moderate criteria (CGPA >= 6.0, Backlogs <= 2)"},
                {"min_cgpa": 7.0, "max_backlogs": 0, "description": "Strict criteria (CGPA >= 7.0, Backlogs <= 0)"},
                {"min_cgpa": 8.0, "max_backlogs": 0, "description": "Very strict criteria (CGPA >= 8.0, Backlogs <= 0)"},
            ]
            
            print(f"\n🔍 Testing Filter Scenarios:")
            print("=" * 60)
            
            for scenario in test_scenarios:
                min_cgpa = scenario["min_cgpa"]
                max_backlogs = scenario["max_backlogs"]
                description = scenario["description"]
                
                print(f"\n📋 {description}")
                print("-" * 40)
                
                # Apply filter logic manually
                eligible_students = []
                for student in students:
                    meets_cgpa = student['cgpa'] >= min_cgpa
                    meets_backlogs = student['backlogs'] <= max_backlogs
                    
                    if meets_cgpa and meets_backlogs:
                        eligible_students.append(student)
                
                print(f"Eligible students: {len(eligible_students)}")
                print(f"Percentage eligible: {(len(eligible_students)/len(students)*100):.1f}%")
                
                if eligible_students:
                    print("Sample eligible students:")
                    for student in eligible_students[:3]:
                        print(f"  ✅ {student['student_id']}: CGPA {student['cgpa']}, Backlogs {student['backlogs']}")
                    
                    if len(eligible_students) > 3:
                        print(f"  ... and {len(eligible_students) - 3} more")
                else:
                    print("  ❌ No students meet this criteria")
                
                # Check if any students would be "Not Eligible"
                not_eligible = [s for s in students if s['cgpa'] < min_cgpa or s['backlogs'] > max_backlogs]
                print(f"Students that would be filtered out: {len(not_eligible)}")
            
            print(f"\n" + "=" * 60)
            print("EXPECTED BEHAVIOR:")
            print("✅ Frontend should only show students who meet BOTH criteria")
            print("✅ All shown students will have 'Eligible' status")
            print("✅ No 'Not Eligible' students will be displayed")
            print("✅ Students not meeting criteria are completely filtered out")
            print("=" * 60)
            
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API")
        print("Please make sure the Flask server is running on port 5001")
    except Exception as e:
        print(f"❌ Test Error: {e}")

def show_filter_implementation_summary():
    """Show summary of how the filter should work"""
    
    print("\n" + "=" * 60)
    print("TNP FILTER IMPLEMENTATION SUMMARY")
    print("=" * 60)
    
    print("🎯 FILTER LOGIC:")
    print("   • Min CGPA (>=): Students must have CGPA greater than or equal to specified value")
    print("   • Max Backlogs (<=): Students must have backlogs less than or equal to specified value")
    print("   • BOTH conditions must be met for a student to be eligible")
    print()
    
    print("📋 FRONTEND BEHAVIOR:")
    print("   • Before filters: All students show 'Not Assessed' eligibility")
    print("   • After filters: Only students meeting BOTH criteria are displayed")
    print("   • All displayed students show 'Eligible' status")
    print("   • Students not meeting criteria are hidden (not shown as 'Not Eligible')")
    print()
    
    print("💡 EXAMPLES:")
    print("   Filter: CGPA >= 6.0, Backlogs <= 2")
    print("   Student A: CGPA 6.5, Backlogs 1 → ✅ SHOWN as 'Eligible'")
    print("   Student B: CGPA 5.8, Backlogs 1 → ❌ HIDDEN (CGPA too low)")
    print("   Student C: CGPA 7.0, Backlogs 3 → ❌ HIDDEN (too many backlogs)")
    print("   Student D: CGPA 5.5, Backlogs 4 → ❌ HIDDEN (both criteria failed)")
    
    print("\n✨ This ensures clean, placement-ready lists with only eligible candidates!")

if __name__ == "__main__":
    test_tnp_filter_logic()
    show_filter_implementation_summary()
