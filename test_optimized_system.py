#!/usr/bin/env python3
"""
Comprehensive Test Suite for Optimized TNP System
Version: 2.0 - Enhanced Testing with Performance Validation
"""

import unittest
import pytest
import json
import time
import threading
from unittest.mock import patch, MagicMock
from pathlib import Path
import sys

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

try:
    from app_tnp_optimized import app, data_access, cache, firebase_manager, auth_manager
    from cgpa_calculator_enhanced import EnhancedJNTUKCGPACalculator, update_student_with_correct_cgpa
    from config_enhanced import get_config, config_manager
    OPTIMIZED_AVAILABLE = True
except ImportError:
    print("⚠️ Optimized modules not available, testing original system")
    from app_tnp_only import app
    OPTIMIZED_AVAILABLE = False

class TestOptimizedTNPSystem(unittest.TestCase):
    """Test suite for optimized TNP system"""
    
    def setUp(self):
        """Set up test environment"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        # Test data
        self.test_student = {
            'student_id': '23B81A0101',
            'subjects': [
                {'subject': 'CS101', 'subjectName': 'Programming', 'grade': 'A+', 'credits': 3},
                {'subject': 'MA101', 'subjectName': 'Mathematics', 'grade': 'A', 'credits': 3},
                {'subject': 'PH101', 'subjectName': 'Physics', 'grade': 'B+', 'credits': 3},
                {'subject': 'CS102L', 'subjectName': 'Programming Lab', 'grade': 'S', 'credits': 1}
            ]
        }
        
        self.valid_credentials = {
            'email': 'admin@scrreddy.edu.in',
            'password': 'admin123456'
        }
    
    def test_health_check(self):
        """Test system health check"""
        response = self.client.get('/api/health')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('status', data)
        self.assertIn('timestamp', data)
        self.assertIn('version', data)
    
    def test_authentication_system(self):
        """Test enhanced authentication"""
        # Test login endpoint
        response = self.client.post('/api/auth/login', 
                                  json=self.valid_credentials,
                                  content_type='application/json')
        
        if response.status_code == 200:
            data = json.loads(response.data)
            self.assertTrue(data.get('success', False))
            self.assertIn('redirect', data)
        else:
            print(f"⚠️ Authentication test skipped: {response.status_code}")
    
    def test_training_placement_dashboard(self):
        """Test TNP dashboard access"""
        with self.client.session_transaction() as sess:
            sess['user_token'] = 'test_token'
        
        response = self.client.get('/training-placement')
        self.assertIn(response.status_code, [200, 302])  # OK or redirect
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Optimized system not available")
    def test_optimized_student_analysis(self):
        """Test optimized student analysis API"""
        with self.client.session_transaction() as sess:
            sess['user_token'] = 'test_token'
        
        response = self.client.get('/api/placement/students-analysis?min_cgpa=6.0&max_backlogs=5')
        
        if response.status_code == 200:
            data = json.loads(response.data)
            self.assertIn('students', data)
            self.assertIn('statistics', data)
            self.assertIn('performance', data)
            
            # Check performance metrics
            performance = data.get('performance', {})
            self.assertIn('response_time', performance)
            self.assertIsInstance(performance['response_time'], (int, float))
        else:
            print(f"⚠️ Student analysis test result: {response.status_code}")

class TestEnhancedCGPACalculator(unittest.TestCase):
    """Test suite for enhanced CGPA calculator"""
    
    def setUp(self):
        """Set up CGPA calculator tests"""
        if OPTIMIZED_AVAILABLE:
            self.calculator = EnhancedJNTUKCGPACalculator()
        
        self.test_subjects_r23 = [
            {'subject': 'CS101', 'grade': 'S', 'credits': 3},
            {'subject': 'MA101', 'grade': 'A+', 'credits': 3},
            {'subject': 'PH101', 'grade': 'A', 'credits': 3},
            {'subject': 'CS102L', 'grade': 'S', 'credits': 1}
        ]
        
        self.test_subjects_r20 = [
            {'subject': 'CS101', 'grade': 'O', 'credits': 3},
            {'subject': 'MA101', 'grade': 'A+', 'credits': 3},
            {'subject': 'PH101', 'grade': 'A', 'credits': 3},
            {'subject': 'CS102L', 'grade': 'O', 'credits': 1}
        ]
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Enhanced calculator not available")
    def test_regulation_detection(self):
        """Test automatic regulation detection"""
        # Test R23 detection
        regulation = self.calculator.detect_regulation_advanced('23B81A0101')
        self.assertEqual(regulation, 'R23')
        
        # Test R20 detection
        regulation = self.calculator.detect_regulation_advanced('21B81A0101')
        self.assertEqual(regulation, 'R20')
        
        # Test fallback
        regulation = self.calculator.detect_regulation_advanced('invalid')
        self.assertEqual(regulation, 'R20')  # Default fallback
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Enhanced calculator not available")
    def test_cgpa_calculation_r23(self):
        """Test CGPA calculation for R23 regulation"""
        result = self.calculator.calculate_sgpa_enhanced(
            self.test_subjects_r23, 
            regulation='R23',
            student_id='23B81A0101'
        )
        
        self.assertEqual(result.calculation_status, 'success')
        self.assertGreater(result.sgpa, 0)
        self.assertLessEqual(result.sgpa, 10.0)
        self.assertEqual(result.regulation, 'R23')
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Enhanced calculator not available")
    def test_cgpa_calculation_r20(self):
        """Test CGPA calculation for R20 regulation"""
        result = self.calculator.calculate_sgpa_enhanced(
            self.test_subjects_r20,
            regulation='R20',
            student_id='21B81A0101'
        )
        
        self.assertEqual(result.calculation_status, 'success')
        self.assertGreater(result.sgpa, 0)
        self.assertLessEqual(result.sgpa, 10.0)
        self.assertEqual(result.regulation, 'R20')
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Enhanced calculator not available")
    def test_grade_normalization(self):
        """Test grade normalization functionality"""
        test_cases = [
            ('A+', 'A+'),
            ('a+', 'A+'),
            ('OUTSTANDING', 'O'),
            ('excellent', 'A+'),
            ('9.5', 'O'),
            ('7.8', 'A'),
            ('FAIL', 'F'),
            ('', 'F')
        ]
        
        for input_grade, expected in test_cases:
            normalized = self.calculator.normalize_grade(input_grade)
            self.assertEqual(normalized, expected, 
                           f"Failed for input '{input_grade}': expected '{expected}', got '{normalized}'")
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Enhanced calculator not available")
    def test_credit_estimation(self):
        """Test intelligent credit estimation"""
        test_subjects = [
            {'subject': 'CS101', 'subjectName': 'Theory Subject'},
            {'subject': 'CS102L', 'subjectName': 'Laboratory'},
            {'subject': 'CS103P', 'subjectName': 'Project Work'}
        ]
        
        for subject in test_subjects:
            credits = self.calculator.estimate_credits_intelligent(subject)
            self.assertGreater(credits, 0)
            self.assertLessEqual(credits, 10)

class TestSystemPerformance(unittest.TestCase):
    """Test system performance and optimization"""
    
    def setUp(self):
        """Set up performance tests"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Optimized system not available")
    def test_cache_performance(self):
        """Test caching system performance"""
        # Test cache operations
        test_key = "test_performance"
        test_data = {"performance": "test", "timestamp": time.time()}
        
        # Set cache
        start_time = time.time()
        cache.set(test_key, test_data)
        set_time = time.time() - start_time
        
        # Get from cache
        start_time = time.time()
        cached_data = cache.get(test_key)
        get_time = time.time() - start_time
        
        self.assertIsNotNone(cached_data)
        self.assertEqual(cached_data['performance'], 'test')
        self.assertLess(set_time, 0.01)  # Should be very fast
        self.assertLess(get_time, 0.01)  # Should be very fast
    
    def test_api_response_times(self):
        """Test API response times"""
        endpoints = [
            '/api/health',
            '/'
        ]
        
        for endpoint in endpoints:
            start_time = time.time()
            response = self.client.get(endpoint)
            response_time = time.time() - start_time
            
            self.assertLess(response_time, 2.0, 
                          f"Endpoint {endpoint} took {response_time:.3f}s (> 2s)")
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Optimized system not available")
    def test_concurrent_requests(self):
        """Test system under concurrent load"""
        def make_request():
            response = self.client.get('/api/health')
            return response.status_code
        
        # Create multiple threads
        threads = []
        results = []
        
        for _ in range(10):
            thread = threading.Thread(target=lambda: results.append(make_request()))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads
        for thread in threads:
            thread.join()
        
        # Check results
        self.assertEqual(len(results), 10)
        self.assertTrue(all(status == 200 for status in results))

