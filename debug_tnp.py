"""
DEBUG SCRIPT - Test Firebase Connection and Data Access
This script will help identify the exact issue with TNP loading
"""

import json
import os
from pathlib import Path
import firebase_admin
from firebase_admin import credentials, firestore

def test_firebase_connection():
    """Test Firebase connection"""
    print("🔥 TESTING FIREBASE CONNECTION")
    print("="*50)
    
    try:
        service_account_path = "serviceAccount.json"
        if not os.path.exists(service_account_path):
            print("❌ Service account file not found!")
            return False
            
        print("✅ Service account file exists")
        
        if not firebase_admin._apps:
            cred = credentials.Certificate(service_account_path)
            firebase_admin.initialize_app(cred, {
                'storageBucket': 'plant-ec218.appspot.com'
            })
            print("✅ Firebase app initialized")
        else:
            print("✅ Firebase app already initialized")
        
        db = firestore.client()
        print("✅ Firestore client connected")
        
        # Test a simple query
        collections = list(db.collections())
        print(f"✅ Found {len(collections)} collections in Firestore")
        
        return True
        
    except Exception as e:
        print(f"❌ Firebase connection failed: {e}")
        return False

def test_data_files():
    """Test local data files"""
    print("\n📁 TESTING DATA FILES")
    print("="*50)
    
    data_dir = Path("data")
    if not data_dir.exists():
        print("❌ Data directory not found!")
        return []
    
    json_files = list(data_dir.glob("*.json"))
    print(f"✅ Found {len(json_files)} JSON files")
    
    all_students = []
    student_ids = []
    
    for i, json_file in enumerate(json_files[:5]):  # Test first 5 files
        try:
            print(f"\n📄 File {i+1}: {json_file.name}")
            
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                students = data.get('students', [])
                
            print(f"   📊 Students: {len(students)}")
            
            for j, student in enumerate(students[:3]):  # Show first 3 students
                student_id = student.get('student_id', 'N/A')
                sgpa = student.get('sgpa', 'N/A')
                print(f"   👤 Student {j+1}: {student_id} (SGPA: {sgpa})")
                
                if student_id != 'N/A':
                    all_students.append(student)
                    student_ids.append(student_id)
                    
        except Exception as e:
            print(f"   ❌ Error reading file: {e}")
    
    if student_ids:
        student_ids.sort()
        print(f"\n📈 SUMMARY:")
        print(f"   Total students loaded: {len(student_ids)}")
        print(f"   ID Range: {student_ids[0]} to {student_ids[-1]}")
        print(f"   Sample IDs: {student_ids[:10]}")
    
    return all_students

def test_register_range(students, start_reg="17B81A0100", end_reg="17B81A0150"):
    """Test register number range filtering"""
    print(f"\n🔍 TESTING REGISTER RANGE: {start_reg} to {end_reg}")
    print("="*60)
    
    filtered_students = []
    for student in students:
        student_id = student.get('student_id', '')
        if start_reg <= student_id <= end_reg:
            filtered_students.append(student)
    
    print(f"✅ Found {len(filtered_students)} students in range")
    
    for i, student in enumerate(filtered_students[:10]):  # Show first 10
        student_id = student.get('student_id', 'N/A')
        sgpa = student.get('sgpa', 'N/A')
        print(f"   {i+1:2d}. {student_id} (SGPA: {sgpa})")
    
    if len(filtered_students) > 10:
        print(f"   ... and {len(filtered_students) - 10} more students")
    
    return filtered_students

def main():
    """Main debug function"""
    print("🚀 TNP DEBUG ANALYSIS")
    print("="*50)
    
    # Test Firebase
    firebase_ok = test_firebase_connection()
    
    # Test data files
    students = test_data_files()
    
    if students:
        # Test range filtering
        test_students = test_register_range(students)
        
        if test_students:
            print(f"\n✅ SUCCESS: Found {len(test_students)} students in test range")
            print("🎯 Your TNP system should work with these register numbers!")
        else:
            print("\n❌ No students found in test range")
            print("💡 Try a different register number range")
    else:
        print("\n❌ No student data loaded - check your data files")
    
    print(f"\n🏁 DEBUG COMPLETE")
    print(f"   Firebase: {'✅' if firebase_ok else '❌'}")
    print(f"   Data Files: {'✅' if students else '❌'}")

if __name__ == "__main__":
    main()
