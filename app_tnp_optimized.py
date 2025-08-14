#!/usr/bin/env python3
"""
Optimized TNP Result Analysis System with Enhanced Error Handling and Performance
Version: 2.0 - Optimized Edition
"""

import os
import logging
import json
import time
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from functools import wraps, lru_cache
from typing import List, Dict, Any, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor
import threading

from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS

# Import CGPA calculator
from cgpa_calculator import JNTUKCGPACalculator, update_student_with_correct_cgpa, calculate_cgpa_for_multiple_semesters

# Initialize Firebase
import firebase_admin
from firebase_admin import credentials, firestore, storage
from google.cloud.exceptions import GoogleCloudError

# -----------------------------------------------------------------------------
# Enhanced Logging Setup with Performance Monitoring
# -----------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('tnp_system.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)

# Performance monitoring
performance_metrics = {
    'requests_count': 0,
    'avg_response_time': 0,
    'cache_hits': 0,
    'cache_misses': 0,
    'firebase_queries': 0,
    'errors_count': 0
}

# -----------------------------------------------------------------------------
# Enhanced Performance Monitoring Decorator
# -----------------------------------------------------------------------------
def monitor_performance(func):
    """Decorator to monitor function performance and error rates"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            performance_metrics['requests_count'] += 1
            
            # Calculate average response time
            response_time = time.time() - start_time
            current_avg = performance_metrics['avg_response_time']
            count = performance_metrics['requests_count']
            performance_metrics['avg_response_time'] = (current_avg * (count - 1) + response_time) / count
            
            if response_time > 2.0:  # Log slow requests
                logger.warning(f"Slow request: {func.__name__} took {response_time:.2f}s")
            
            return result
        except Exception as e:
            performance_metrics['errors_count'] += 1
            logger.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
            raise
    return wrapper

# -----------------------------------------------------------------------------
# Enhanced Firebase Setup with Connection Pooling and Retry Logic
# -----------------------------------------------------------------------------
class OptimizedFirebaseManager:
    """Enhanced Firebase manager with connection pooling and retry logic"""
    
    def __init__(self):
        self.db = None
        self.bucket = None
        self.is_available = False
        self.connection_pool = ThreadPoolExecutor(max_workers=10)
        self.retry_attempts = 3
        self.retry_delay = 1.0
        self.last_health_check = None
        self.health_check_interval = 300  # 5 minutes
        
        self._initialize_firebase()
    
    def _initialize_firebase(self):
        """Initialize Firebase with enhanced error handling"""
        try:
            if not firebase_admin._apps:
                if os.path.exists('serviceAccount.json'):
                    cred = credentials.Certificate('serviceAccount.json')
                    firebase_admin.initialize_app(cred, {
                        'storageBucket': 'plant-ec218.firebasestorage.app'
                    })
                    logger.info("🔥 Firebase initialized successfully")
                else:
                    logger.error("❌ serviceAccount.json not found")
                    return
            
            self.db = firestore.client()
            self.bucket = storage.bucket()
            self.is_available = True
            self.last_health_check = time.time()
            
        except Exception as e:
            logger.error(f"❌ Firebase initialization failed: {e}")
            self.is_available = False
    
    def health_check(self) -> bool:
        """Check Firebase connection health"""
        current_time = time.time()
        if (self.last_health_check and 
            current_time - self.last_health_check < self.health_check_interval):
            return self.is_available
        
        try:
            if self.db:
                # Simple query to test connection
                self.db.collection('health_check').limit(1).get()
                self.is_available = True
                self.last_health_check = current_time
                return True
        except Exception as e:
            logger.warning(f"Firebase health check failed: {e}")
            self.is_available = False
            return False
        
        return False
    
    def retry_on_failure(self, operation, *args, **kwargs):
        """Retry Firebase operations with exponential backoff"""
        for attempt in range(self.retry_attempts):
            try:
                return operation(*args, **kwargs)
            except GoogleCloudError as e:
                if attempt == self.retry_attempts - 1:
                    raise e
                
                wait_time = self.retry_delay * (2 ** attempt)
                logger.warning(f"Firebase operation failed (attempt {attempt + 1}), retrying in {wait_time}s: {e}")
                time.sleep(wait_time)
        
        raise Exception("Max retry attempts reached")

# Initialize Firebase manager
firebase_manager = OptimizedFirebaseManager()

# -----------------------------------------------------------------------------
# Enhanced Caching System
# -----------------------------------------------------------------------------
class IntelligentCache:
    """Intelligent caching system with TTL and memory management"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 300):
        self.cache = {}
        self.access_times = {}
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.lock = threading.RLock()
    
    def _cleanup_expired(self):
        """Remove expired cache entries"""
        current_time = time.time()
        with self.lock:
            expired_keys = [
                key for key, (_, timestamp, ttl) in self.cache.items()
                if current_time - timestamp > ttl
            ]
            for key in expired_keys:
                del self.cache[key]
                self.access_times.pop(key, None)
    
    def _evict_lru(self):
        """Evict least recently used items if cache is full"""
        with self.lock:
            if len(self.cache) >= self.max_size:
                # Sort by access time and remove oldest
                lru_key = min(self.access_times.items(), key=lambda x: x[1])[0]
                del self.cache[lru_key]
                del self.access_times[lru_key]
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache"""
        self._cleanup_expired()
        
        with self.lock:
            if key in self.cache:
                data, timestamp, ttl = self.cache[key]
                if time.time() - timestamp <= ttl:
                    self.access_times[key] = time.time()
                    performance_metrics['cache_hits'] += 1
                    return data
                else:
                    del self.cache[key]
                    self.access_times.pop(key, None)
        
        performance_metrics['cache_misses'] += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set item in cache"""
        if ttl is None:
            ttl = self.default_ttl
        
        self._evict_lru()
        
        with self.lock:
            self.cache[key] = (value, time.time(), ttl)
            self.access_times[key] = time.time()
    
    def clear(self) -> None:
        """Clear all cache"""
        with self.lock:
            self.cache.clear()
            self.access_times.clear()

