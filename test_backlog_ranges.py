#!/usr/bin/env python3

# Test a wider range to see if ANY student has backlogs

import requests
import json

def test_wider_range():
    """Test a wider range to see if any students have backlogs"""
    
    print("=== TESTING WIDER RANGE FOR BACKLOGS ===")
    
    # Test different ranges
    ranges_to_test = [
        ("23B81A1201", "23B81A1250"),  # Wider CSE range
        ("23B81A0501", "23B81A0520"),  # Different branch (ECE)
        ("22B81A1201", "22B81A1220"),  # Different year
    ]
    
    url = "http://127.0.0.1:5001/tnp/register-range"
    
    for start, end in ranges_to_test:
        print(f"\nTesting range: {start} to {end}")
        print("-" * 40)
        
        try:
            data = {"start_register": start, "end_register": end}
            response = requests.post(url, json=data, timeout=10)
            
            if response.status_code == 200:
                students = response.json()
                print(f"Found {len(students)} students")
                
                backlog_counts = {}
                for student in students:
                    backlogs = student.get('backlogs', 0)
                    if backlogs in backlog_counts:
                        backlog_counts[backlogs] += 1
                    else:
                        backlog_counts[backlogs] = 1
                
                print("Backlog distribution:")
                for backlog_count, num_students in sorted(backlog_counts.items()):
                    print(f"  {backlog_count} backlogs: {num_students} students")
                
                # Show any students with backlogs
                students_with_backlogs = [s for s in students if s.get('backlogs', 0) > 0]
                if students_with_backlogs:
                    print(f"\nStudents with backlogs:")
                    for student in students_with_backlogs[:5]:  # Show first 5
                        print(f"  {student['student_id']}: {student['backlogs']} backlogs, CGPA: {student['cgpa']}")
                else:
                    print("  No students with backlogs found in this range")
                    
            else:
                print(f"Error {response.status_code}: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("Server not reachable - make sure Flask app is running on port 5001")
        except Exception as e:
            print(f"Error: {e}")
    
    print("\n" + "="*60)
    print("ANALYSIS:")
    print("If all ranges show 0 backlogs, it suggests:")
    print("1. These students have no failed credit-bearing subjects")
    print("2. Previous backlog counts may have included 0-credit subjects")
    print("3. Current calculation is more accurate for placement purposes")

if __name__ == "__main__":
    test_wider_range()