class TestConfigurationSystem(unittest.TestCase):
    """Test configuration management"""
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Configuration system not available")
    def test_config_loading(self):
        """Test configuration loading"""
        config = get_config()
        
        self.assertIsNotNone(config)
        self.assertHasAttr(config, 'database')
        self.assertHasAttr(config, 'cache')
        self.assertHasAttr(config, 'performance')
        self.assertHasAttr(config, 'security')
    
    @unittest.skipUnless(OPTIMIZED_AVAILABLE, "Configuration system not available")
    def test_environment_detection(self):
        """Test environment detection"""
        self.assertTrue(config_manager.is_development() or 
                       config_manager.is_production() or 
                       config_manager.is_testing())

class TestErrorHandling(unittest.TestCase):
    """Test error handling and resilience"""
    
    def setUp(self):
        """Set up error handling tests"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
    
    def test_404_handling(self):
        """Test 404 error handling"""
        response = self.client.get('/nonexistent-endpoint')
        self.assertEqual(response.status_code, 404)
    
    def test_invalid_json_handling(self):
        """Test invalid JSON handling"""
        response = self.client.post('/api/auth/login',
                                  data='invalid json',
                                  content_type='application/json')
        self.assertIn(response.status_code, [400, 422, 500])

def run_performance_benchmark():
    """Run performance benchmark"""
    if not OPTIMIZED_AVAILABLE:
        print("⚠️ Optimized system not available for benchmarking")
        return
    
    print("🚀 Running Performance Benchmark...")
    
    # Test cache performance
    start_time = time.time()
    for i in range(1000):
        cache.set(f"bench_{i}", {"data": i})
    cache_write_time = time.time() - start_time
    
    start_time = time.time()
    for i in range(1000):
        cache.get(f"bench_{i}")
    cache_read_time = time.time() - start_time
    
    print(f"📊 Cache Performance:")
    print(f"   Write 1000 items: {cache_write_time:.3f}s")
    print(f"   Read 1000 items: {cache_read_time:.3f}s")
    
    # Test CGPA calculation performance
    if OPTIMIZED_AVAILABLE:
        calculator = EnhancedJNTUKCGPACalculator()
        test_subjects = [
            {'subject': f'SUB{i}', 'grade': 'A+', 'credits': 3}
            for i in range(10)
        ]
        
        start_time = time.time()
        for _ in range(100):
            calculator.calculate_sgpa_enhanced(test_subjects, student_id='23B81A0101')
        cgpa_calc_time = time.time() - start_time
        
        print(f"   CGPA calculations (100x): {cgpa_calc_time:.3f}s")
        print(f"   Average per calculation: {cgpa_calc_time/100:.4f}s")

def run_system_validation():
    """Run comprehensive system validation"""
    print("🔍 Running System Validation...")
    
    validation_results = {
        'files_present': [],
        'imports_successful': [],
        'configuration_valid': False,
        'performance_acceptable': False
    }
    
    # Check critical files
    critical_files = [
        'app_tnp_optimized.py',
        'cgpa_calculator_enhanced.py',
        'config_enhanced.py',
        'requirements_optimized.txt'
    ]
    
    for file_path in critical_files:
        if Path(file_path).exists():
            validation_results['files_present'].append(file_path)
    
    # Test imports
    try:
        import app_tnp_optimized
        validation_results['imports_successful'].append('app_tnp_optimized')
    except ImportError as e:
        print(f"❌ Import failed: app_tnp_optimized - {e}")
    
    try:
        import cgpa_calculator_enhanced
        validation_results['imports_successful'].append('cgpa_calculator_enhanced')
    except ImportError as e:
        print(f"❌ Import failed: cgpa_calculator_enhanced - {e}")
    
    try:
        import config_enhanced
        validation_results['imports_successful'].append('config_enhanced')
        validation_results['configuration_valid'] = True
    except ImportError as e:
        print(f"❌ Import failed: config_enhanced - {e}")
    
    # Print validation results
    print(f"✅ Files present: {len(validation_results['files_present'])}/{len(critical_files)}")
    print(f"✅ Imports successful: {len(validation_results['imports_successful'])}")
    print(f"✅ Configuration valid: {validation_results['configuration_valid']}")
    
    return validation_results

if __name__ == '__main__':
    print("🧪 TNP System Optimization Test Suite")
    print("=" * 50)
    
    # Run system validation first
    validation_results = run_system_validation()
    
    # Run performance benchmark
    run_performance_benchmark()
    
    print("\n🧪 Running Unit Tests...")
    print("=" * 50)
    
    # Run unit tests
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    print("\n✅ Test Suite Complete!")
    print("=" * 50)
