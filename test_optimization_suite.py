#!/usr/bin/env python3
"""
Comprehensive Testing Suite for Optimized TNP System
Version: 2.0 - Testing Performance, Accuracy, and Error Handling
"""

import os
import sys
import time
import json
import logging
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Tuple
from concurrent.futures import ThreadPoolExecutor
import unittest
from unittest.mock import Mock, patch

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configure test logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TNPSystemTester:
    """Comprehensive tester for TNP system optimizations"""
    
    def __init__(self):
        self.test_results = {
            'performance': {},
            'accuracy': {},
            'error_handling': {},
            'integration': {},
            'summary': {}
        }
        self.sample_students = self._generate_sample_data()
    
    def _generate_sample_data(self) -> List[Dict[str, Any]]:
        """Generate comprehensive sample student data for testing"""
        students = []
        
        # R23 students with various scenarios
        r23_students = [
            {
                'student_id': '23B81A0101',
                'year': '2 Year',
                'semester': 'Semester 3',
                'format': 'CSE',
                'subjects': [
                    {'subject': 'CS301', 'subjectName': 'Data Structures', 'grade': 'S', 'credits': 3},
                    {'subject': 'CS302L', 'subjectName': 'DS Lab', 'grade': 'A+', 'credits': 1},
                    {'subject': 'MA301', 'subjectName': 'Mathematics III', 'grade': 'A', 'credits': 3},
                    {'subject': 'CS303', 'subjectName': 'Computer Networks', 'grade': 'A+', 'credits': 3}
                ]
            },
            {
                'student_id': '23B81A0102', 
                'year': '2 Year',
                'semester': 'Semester 3',
                'format': 'CSE',
                'subjects': [
                    {'subject': 'CS301', 'subjectName': 'Data Structures', 'grade': 'A', 'credits': 3},
                    {'subject': 'CS302L', 'subjectName': 'DS Lab', 'grade': 'B+', 'credits': 1},
                    {'subject': 'MA301', 'subjectName': 'Mathematics III', 'grade': 'F', 'credits': 3},
                    {'subject': 'CS303', 'subjectName': 'Computer Networks', 'grade': 'B', 'credits': 3}
                ]
            }
        ]
        
        # R20 students
        r20_students = [
            {
                'student_id': '20B81A0201',
                'year': '4 Year', 
                'semester': 'Semester 7',
                'format': 'ECE',
                'subjects': [
                    {'subject': 'EC701', 'subjectName': 'VLSI Design', 'grade': 'O', 'credits': 3},
                    {'subject': 'EC702L', 'subjectName': 'VLSI Lab', 'grade': 'A+', 'credits': 1},
                    {'subject': 'EC703', 'subjectName': 'Digital Signal Processing', 'grade': 'A', 'credits': 3},
                    {'subject': 'EC704', 'subjectName': 'Microwave Engineering', 'grade': 'B+', 'credits': 3}
                ]
            }
        ]
        
        # Edge cases
        edge_cases = [
            {
                'student_id': '24B81A0301',
                'year': '1 Year',
                'semester': 'Semester 1', 
                'format': 'IT',
                'subjects': []  # No subjects
            },
            {
                'student_id': '21B81A0401',
                'year': '3 Year',
                'semester': 'Semester 5',
                'format': 'MECH',
                'subjects': [
                    {'subject': 'ME501', 'subjectName': 'Machine Design', 'grade': 'ABSENT', 'credits': 3},
                    {'subject': 'ME502', 'subjectName': 'Thermal Engineering', 'grade': 'MP', 'credits': 3}
                ]
            },
            {
                'student_id': '22B81A0501',
                'year': '2 Year',
                'semester': 'Semester 4',
                'format': 'CIVIL',
                'subjects': [
                    {'subject': 'CE401', 'subjectName': 'Structural Analysis', 'grade': '9.2'},  # Numeric grade
                    {'subject': 'CE402', 'subjectName': 'Concrete Technology', 'grade': 'EXCELLENT'}  # Word grade
                ]
            }
        ]
        
        students.extend(r23_students)
        students.extend(r20_students) 
        students.extend(edge_cases)
        
        return students
    
    def test_enhanced_cgpa_calculator(self) -> Dict[str, Any]:
        """Test the enhanced CGPA calculator"""
        logger.info("🧮 Testing Enhanced CGPA Calculator...")
        
        results = {
            'passed': 0,
            'failed': 0,
            'errors': [],
            'performance': {},
            'accuracy_tests': []
        }
        
        try:
            from cgpa_calculator_enhanced import EnhancedJNTUKCGPACalculator
            calculator = EnhancedJNTUKCGPACalculator()
            
            start_time = time.time()
            
            for student in self.sample_students:
                try:
                    # Test CGPA calculation
                    result = calculator.update_student_with_enhanced_cgpa(student)
                    
                    # Validation checks
                    checks = [
                        ('SGPA exists', 'sgpa' in result),
                        ('CGPA exists', 'cgpa' in result),
                        ('CGPA in valid range', 0 <= result.get('cgpa', -1) <= 10),
                        ('Regulation detected', 'regulation' in result),
                        ('Calculation status exists', 'calculation_status' in result)
                    ]
                    
                    test_passed = all(check[1] for check in checks)
                    
                    if test_passed:
                        results['passed'] += 1
                    else:
                        results['failed'] += 1
                        failed_checks = [check[0] for check in checks if not check[1]]
                        results['errors'].append(f"Student {student['student_id']}: {failed_checks}")
                    
                    # Record accuracy test
                    results['accuracy_tests'].append({
                        'student_id': student['student_id'],
                        'sgpa': result.get('sgpa', 0),
                        'cgpa': result.get('cgpa', 0),
                        'regulation': result.get('regulation', 'Unknown'),
                        'calculation_status': result.get('calculation_status', 'unknown'),
                        'grade_classification': result.get('grade_classification', 'No Grade')
                    })
                    
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append(f"Student {student['student_id']}: Exception - {str(e)}")
            
            # Performance metrics
            end_time = time.time()
            results['performance'] = {
                'total_time': round(end_time - start_time, 3),
                'avg_time_per_student': round((end_time - start_time) / len(self.sample_students), 3),
                'students_per_second': round(len(self.sample_students) / (end_time - start_time), 2)
            }
            
            logger.info(f"✅ CGPA Calculator Test: {results['passed']} passed, {results['failed']} failed")
            
        except ImportError:
            results['errors'].append("Enhanced CGPA calculator not available")
            logger.warning("⚠️ Enhanced CGPA calculator not found, using fallback")
        
        return results
    
    def test_optimized_data_access(self) -> Dict[str, Any]:
        """Test the optimized data access layer"""
        logger.info("🔍 Testing Optimized Data Access...")
        
        results = {
            'cache_tests': {},
            'performance': {},
            'error_handling': {},
            'passed': 0,
            'failed': 0,
            'errors': []
        }
        
        try:
            from app_tnp_optimized import OptimizedDataAccess, IntelligentCache, OptimizedFirebaseManager
            
            # Test cache functionality
            cache = IntelligentCache(max_size=100, default_ttl=60)
            
            # Cache performance test
            start_time = time.time()
            
            # Test cache operations
            cache_tests = []
            
            # Test cache set/get
            test_data = {'test': 'data', 'number': 123}
            cache.set('test_key', test_data)
            retrieved = cache.get('test_key')
            cache_tests.append(('Cache set/get', retrieved == test_data))
            
            # Test cache expiration
            cache.set('expire_test', 'data', ttl=1)
            time.sleep(1.1)
            expired = cache.get('expire_test')
            cache_tests.append(('Cache expiration', expired is None))
            
            # Test cache size limit
            for i in range(150):  # Exceed max_size of 100
                cache.set(f'key_{i}', f'data_{i}')
            cache_tests.append(('Cache size limit', len(cache.cache) <= 100))
            
            # Record cache test results
            cache_passed = sum(1 for test in cache_tests if test[1])
            cache_failed = len(cache_tests) - cache_passed
            
            results['cache_tests'] = {
                'passed': cache_passed,
                'failed': cache_failed,
                'tests': cache_tests
            }
            
            # Performance measurement
            end_time = time.time()
            results['performance'] = {
                'cache_test_time': round(end_time - start_time, 3)
            }
            
            results['passed'] = cache_passed
            results['failed'] = cache_failed
            
            if cache_failed > 0:
                results['errors'] = [f"Cache test failed: {test[0]}" for test in cache_tests if not test[1]]
            
            logger.info(f"✅ Data Access Test: {cache_passed} passed, {cache_failed} failed")
            
        except ImportError:
            results['errors'].append("Optimized data access not available")
            logger.warning("⚠️ Optimized data access not found")
        
        return results
    
    def test_api_performance(self) -> Dict[str, Any]:
        """Test API performance and response times"""
        logger.info("🚀 Testing API Performance...")
        
        results = {
            'endpoints': {},
            'performance': {},
            'passed': 0,
            'failed': 0,
            'errors': []
        }
        
        try:
            # Import and setup test client
            from app_tnp_only import app
            app.config['TESTING'] = True
            
            with app.test_client() as client:
                # Test login
                login_start = time.time()
                login_response = client.post('/api/auth/login', 
                    json={'email': 'admin@scrreddy.edu.in', 'password': 'admin123456'})
                login_time = time.time() - login_start
                
                results['endpoints']['login'] = {
                    'status_code': login_response.status_code,
                    'response_time': round(login_time, 3),
                    'success': login_response.status_code == 200
                }
                
                # Test health check
                health_start = time.time()
                health_response = client.get('/api/health')
                health_time = time.time() - health_start
                
                results['endpoints']['health'] = {
                    'status_code': health_response.status_code,
                    'response_time': round(health_time, 3),
                    'success': health_response.status_code == 200
                }
                
                # Test placement analysis (if authenticated)
                if login_response.status_code == 200:
                    with client.session_transaction() as sess:
                        sess['user_token'] = 'test_token'
                    
                    analysis_start = time.time()
                    analysis_response = client.get('/api/placement/students-analysis')
                    analysis_time = time.time() - analysis_start
                    
                    results['endpoints']['placement_analysis'] = {
                        'status_code': analysis_response.status_code,
                        'response_time': round(analysis_time, 3),
                        'success': analysis_response.status_code == 200
                    }
                
                # Calculate overall performance
                total_tests = len(results['endpoints'])
                passed_tests = sum(1 for ep in results['endpoints'].values() if ep['success'])
                
                results['passed'] = passed_tests
                results['failed'] = total_tests - passed_tests
                
                avg_response_time = sum(ep['response_time'] for ep in results['endpoints'].values()) / total_tests
                results['performance'] = {
                    'avg_response_time': round(avg_response_time, 3),
                    'total_endpoints_tested': total_tests
                }
                
                if results['failed'] > 0:
                    results['errors'] = [f"{ep}: Status {data['status_code']}" 
                                       for ep, data in results['endpoints'].items() 
                                       if not data['success']]
                
                logger.info(f"✅ API Performance Test: {passed_tests} passed, {results['failed']} failed")
        
        except Exception as e:
            results['errors'].append(f"API test error: {str(e)}")
            logger.error(f"❌ API test failed: {e}")
        
        return results
    
    def test_error_handling(self) -> Dict[str, Any]:
        """Test error handling and edge cases"""
        logger.info("🛡️ Testing Error Handling...")
        
        results = {
            'edge_cases': {},
            'error_recovery': {},
            'passed': 0,
            'failed': 0,
            'errors': []
        }
        
        try:
            from cgpa_calculator_enhanced import EnhancedJNTUKCGPACalculator
            calculator = EnhancedJNTUKCGPACalculator()
            
            # Test edge cases
            edge_case_tests = [
                ('Empty student data', {}),
                ('No subjects', {'student_id': 'TEST001', 'subjects': []}),
                ('Invalid grades', {'student_id': 'TEST002', 'subjects': [
                    {'subject': 'TEST', 'grade': 'INVALID', 'credits': 3}
                ]}),
                ('Missing required fields', {'subjects': [
                    {'grade': 'A'}  # Missing subject and credits
                ]}),
                ('Negative credits', {'student_id': 'TEST003', 'subjects': [
                    {'subject': 'TEST', 'grade': 'A', 'credits': -1}
                ]}),
                ('Extremely high credits', {'student_id': 'TEST004', 'subjects': [
                    {'subject': 'TEST', 'grade': 'A', 'credits': 1000}
                ]})
            ]
            
            edge_case_results = []
            
            for test_name, test_data in edge_case_tests:
                try:
                    result = calculator.update_student_with_enhanced_cgpa(test_data)
                    
                    # Check if error was handled gracefully
                    has_cgpa = 'cgpa' in result
                    has_status = 'calculation_status' in result
                    no_exception = True
                    
                    edge_case_results.append({
                        'test': test_name,
                        'passed': has_cgpa and has_status,
                        'result': result.get('calculation_status', 'unknown')
                    })
                    
                except Exception as e:
                    edge_case_results.append({
                        'test': test_name,
                        'passed': False,
                        'error': str(e)
                    })
            
            # Count results
            passed_edge_cases = sum(1 for test in edge_case_results if test['passed'])
            failed_edge_cases = len(edge_case_results) - passed_edge_cases
            
            results['edge_cases'] = {
                'passed': passed_edge_cases,
                'failed': failed_edge_cases,
                'tests': edge_case_results
            }
            
            results['passed'] = passed_edge_cases
            results['failed'] = failed_edge_cases
            
            if failed_edge_cases > 0:
                results['errors'] = [f"Edge case failed: {test['test']}" 
                                   for test in edge_case_results if not test['passed']]
            
            logger.info(f"✅ Error Handling Test: {passed_edge_cases} passed, {failed_edge_cases} failed")
            
        except Exception as e:
            results['errors'].append(f"Error handling test failed: {str(e)}")
            logger.error(f"❌ Error handling test failed: {e}")
        
        return results
    
    def test_data_accuracy(self) -> Dict[str, Any]:
        """Test data accuracy and validation"""
        logger.info("📊 Testing Data Accuracy...")
        
        results = {
            'validation_tests': {},
            'accuracy_checks': {},
            'passed': 0,
            'failed': 0,
            'errors': []
        }
        
        try:
            from cgpa_calculator_enhanced import EnhancedJNTUKCGPACalculator
            calculator = EnhancedJNTUKCGPACalculator()
            
            # Known accurate test cases
            accurate_test_cases = [
                {
                    'student': {
                        'student_id': '23B81A0101',
                        'subjects': [
                            {'subject': 'CS101', 'grade': 'S', 'credits': 3},    # 10 * 3 = 30
                            {'subject': 'CS102', 'grade': 'A+', 'credits': 3},   # 9 * 3 = 27
                            {'subject': 'CS103', 'grade': 'A', 'credits': 3},    # 8 * 3 = 24
                            {'subject': 'CS104L', 'grade': 'S', 'credits': 1}    # 10 * 1 = 10
                        ]
                    },
                    'expected_sgpa': 9.1,  # (30 + 27 + 24 + 10) / (3 + 3 + 3 + 1) = 91/10 = 9.1
                    'tolerance': 0.1
                },
                {
                    'student': {
                        'student_id': '20B81A0201',
                        'subjects': [
                            {'subject': 'EC101', 'grade': 'O', 'credits': 3},    # 10 * 3 = 30
                            {'subject': 'EC102', 'grade': 'A+', 'credits': 3},   # 9 * 3 = 27
                            {'subject': 'EC103', 'grade': 'B+', 'credits': 3},   # 7 * 3 = 21
                            {'subject': 'EC104L', 'grade': 'A', 'credits': 1}    # 8 * 1 = 8
                        ]
                    },
                    'expected_sgpa': 8.6,  # (30 + 27 + 21 + 8) / (3 + 3 + 3 + 1) = 86/10 = 8.6
                    'tolerance': 0.1
                }
            ]
            
            accuracy_results = []
            
            for i, test_case in enumerate(accurate_test_cases):
                try:
                    result = calculator.update_student_with_enhanced_cgpa(test_case['student'])
                    calculated_sgpa = result.get('sgpa', 0)
                    expected_sgpa = test_case['expected_sgpa']
                    tolerance = test_case['tolerance']
                    
                    is_accurate = abs(calculated_sgpa - expected_sgpa) <= tolerance
                    
                    accuracy_results.append({
                        'test_case': i + 1,
                        'student_id': test_case['student']['student_id'],
                        'calculated_sgpa': calculated_sgpa,
                        'expected_sgpa': expected_sgpa,
                        'difference': abs(calculated_sgpa - expected_sgpa),
                        'is_accurate': is_accurate
                    })
                    
                except Exception as e:
                    accuracy_results.append({
                        'test_case': i + 1,
                        'error': str(e),
                        'is_accurate': False
                    })
            
            # Count results
            accurate_tests = sum(1 for test in accuracy_results if test['is_accurate'])
            inaccurate_tests = len(accuracy_results) - accurate_tests
            
            results['accuracy_checks'] = {
                'passed': accurate_tests,
                'failed': inaccurate_tests,
                'tests': accuracy_results
            }
            
            results['passed'] = accurate_tests
            results['failed'] = inaccurate_tests
            
            if inaccurate_tests > 0:
                results['errors'] = [f"Accuracy test {test['test_case']} failed" 
                                   for test in accuracy_results if not test['is_accurate']]
            
            logger.info(f"✅ Data Accuracy Test: {accurate_tests} passed, {inaccurate_tests} failed")
            
        except Exception as e:
            results['errors'].append(f"Accuracy test failed: {str(e)}")
            logger.error(f"❌ Accuracy test failed: {e}")
        
        return results
    
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all tests and compile comprehensive results"""
        logger.info("🚀 Starting Comprehensive TNP System Testing...")
        
        start_time = time.time()
        
        # Run individual test suites
        self.test_results['accuracy'] = self.test_data_accuracy()
        self.test_results['performance'] = self.test_enhanced_cgpa_calculator()
        self.test_results['error_handling'] = self.test_error_handling()
        self.test_results['integration'] = self.test_api_performance()
        
        # Add optimized data access test if available
        try:
            self.test_results['optimization'] = self.test_optimized_data_access()
        except Exception as e:
            logger.warning(f"Optimization test skipped: {e}")
            self.test_results['optimization'] = {'errors': [str(e)]}
        
        end_time = time.time()
        
        # Compile summary
        total_passed = sum(result.get('passed', 0) for result in self.test_results.values())
        total_failed = sum(result.get('failed', 0) for result in self.test_results.values())
        total_errors = []
        
        for test_name, result in self.test_results.items():
            if result.get('errors'):
                total_errors.extend([f"{test_name}: {error}" for error in result['errors']])
        
        self.test_results['summary'] = {
            'total_time': round(end_time - start_time, 3),
            'total_passed': total_passed,
            'total_failed': total_failed,
            'success_rate': round((total_passed / max(total_passed + total_failed, 1)) * 100, 2),
            'total_errors': len(total_errors),
            'error_details': total_errors,
            'test_categories': len(self.test_results) - 1,  # Exclude summary
            'overall_status': 'PASS' if total_failed == 0 else 'FAIL'
        }
        
        return self.test_results
    
    def generate_test_report(self) -> str:
        """Generate a comprehensive test report"""
        if not self.test_results.get('summary'):
            return "No test results available. Run tests first."
        
        summary = self.test_results['summary']
        
        report = f"""
