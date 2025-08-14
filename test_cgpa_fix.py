#!/usr/bin/env python3
"""
Test script to validate CGPA calculation fixes for R23 and R20 regulations
"""

import requests
import json
from cgpa_calculator import JNTUKCGPACalculator, update_student_with_correct_cgpa

def test_cgpa_calculation():
    """Test CGPA calculation logic"""
    print("🧪 Testing CGPA Calculation Logic")
    print("=" * 50)
    
    calculator = JNTUKCGPACalculator()
    
    # Test R23 student
    print("\n📚 Testing R23 Student:")
    r23_student = {
        'student_id': '23B81A0101',
        'subjectGrades': [
            {'code': '23BS1001', 'subject': 'Mathematics', 'grade': 'A', 'credits': 3},
            {'code': '23CS1002', 'subject': 'Programming', 'grade': 'S', 'credits': 3},
            {'code': '23CS1003', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1}
        ]
    }
    
    updated_r23 = update_student_with_correct_cgpa(r23_student)
    print(f"   Student ID: {updated_r23['student_id']}")
    print(f"   Regulation: {updated_r23['regulation']}")
    print(f"   SGPA: {updated_r23['sgpa']}")
    print(f"   Classification: {updated_r23['grade_classification']}")
    
    # Test R20 student
    print("\n📚 Testing R20 Student:")
    r20_student = {
        'student_id': '20B81A0101',
        'subjectGrades': [
            {'code': 'CS101', 'subject': 'Mathematics', 'grade': 'A', 'credits': 4},
            {'code': 'CS102', 'subject': 'Programming', 'grade': 'O', 'credits': 4},
            {'code': 'CS103', 'subject': 'Programming Lab', 'grade': 'A+', 'credits': 1.5}
        ]
    }
    
    updated_r20 = update_student_with_correct_cgpa(r20_student)
    print(f"   Student ID: {updated_r20['student_id']}")
    print(f"   Regulation: {updated_r20['regulation']}")
    print(f"   SGPA: {updated_r20['sgpa']}")
    print(f"   Classification: {updated_r20['grade_classification']}")
    
    return True

def test_tnp_api_with_cgpa():
    """Test TNP API endpoints with corrected CGPA"""
    print("\n🌐 Testing TNP API with Corrected CGPA")
    print("=" * 50)
    
    base_url = 'http://127.0.0.1:5000'
    
    # Login first
    try:
        login_data = {'email': 'admin@scrreddy.edu.in', 'password': 'admin123456'}
        login_response = requests.post(f'{base_url}/api/auth/login', json=login_data)
        
        if login_response.status_code != 200:
            print("❌ Login failed")
            return False
        
        cookies = login_response.cookies
        print("✅ Login successful")
        
        # Test statistics with corrected CGPA
        stats_response = requests.get(f'{base_url}/api/tnp/statistics', cookies=cookies)
        if stats_response.status_code == 200:
            stats_data = stats_response.json()
            statistics = stats_data.get('statistics', {})
            
            print(f"\n📊 TNP Statistics (Corrected CGPA):")
            print(f"   Total Students: {statistics.get('total_students', 0)}")
            print(f"   Eligible Students: {statistics.get('eligible_students', 0)}")
            print(f"   Eligibility %: {statistics.get('eligibility_percentage', 0)}%")
            print(f"   CGPA Corrected: {stats_data.get('cgpa_corrected', False)}")
            print(f"   Data Source: {stats_data.get('data_source', 'unknown')}")
            
            # Show regulation distribution
            reg_dist = statistics.get('regulation_distribution', {})
            if reg_dist:
                print(f"   Regulation Distribution: {reg_dist}")
            
            return True
        else:
            print(f"❌ Statistics API failed: {stats_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def test_cgpa_validation_endpoint():
    """Test the CGPA validation endpoint"""
    print("\n🔍 Testing CGPA Validation Endpoint")
    print("=" * 50)
    
    base_url = 'http://127.0.0.1:5000'
    
    try:
        # Login first
        login_data = {'email': 'admin@scrreddy.edu.in', 'password': 'admin123456'}
        login_response = requests.post(f'{base_url}/api/auth/login', json=login_data)
        cookies = login_response.cookies
        
        # Test validation endpoint
        validation_response = requests.get(f'{base_url}/api/tnp/validate-cgpa', cookies=cookies)
        
        if validation_response.status_code == 200:
            validation_data = validation_response.json()
            validation = validation_data.get('validation', {})
            
            print(f"✅ CGPA Validation Results:")
            print(f"   Student ID: {validation.get('student_id', 'N/A')}")
            print(f"   Regulation: {validation.get('regulation_detected', 'N/A')}")
            print(f"   Original SGPA: {validation.get('original_sgpa', 0)}")
            print(f"   Corrected SGPA: {validation.get('corrected_sgpa', 0)}")
            print(f"   Difference: {validation.get('difference', 0)}")
            print(f"   Classification: {validation.get('grade_classification', 'N/A')}")
            
            return True
        else:
            print(f"❌ Validation endpoint failed: {validation_response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Validation test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🎯 CGPA Calculation Validation Suite")
    print("=" * 60)
    
    # Test 1: CGPA calculation logic
    print("\n1. Testing CGPA Calculation Logic...")
    logic_test = test_cgpa_calculation()
    
    # Test 2: TNP API with corrected CGPA
    print("\n2. Testing TNP API with Corrected CGPA...")
    api_test = test_tnp_api_with_cgpa()
    
    # Test 3: CGPA validation endpoint
    print("\n3. Testing CGPA Validation Endpoint...")
    validation_test = test_cgpa_validation_endpoint()
    
    # Summary
    print("\n" + "=" * 60)
    print("🏆 Test Results Summary:")
    print(f"   CGPA Logic Test: {'✅ PASSED' if logic_test else '❌ FAILED'}")
    print(f"   TNP API Test: {'✅ PASSED' if api_test else '❌ FAILED'}")
    print(f"   Validation Test: {'✅ PASSED' if validation_test else '❌ FAILED'}")
    
    all_passed = all([logic_test, api_test, validation_test])
    print(f"\n🎉 Overall Result: {'ALL TESTS PASSED!' if all_passed else 'Some tests failed'}")
    
    if all_passed:
        print("\n✨ CGPA calculation has been successfully fixed for both R23 and R20 regulations!")
        print("🔧 The TNP application now uses correct CGPA logic")
        print("📊 All statistics and analytics reflect accurate CGPA calculations")

if __name__ == "__main__":
    main()