# Initialize cache
cache = IntelligentCache(max_size=500, default_ttl=300)  # 5 minutes TTL

# -----------------------------------------------------------------------------
# Enhanced Flask App Configuration
# -----------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
app.config.update(
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
    JSON_SORT_KEYS=False,
    JSONIFY_PRETTYPRINT_REGULAR=False
)

CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000", "http://127.0.0.1:5000"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# -----------------------------------------------------------------------------
# Enhanced Data Access Layer with Optimized Queries
# -----------------------------------------------------------------------------
class OptimizedDataAccess:
    """Optimized data access layer with caching and batch operations"""
    
    def __init__(self, firebase_manager: OptimizedFirebaseManager, cache: IntelligentCache):
        self.firebase = firebase_manager
        self.cache = cache
        self.cgpa_calculator = JNTUKCGPACalculator()
    
    @monitor_performance
    def get_students_optimized(self, 
                             filters: Dict[str, Any] = None,
                             use_cache: bool = True,
                             batch_size: int = 100) -> List[Dict[str, Any]]:
        """Get students with optimized caching and batch processing"""
        
        if filters is None:
            filters = {}
        
        # Create cache key
        cache_key = f"students_{hash(json.dumps(filters, sort_keys=True))}"
        
        # Try cache first
        if use_cache:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                logger.info(f"📋 Cache hit for students query: {len(cached_result)} records")
                return cached_result
        
        students = []
        
        # Try Firebase first
        if self.firebase.health_check():
            try:
                students = self._fetch_from_firebase_optimized(filters, batch_size)
                performance_metrics['firebase_queries'] += 1
                logger.info(f"🔥 Firebase query successful: {len(students)} records")
            except Exception as e:
                logger.error(f"Firebase query failed: {e}")
                students = self._fetch_from_local_files()
        else:
            logger.warning("Firebase unavailable, using local files")
            students = self._fetch_from_local_files()
        
        # Process and enhance student data
        processed_students = self._process_students_batch(students)
        
        # Cache the result
        if use_cache and processed_students:
            self.cache.set(cache_key, processed_students, ttl=180)  # 3 minutes for dynamic data
        
        return processed_students
    
    def _fetch_from_firebase_optimized(self, filters: Dict[str, Any], batch_size: int) -> List[Dict[str, Any]]:
        """Optimized Firebase fetching with batch processing"""
        students = []
        
        try:
            query = self.firebase.db.collection('student_results')
            
            # Apply filters efficiently
            if filters.get('branch'):
                query = query.where('format', '==', filters['branch'])
            
            if filters.get('year'):
                query = query.where('year', '==', filters['year'])
            
            if filters.get('regulation'):
                query = query.where('regulation', '==', filters['regulation'])
            
            # Batch processing for large datasets
            docs = query.stream()
            batch_count = 0
            
            for doc in docs:
                try:
                    student_data = doc.to_dict()
                    if student_data:
                        student_data['_id'] = doc.id
                        students.append(student_data)
                        
                        batch_count += 1
                        if batch_count % batch_size == 0:
                            logger.info(f"📥 Processed {batch_count} students from Firebase")
                
                except Exception as e:
                    logger.warning(f"Error processing document {doc.id}: {e}")
                    continue
            
            logger.info(f"🎯 Firebase fetch completed: {len(students)} students")
            
        except Exception as e:
            logger.error(f"Firebase fetch error: {e}")
            raise
        
        return students
    
    def _fetch_from_local_files(self) -> List[Dict[str, Any]]:
        """Optimized local file fetching with caching"""
        cache_key = "local_students_all"
        cached_result = self.cache.get(cache_key)
        
        if cached_result is not None:
            logger.info(f"📁 Using cached local data: {len(cached_result)} records")
            return cached_result
        
        students = []
        data_dir = Path('data')
        
        if not data_dir.exists():
            logger.warning("📁 Data directory not found")
            return []
        
        json_files = list(data_dir.glob('*.json'))
        logger.info(f"📁 Found {len(json_files)} JSON files to process")
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    file_students = data.get('students', [])
                    for student in file_students:
                        if self._is_valid_student_record(student):
                            student['_source_file'] = json_file.name
                            students.append(student)
                    
                    logger.info(f"📄 Loaded {len(file_students)} students from {json_file.name}")
            
            except Exception as e:
                logger.error(f"Error reading {json_file}: {e}")
                continue
        
        # Cache local data for 10 minutes
        if students:
            self.cache.set(cache_key, students, ttl=600)
        
        logger.info(f"📁 Total local students loaded: {len(students)}")
        return students
    
    def _is_valid_student_record(self, student: Dict[str, Any]) -> bool:
        """Validate student record completeness"""
        required_fields = ['student_id']
        return all(field in student and student[field] for field in required_fields)
    
    def _process_students_batch(self, students: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process students in batches for better performance"""
        if not students:
            return []
        
        processed = []
        batch_size = 50
        
        for i in range(0, len(students), batch_size):
            batch = students[i:i + batch_size]
            batch_processed = []
            
            for student in batch:
                try:
                    enhanced_student = self._enhance_student_data(student)
                    if enhanced_student:
                        batch_processed.append(enhanced_student)
                except Exception as e:
                    logger.warning(f"Error processing student {student.get('student_id', 'unknown')}: {e}")
                    continue
            
            processed.extend(batch_processed)
            
            if (i // batch_size + 1) % 10 == 0:  # Log every 10 batches
                logger.info(f"🔄 Processed {len(processed)} students so far...")
        
        logger.info(f"✅ Total students processed: {len(processed)}")
        return processed
    
    def _enhance_student_data(self, student: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance student data with calculated fields and validation"""
        try:
            # Copy student data
            enhanced = student.copy()
            
            # Ensure required fields
            enhanced['student_id'] = enhanced.get('student_id') or enhanced.get('register_number', 'N/A')
            enhanced['year'] = enhanced.get('year', 'Unknown')
            enhanced['semester'] = enhanced.get('semester', 'N/A')
            enhanced['branch'] = enhanced.get('format', '') or enhanced.get('branch', 'Unknown')
            
            # Calculate CGPA with error handling
            subjects = (enhanced.get('subjects', []) or 
                       enhanced.get('subjectGrades', []) or 
                       enhanced.get('subject_grades', []) or [])
            
            if subjects:
                try:
                    # Detect regulation
                    student_id = enhanced['student_id']
                    regulation = "R23" if student_id and len(student_id) >= 2 and student_id[:2] in ['23', '24'] else "R20"
                    enhanced['regulation'] = regulation
                    
                    # Calculate CGPA
                    calculated_cgpa = self.cgpa_calculator.calculate_sgpa(subjects, regulation)
                    if calculated_cgpa and calculated_cgpa > 0:
                        enhanced['sgpa'] = round(float(calculated_cgpa), 2)
                        enhanced['cgpa'] = round(float(calculated_cgpa), 2)
                    else:
                        # Fallback to stored values
                        stored_cgpa = (enhanced.get('sgpa', 0) or enhanced.get('cgpa', 0) or 0)
                        enhanced['sgpa'] = float(stored_cgpa) if stored_cgpa else 0.0
                        enhanced['cgpa'] = enhanced['sgpa']
                
                except Exception as e:
                    logger.warning(f"CGPA calculation failed for {enhanced['student_id']}: {e}")
                    enhanced['sgpa'] = 0.0
                    enhanced['cgpa'] = 0.0
            else:
                enhanced['sgpa'] = 0.0
                enhanced['cgpa'] = 0.0
            
            # Calculate backlogs
            enhanced['backlogs'] = self._count_backlogs(subjects)
            
            # Determine eligibility
            cgpa = enhanced['cgpa']
            backlogs = enhanced['backlogs']
            
            if cgpa >= 6.0 and backlogs <= 5:
                enhanced['eligible'] = True
                enhanced['eligibility'] = 'Eligible'
            elif cgpa == 0.0:
                enhanced['eligible'] = False
                enhanced['eligibility'] = 'CGPA Not Available'
            else:
                enhanced['eligible'] = False
                enhanced['eligibility'] = 'Not Eligible'
            
            # Training assessment
            if cgpa >= 7.0 and backlogs <= 2:
                enhanced['training_need'] = 'Optional'
                enhanced['needs_training'] = False
            elif cgpa == 0.0:
                enhanced['training_need'] = 'Assessment Required'
                enhanced['needs_training'] = True
            else:
                enhanced['training_need'] = 'Required'
                enhanced['needs_training'] = True
            
            return enhanced
            
        except Exception as e:
            logger.error(f"Error enhancing student data: {e}")
            return student  # Return original on error
    
    def _count_backlogs(self, subjects: List[Dict[str, Any]]) -> int:
        """Count backlogs with enhanced logic"""
        if not subjects:
            return 0
        
        failed_grades = {'F', 'ABSENT', 'MP', 'W'}
        backlogs = 0
        
        for subject in subjects:
            try:
                grade = subject.get('grade', '').upper().strip()
                if grade in failed_grades:
                    backlogs += 1
            except Exception:
                continue
        
        return backlogs

# Initialize optimized data access
data_access = OptimizedDataAccess(firebase_manager, cache)

# -----------------------------------------------------------------------------
# Enhanced Authentication with Rate Limiting
# -----------------------------------------------------------------------------
class AuthenticationManager:
    """Enhanced authentication with rate limiting and security"""
    
    def __init__(self):
        self.login_attempts = {}
        self.max_attempts = 5
        self.lockout_duration = 300  # 5 minutes
        
        # Valid credentials
        self.valid_credentials = {
            'admin@scrreddy.edu.in': 'admin123456',
            'tnp@scrreddy.edu.in': 'tnp123456',
            'placement@scrreddy.edu.in': 'placement123'
        }
    
    def is_rate_limited(self, email: str) -> bool:
        """Check if user is rate limited"""
        if email not in self.login_attempts:
            return False
        
        attempts = self.login_attempts[email]
        if attempts['count'] >= self.max_attempts:
            if time.time() - attempts['last_attempt'] < self.lockout_duration:
                return True
            else:
                # Reset after lockout period
                del self.login_attempts[email]
                return False
        
        return False
    
    def record_login_attempt(self, email: str, success: bool) -> None:
        """Record login attempt"""
        current_time = time.time()
        
        if email not in self.login_attempts:
            self.login_attempts[email] = {'count': 0, 'last_attempt': current_time}
        
        if success:
            # Remove from attempts on successful login
            if email in self.login_attempts:
                del self.login_attempts[email]
        else:
            # Increment failed attempts
            self.login_attempts[email]['count'] += 1
            self.login_attempts[email]['last_attempt'] = current_time
    
    def authenticate(self, email: str, password: str) -> bool:
        """Authenticate user with enhanced security"""
        if self.is_rate_limited(email):
            logger.warning(f"Rate limited login attempt for {email}")
            return False
        
        is_valid = (email in self.valid_credentials and 
                   self.valid_credentials[email] == password)
        
        self.record_login_attempt(email, is_valid)
        
        if is_valid:
            logger.info(f"✅ Successful login for {email}")
        else:
            logger.warning(f"❌ Failed login attempt for {email}")
        
        return is_valid

# Initialize authentication manager
auth_manager = AuthenticationManager()

# -----------------------------------------------------------------------------
# Enhanced API Routes with Optimization
# -----------------------------------------------------------------------------

@app.route('/')
@monitor_performance
def root():
    """Root route with session handling"""
    if 'user_token' in session:
        return redirect(url_for('training_placement'))
    return redirect(url_for('admin_login'))

@app.route('/admin')
@monitor_performance
def admin_login():
    """Enhanced admin login page"""
    if 'user_token' in session:
        return redirect(url_for('training_placement'))
    return render_template('login.html')

@app.route('/api/auth/login', methods=['POST'])
@monitor_performance
def enhanced_login():
    """Enhanced login with rate limiting and security"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'Invalid request data'}), 400
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Check rate limiting
        if auth_manager.is_rate_limited(email):
            return jsonify({
                'error': 'Too many failed attempts. Please try again in 5 minutes.'
            }), 429
        
        # Authenticate
        if auth_manager.authenticate(email, password):
            session['user_token'] = f"auth_{int(time.time())}"
            session['user_email'] = email
            session['login_time'] = datetime.now().isoformat()
            session.permanent = True
            
            logger.info(f"✅ User authenticated: {email}")
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'redirect': '/training-placement'
            })
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/logout')
@monitor_performance
def logout():
    """Enhanced logout with session cleanup"""
    user_email = session.get('user_email', 'unknown')
    session.clear()
    logger.info(f"✅ User logged out: {user_email}")
    return redirect(url_for('admin_login'))

# -----------------------------------------------------------------------------
# Enhanced TNP Routes with Optimization
# -----------------------------------------------------------------------------

@app.route('/training-placement')
@monitor_performance
def training_placement():
    """Enhanced TNP dashboard"""
    if 'user_token' not in session:
        return redirect(url_for('admin_login'))
    
    return render_template('training_placement.html', 
                         user_email=session.get('user_email', ''),
                         performance_metrics=performance_metrics)

@app.route('/api/placement/students-analysis', methods=['GET'])
@monitor_performance
def optimized_placement_analysis():
    """Optimized placement analysis with advanced filtering and caching"""
    if 'user_token' not in session:
        return jsonify({'error': 'Authentication required'}), 401
    
    try:
        start_time = time.time()
        
        # Parse filter parameters with validation
        filters = {}
        try:
            if request.args.get('min_cgpa'):
                filters['min_cgpa'] = max(0.0, min(10.0, float(request.args.get('min_cgpa'))))
            
            if request.args.get('max_backlogs'):
                filters['max_backlogs'] = max(0, min(20, int(request.args.get('max_backlogs'))))
            
            if request.args.get('branch'):
                filters['branch'] = request.args.get('branch').strip()
            
            if request.args.get('year'):
                filters['year'] = request.args.get('year').strip()
            
            filters['eligibility'] = request.args.get('eligibility', '').strip()
            
            # Range filtering
            if request.args.get('start_register'):
                filters['start_register'] = request.args.get('start_register').strip().upper()
            
            if request.args.get('end_register'):
                filters['end_register'] = request.args.get('end_register').strip().upper()
                
        except (ValueError, TypeError) as e:
            logger.warning(f"Invalid filter parameters: {e}")
            return jsonify({'error': 'Invalid filter parameters'}), 400
        
        logger.info(f"🎯 TNP Analysis with filters: {filters}")
        
        # Get students with caching
        students = data_access.get_students_optimized(filters, use_cache=True)
        
        if not students:
            return jsonify({
                'students': [],
                'statistics': {
                    'total_students': 0,
                    'eligible_students': 0,
                    'eligibility_percentage': 0,
                    'average_cgpa': 0,
                    'needs_training': 0
                },
                'filters_applied': filters,
                'performance': {
                    'response_time': round(time.time() - start_time, 3),
                    'cache_hit': False,
                    'data_source': 'none'
                }
            })
        
        # Apply advanced filtering
        filtered_students = []
        
        for student in students:
            try:
                # CGPA filter
                if 'min_cgpa' in filters and student.get('cgpa', 0) < filters['min_cgpa']:
                    continue
                
                # Backlogs filter
                if 'max_backlogs' in filters and student.get('backlogs', 0) > filters['max_backlogs']:
                    continue
                
                # Branch filter
                if 'branch' in filters and filters['branch']:
                    student_branch = student.get('branch', '').upper()
                    if filters['branch'].upper() not in student_branch:
                        continue
                
                # Year filter
                if 'year' in filters and filters['year']:
                    if filters['year'] not in student.get('year', ''):
                        continue
                
                # Eligibility filter
                if filters.get('eligibility') == 'eligible' and not student.get('eligible', False):
                    continue
                elif filters.get('eligibility') == 'not-eligible' and student.get('eligible', False):
                    continue
                
                # Range filter
                if 'start_register' in filters and 'end_register' in filters:
                    student_id = student.get('student_id', '')
                    if not (filters['start_register'] <= student_id <= filters['end_register']):
                        continue
                
                filtered_students.append(student)
                
            except Exception as e:
                logger.warning(f"Error filtering student {student.get('student_id', 'unknown')}: {e}")
                continue
        
        # Calculate statistics
        total_students = len(filtered_students)
        eligible_students = sum(1 for s in filtered_students if s.get('eligible', False))
        needs_training = sum(1 for s in filtered_students if s.get('needs_training', False))
        
        # Calculate average CGPA
        valid_cgpas = [s.get('cgpa', 0) for s in filtered_students if s.get('cgpa', 0) > 0]
        average_cgpa = round(sum(valid_cgpas) / len(valid_cgpas), 2) if valid_cgpas else 0
        
        eligibility_percentage = round((eligible_students / total_students) * 100, 1) if total_students > 0 else 0
        
        response_time = time.time() - start_time
        
        logger.info(f"✅ TNP Analysis completed: {total_students} students, {response_time:.3f}s")
        
        return jsonify({
            'students': filtered_students[:1000],  # Limit for performance
            'statistics': {
                'total_students': total_students,
                'eligible_students': eligible_students,
                'eligibility_percentage': eligibility_percentage,
                'average_cgpa': average_cgpa,
                'needs_training': needs_training,
                'training_percentage': round((needs_training / total_students) * 100, 1) if total_students > 0 else 0
            },
            'filters_applied': filters,
            'performance': {
                'response_time': round(response_time, 3),
                'total_records_processed': len(students),
                'records_returned': len(filtered_students[:1000]),
                'cache_efficiency': round((performance_metrics['cache_hits'] / 
                                         (performance_metrics['cache_hits'] + performance_metrics['cache_misses'])) * 100, 1)
            }
        })
    
    except Exception as e:
        logger.error(f"Error in placement analysis: {e}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@app.route('/api/tnp/statistics', methods=['GET'])
@monitor_performance
def enhanced_tnp_statistics():
    """Enhanced TNP statistics with caching and performance optimization"""
    if 'user_token' not in session:
        return jsonify({'error': 'Authentication required'}), 401
    
    try:
        # Check cache first
        cache_key = "tnp_statistics_summary"
        cached_stats = cache.get(cache_key)
        
        if cached_stats:
            logger.info("📊 Using cached TNP statistics")
            return jsonify(cached_stats)
        
        start_time = time.time()
        
        # Get all students
        students = data_access.get_students_optimized(use_cache=True)
        
        if not students:
            return jsonify({
                'statistics': {
                    'total_students': 0,
                    'eligible_students': 0,
                    'eligibility_percentage': 0,
                    'regulation_distribution': {},
                    'branch_distribution': {},
                    'cgpa_ranges': {},
                    'average_cgpa': 0,
                    'year_distribution': {},
                    'training_statistics': {}
                },
                'performance': {
                    'response_time': round(time.time() - start_time, 3),
                    'data_source': 'empty'
                }
            })
        
        # Calculate comprehensive statistics
        total_students = len(students)
        eligible_students = sum(1 for s in students if s.get('eligible', False))
        needs_training = sum(1 for s in students if s.get('needs_training', False))
        
        # Distributions
        regulation_dist = {}
        branch_dist = {}
        year_dist = {}
        cgpa_ranges = {'0.0-6.0': 0, '6.0-7.0': 0, '7.0-8.0': 0, '8.0-9.0': 0, '9.0-10.0': 0}
        
        valid_cgpas = []
        
        for student in students:
            # Regulation distribution
            regulation = student.get('regulation', 'Unknown')
            regulation_dist[regulation] = regulation_dist.get(regulation, 0) + 1
            
            # Branch distribution
            branch = student.get('branch', 'Unknown')
            branch_dist[branch] = branch_dist.get(branch, 0) + 1
            
            # Year distribution
            year = student.get('year', 'Unknown')
            year_dist[year] = year_dist.get(year, 0) + 1
            
            # CGPA ranges
            cgpa = student.get('cgpa', 0)
            if cgpa > 0:
                valid_cgpas.append(cgpa)
                
                if cgpa < 6.0:
                    cgpa_ranges['0.0-6.0'] += 1
                elif cgpa < 7.0:
                    cgpa_ranges['6.0-7.0'] += 1
                elif cgpa < 8.0:
                    cgpa_ranges['7.0-8.0'] += 1
                elif cgpa < 9.0:
                    cgpa_ranges['8.0-9.0'] += 1
                else:
                    cgpa_ranges['9.0-10.0'] += 1
        
        # Calculate averages
        average_cgpa = round(sum(valid_cgpas) / len(valid_cgpas), 2) if valid_cgpas else 0
        eligibility_percentage = round((eligible_students / total_students) * 100, 1) if total_students > 0 else 0
        
        # Training statistics
        training_stats = {
            'needs_training': needs_training,
            'training_percentage': round((needs_training / total_students) * 100, 1) if total_students > 0 else 0,
            'training_optional': sum(1 for s in students if s.get('training_need') == 'Optional'),
            'training_required': sum(1 for s in students if s.get('training_need') == 'Required'),
            'assessment_required': sum(1 for s in students if s.get('training_need') == 'Assessment Required')
        }
        
        response_data = {
            'statistics': {
                'total_students': total_students,
                'eligible_students': eligible_students,
                'eligibility_percentage': eligibility_percentage,
                'regulation_distribution': regulation_dist,
                'branch_distribution': branch_dist,
                'year_distribution': year_dist,
                'cgpa_ranges': cgpa_ranges,
                'average_cgpa': average_cgpa,
                'training_statistics': training_stats
            },
            'performance': {
                'response_time': round(time.time() - start_time, 3),
                'cache_hit': False,
                'total_records': total_students
            }
        }
        
        # Cache for 5 minutes
        cache.set(cache_key, response_data, ttl=300)
        
        logger.info(f"📊 TNP statistics calculated: {total_students} students")
        
        return jsonify(response_data)
    
    except Exception as e:
        logger.error(f"Error calculating TNP statistics: {e}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/system/performance', methods=['GET'])
@monitor_performance
def system_performance():
    """System performance monitoring endpoint"""
    if 'user_token' not in session:
        return jsonify({'error': 'Authentication required'}), 401
    
    try:
        # Additional performance metrics
        cache_efficiency = 0
        if performance_metrics['cache_hits'] + performance_metrics['cache_misses'] > 0:
            cache_efficiency = round(
                (performance_metrics['cache_hits'] / 
                 (performance_metrics['cache_hits'] + performance_metrics['cache_misses'])) * 100, 1
            )
        
        return jsonify({
            'performance_metrics': performance_metrics,
            'cache_efficiency_percentage': cache_efficiency,
            'firebase_health': firebase_manager.health_check(),
            'cache_size': len(cache.cache),
            'uptime_seconds': time.time() - app.start_time if hasattr(app, 'start_time') else 0,
            'system_status': 'healthy'
        })
    
    except Exception as e:
        logger.error(f"Error getting performance metrics: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/cache/clear', methods=['POST'])
@monitor_performance
def clear_cache():
    """Clear system cache - Admin only"""
    if 'user_token' not in session:
        return jsonify({'error': 'Authentication required'}), 401
    
    try:
        cache.clear()
        logger.info("🗑️ System cache cleared")
        return jsonify({'message': 'Cache cleared successfully'})
    
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# -----------------------------------------------------------------------------
# Enhanced Error Handlers
# -----------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    """Enhanced 404 handler"""
    logger.warning(f"404 error: {request.url}")
    return jsonify({'error': 'Resource not found', 'path': request.path}), 404

@app.errorhandler(500)
def internal_error(e):
    """Enhanced 500 handler"""
    logger.error(f"500 error: {str(e)}", exc_info=True)
    performance_metrics['errors_count'] += 1
    return jsonify({'error': 'Internal server error', 'message': 'Please try again later'}), 500

@app.errorhandler(429)
def rate_limit_handler(e):
    """Rate limit handler"""
    logger.warning(f"Rate limit exceeded: {request.remote_addr}")
    return jsonify({'error': 'Rate limit exceeded', 'message': 'Too many requests'}), 429

# -----------------------------------------------------------------------------
# Health Check and Monitoring
# -----------------------------------------------------------------------------

@app.route('/api/health', methods=['GET'])
def enhanced_health_check():
    """Enhanced health check with system status"""
    try:
        health_status = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '2.0-optimized',
            'components': {
                'firebase': firebase_manager.health_check(),
                'cache': len(cache.cache) < cache.max_size,
                'data_access': True
            },
            'performance': {
                'total_requests': performance_metrics['requests_count'],
                'avg_response_time': round(performance_metrics['avg_response_time'], 3),
                'error_rate': round((performance_metrics['errors_count'] / 
                                   max(performance_metrics['requests_count'], 1)) * 100, 2),
                'cache_hit_rate': round((performance_metrics['cache_hits'] / 
                                       max(performance_metrics['cache_hits'] + performance_metrics['cache_misses'], 1)) * 100, 1)
            }
        }
        
        # Determine overall health
        unhealthy_components = [k for k, v in health_status['components'].items() if not v]
        if unhealthy_components:
            health_status['status'] = 'degraded'
            health_status['issues'] = unhealthy_components
        
        status_code = 200 if health_status['status'] == 'healthy' else 503
        return jsonify(health_status), status_code
    
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 503

# -----------------------------------------------------------------------------
# Application Startup
# -----------------------------------------------------------------------------

def initialize_app():
    """Initialize application with startup tasks"""
    app.start_time = time.time()
    logger.info("🚀 Starting Optimized TNP System v2.0")
    
    # Warm up cache with basic data
    try:
        logger.info("🔥 Warming up system cache...")
        data_access.get_students_optimized(use_cache=False)
        logger.info("✅ Cache warmed up successfully")
    except Exception as e:
        logger.warning(f"Cache warmup failed: {e}")
    
    logger.info("✅ TNP System initialization complete")

if __name__ == '__main__':
    initialize_app()
    
    # Development server
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=False,  # Disabled for performance
        threaded=True
    )