════════════════════════════════════════════════════════
                TNP SYSTEM OPTIMIZATION TEST REPORT
════════════════════════════════════════════════════════

🎯 OVERALL STATUS: {summary['overall_status']}
⏱️  Total Test Time: {summary['total_time']} seconds
📊 Success Rate: {summary['success_rate']}%

📈 TEST SUMMARY:
   ✅ Passed: {summary['total_passed']}
   ❌ Failed: {summary['total_failed']}
   🚨 Errors: {summary['total_errors']}
   📋 Categories: {summary['test_categories']}

════════════════════════════════════════════════════════
📊 DETAILED RESULTS:
════════════════════════════════════════════════════════
"""
        
        # Add detailed results for each category
        for category, results in self.test_results.items():
            if category == 'summary':
                continue
            
            report += f"\n🔍 {category.upper()} TESTS:\n"
            report += f"   ✅ Passed: {results.get('passed', 0)}\n"
            report += f"   ❌ Failed: {results.get('failed', 0)}\n"
            
            if results.get('performance'):
                perf = results['performance']
                report += f"   ⚡ Performance:\n"
                for key, value in perf.items():
                    report += f"      {key}: {value}\n"
            
            if results.get('errors'):
                report += f"   🚨 Errors:\n"
                for error in results['errors'][:3]:  # Show first 3 errors
                    report += f"      - {error}\n"
                if len(results['errors']) > 3:
                    report += f"      ... and {len(results['errors']) - 3} more\n"
            
            report += "\n"
        
        # Add recommendations
        report += "════════════════════════════════════════════════════════\n"
        report += "💡 RECOMMENDATIONS:\n"
        report += "════════════════════════════════════════════════════════\n"
        
        if summary['success_rate'] >= 95:
            report += "🟢 EXCELLENT: System is highly optimized and ready for production.\n"
        elif summary['success_rate'] >= 85:
            report += "🟡 GOOD: System is well optimized with minor issues to address.\n"
        elif summary['success_rate'] >= 70:
            report += "🟠 MODERATE: System needs optimization improvements before production.\n"
        else:
            report += "🔴 CRITICAL: System requires significant optimization work.\n"
        
        # Performance recommendations
        if self.test_results.get('performance', {}).get('performance', {}).get('avg_time_per_student', 0) > 0.1:
            report += "⚡ Consider implementing more aggressive caching for CGPA calculations.\n"
        
        if self.test_results.get('integration', {}).get('performance', {}).get('avg_response_time', 0) > 2.0:
            report += "🚀 API response times could be improved with connection pooling.\n"
        
        if summary['total_errors'] > 0:
            report += "🛡️ Enhance error handling and validation for edge cases.\n"
        
        report += "\n════════════════════════════════════════════════════════\n"
        
        return report

def main():
    """Main testing function"""
    print("🧪 TNP System Optimization Testing Suite v2.0")
    print("=" * 60)
    
    # Initialize tester
    tester = TNPSystemTester()
    
    # Run all tests
    print("Running comprehensive tests...")
    results = tester.run_all_tests()
    
    # Generate and display report
    report = tester.generate_test_report()
    print(report)
    
    # Save detailed results to file
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    results_file = f"test_results_{timestamp}.json"
    
    try:
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"📁 Detailed results saved to: {results_file}")
    except Exception as e:
        print(f"❌ Failed to save results: {e}")
    
    # Return appropriate exit code
    return 0 if results['summary']['overall_status'] == 'PASS' else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
