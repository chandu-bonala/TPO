#!/usr/bin/env python3
"""
Test branch detection logic
"""

def test_branch_detection():
    """Test branch detection for different student ID formats"""
    
    print("=== Testing Branch Detection Logic ===")
    
    test_cases = [
        "23B81A1201",  # Should be CSE
        "23B05A1201",  # Should be ECE  
        "23B12A1201",  # Should be EEE
        "23B04A1201",  # Should be MECH
        "23B03A1201",  # Should be CIVIL
        "23B67A1201",  # Should be IT
        "20B81A1201",  # Should be CSE (R20)
        "17B81A1201",  # Should be CSE (older)
    ]
    
    branch_map = {
        '81': 'CSE', '05': 'ECE', '12': 'EEE', '04': 'MECH', 
        '03': 'CIVIL', '67': 'IT', '02': 'AERO', '15': 'MINING',
        '31': 'CSE-AI', '32': 'CSE-DS', '33': 'CSE-CS'
    }
    
    for student_id in test_cases:
        print(f"\nStudent ID: {student_id}")
        print(f"Positions:  {''.join(str(i) for i in range(len(student_id)))}")
        
        if len(student_id) >= 7:
            # Test different extraction methods
            method1 = student_id[3:5]  # Characters 3-4
            method2 = student_id[4:6]  # Characters 4-5  
            method3 = student_id[5:7]  # Characters 5-6
            
            print(f"Method 1 [3:5]: '{method1}' -> {branch_map.get(method1, 'Unknown')}")
            print(f"Method 2 [4:6]: '{method2}' -> {branch_map.get(method2, 'Unknown')}")
            print(f"Method 3 [5:7]: '{method3}' -> {branch_map.get(method3, 'Unknown')}")
            
            # The correct method should extract "81", "05", etc.
            if method2 in branch_map:
                print(f"✅ Correct: Method 2 gives '{method2}' = {branch_map[method2]}")
            elif method1 in branch_map:
                print(f"✅ Correct: Method 1 gives '{method1}' = {branch_map[method1]}")
            elif method3 in branch_map:
                print(f"✅ Correct: Method 3 gives '{method3}' = {branch_map[method3]}")
            else:
                print(f"❌ None of the methods work for {student_id}")

if __name__ == "__main__":
    test_branch_detection()
