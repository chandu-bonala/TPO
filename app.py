import os
import sys
import secrets
import logging
import traceback
import json
import time
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory, render_template, session, redirect, url_for
from flask_cors import CORS
from werkzeug.utils import secure_filename

# -----------------------------------------------------------------------------
# Logging setup
# -----------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------------
# Setup Python Magic for file type checking
# -----------------------------------------------------------------------------
import magic  # Make sure you have python-magic-bin installed (on Windows)

# -----------------------------------------------------------------------------
# Optimized Firebase setup
# -----------------------------------------------------------------------------
try:
    from firebase_config import (
        get_firebase_client, 
        initialize_firebase, 
        FRONTEND_FIREBASE_CONFIG,
        performance_monitor
    )
    
    # Initialize optimized Firebase client
    FIREBASE_AVAILABLE = initialize_firebase()
    if FIREBASE_AVAILABLE:
        firebase_client = get_firebase_client()
        db = firebase_client.db
        bucket = firebase_client.bucket
        logger.info("High-performance Firebase client initialized successfully")
    else:
        db = None
        bucket = None
        logger.warning("Firebase client initialization failed")
        
except ImportError as e:
    logger.error(f"Failed to import Firebase configuration: {e}")
    FIREBASE_AVAILABLE = False
    db = None
    bucket = None
    firebase_client = None

# Import Blueprints (after Firebase initialization)
from notices import notices

# Import your PDF parsers here (you must define these yourself)
from parser.parser_jntuk import parse_jntuk_pdf
from parser.parser_autonomous import parse_autonomous_pdf

# Import batch processing
from batch_pdf_processor import process_single_pdf

# -----------------------------------------------------------------------------
# TNP CGPA Calculation Logic
# -----------------------------------------------------------------------------

# Grade to point mapping for JNTUK (R20 and R23 regulations)
GRADE_POINTS = {
    'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6,
    'C+': 5, 'C': 4, 'D': 3, 'F': 0, 'MP': 0, 'ABSENT': 0, 'W': 0,
    'O': 10  # For R20 regulation
}

def calculate_student_cgpa_consolidated(student_data):
    """Calculate CGPA for a student based on their subject grades across ALL semesters"""
    try:
        student_id = student_data.get('student_id', 'unknown')
        subject_grades = student_data.get('subjectGrades', [])
        if not subject_grades:
            return 0.0, 0
        
        total_points = 0
        total_credits = 0
        backlogs = 0
        
        # Group subjects by code to handle duplicates (pick best grade)
        subject_best_grades = {}
        
        for subject in subject_grades:
            subject_code = subject.get('code', '')
            grade = subject.get('grade', 'F')
            credits = float(subject.get('credits', 3.0))  # Default 3 credits
            
            # Get grade points
            grade_points = GRADE_POINTS.get(grade.upper(), 0)
            
            # Track best grade for duplicate subjects
            if subject_code not in subject_best_grades:
                subject_best_grades[subject_code] = {
                    'grade': grade,
                    'grade_points': grade_points,
                    'credits': credits
                }
            else:
                # Keep the better grade
                if grade_points > subject_best_grades[subject_code]['grade_points']:
                    subject_best_grades[subject_code] = {
                        'grade': grade,
                        'grade_points': grade_points,
                        'credits': credits
                    }
        
        # Calculate CGPA and count backlogs from best grades only
        for subject_code, subject_info in subject_best_grades.items():
            grade_points = subject_info['grade_points']
            credits = subject_info['credits']
            
            total_points += grade_points * credits
            total_credits += credits
            
            # Count backlogs (F, MP, ABSENT, W grades)
            if grade_points == 0:
                backlogs += 1
        
        # Calculate CGPA
        cgpa = round(total_points / total_credits, 2) if total_credits > 0 else 0.0
        
        return cgpa, backlogs
        
    except Exception as e:
        logger.error(f"Error calculating CGPA for student {student_data.get('student_id', 'unknown')}: {e}")
        return 0.0, 0

def detect_regulation(student_id):
    """Detect regulation based on student ID"""
    try:
        if len(student_id) >= 2:
            year_prefix = student_id[:2]
            if year_prefix >= '23':
                return 'R23'
            elif year_prefix >= '20':
                return 'R20'
            elif year_prefix >= '17':
                return 'R17'
            else:
                return 'R16'
    except:
        pass
    return 'R20'  # Default

# -----------------------------------------------------------------------------
# High-Performance Flask app setup
# -----------------------------------------------------------------------------

# Configure Flask for high performance
app = Flask(__name__)

# Production-ready configuration
app.config.update(
    SECRET_KEY=os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production'),
    
    # Performance optimizations
    SEND_FILE_MAX_AGE_DEFAULT=31536000,  # 1 year cache for static files
    MAX_CONTENT_LENGTH=50 * 1024 * 1024,  # 50MB max file upload
    
    # Session configuration
    SESSION_COOKIE_SECURE=False,  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    PERMANENT_SESSION_LIFETIME=3600,  # 1 hour
    
    # JSON configuration
    JSON_SORT_KEYS=False,
    JSONIFY_PRETTYPRINT_REGULAR=False,
    
    # Database connection pooling
    SQLALCHEMY_ENGINE_OPTIONS={
        'pool_pre_ping': True,
        'pool_recycle': 300,
        'pool_size': 10,
        'max_overflow': 20
    } if 'SQLALCHEMY_DATABASE_URI' in os.environ else {}
)
CORS(app)

# Only login/auth and TNP routes remain

# Optimized Firebase configuration for frontend
try:
    from firebase_config import FRONTEND_FIREBASE_CONFIG
    FIREBASE_CONFIG = FRONTEND_FIREBASE_CONFIG
except ImportError:
    # Fallback configuration
    FIREBASE_CONFIG = {
        "apiKey": "AIzaSyBYY_k5TK-OaQnkc82w-lxJ54bJGqcWZI4",
        "authDomain": "plant-ec218.firebaseapp.com", 
        "projectId": "plant-ec218",
        "storageBucket": "plant-ec218.appspot.com",
        "messagingSenderId": "451074734549",
        "appId": "1:451074734549:web:abc123def456"
    }

@app.route('/')
def root():
    # Always redirect to login if not authenticated, else to TNP
    if 'user_token' not in session:
        return redirect(url_for('admin_login'))
    return redirect(url_for('training_placement'))

@app.route('/admin')
def admin_login():
    try:
        force_login = request.args.get('force') == 'true'
        if 'user_token' in session and not force_login:
            return redirect(url_for('training_placement'))
        return render_template('login.html', firebase_config=FIREBASE_CONFIG)
    except Exception as e:
        logger.error(f"Error rendering login page: {e}")
        return jsonify({"error": "Failed to load login page"}), 500

@app.route('/api/auth/login', methods=['POST'])
def simple_login():
    """Simple login for testing without Firebase"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        # Simple demo credentials
        if email == "admin@scrreddy.edu.in" and password == "admin123456":
            session['user_token'] = "demo_token_" + email
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500

@app.route('/api/auth/verify', methods=['POST'])
def verify_auth():
    """Verify Firebase token and create session"""
    try:
        data = request.get_json()
        id_token = data.get('idToken')
        
        if not id_token:
            return jsonify({'error': 'No token provided'}), 400
        
        # In a real app, verify the Firebase token here
        # For demo purposes, we'll just store it in session
        session['user_token'] = id_token
        
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Auth verification error: {e}")
        return jsonify({'error': 'Authentication failed'}), 401


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
def admin_dashboard():
    try:
        # Check if user is authenticated
        if 'user_token' not in session:
            return redirect(url_for('admin_login'))
        return render_template('admin/dashboard.html')
    except Exception as e:
        logger.error(f"Error rendering admin dashboard: {e}")
        return jsonify({"error": "Failed to load admin dashboard"}), 500

@app.route('/upload')
def upload_page():
    try:
        # Check if user is authenticated
        if 'user_token' not in session:
            return redirect(url_for('admin_login'))
        return render_template('upload_new.html')
    except Exception as e:
        logger.error(f"Error rendering upload page: {e}")
        return jsonify({"error": "Failed to load upload page"}), 500


# TNP page (main page after login) - redirect to TNP-only app
@app.route('/training-placement')
def training_placement():
    # Check authentication
    if 'user_token' not in session:
        return redirect(url_for('admin_login'))
    
    # Redirect to the TNP-only app running on port 5001
    return redirect('http://127.0.0.1:5001/training-placement')

# API to get students by register number range with aggregated CGPA
@app.route('/api/tnp/register-range', methods=['GET'])
def tnp_register_range():
    start = request.args.get('start', '').strip().upper()
    end = request.args.get('end', '').strip().upper()
    
    logger.info(f"TNP API called with range: {start} to {end}")
    
    if not start or not end:
        logger.error("Missing start or end register number")
        return jsonify({'error': 'Missing start or end register number'}), 400
    
    try:
        # Collect student records from all JSON files in data/
        data_dir = Path('data')
        logger.info(f"Looking for data files in: {data_dir.absolute()}")
        
        student_records = {}  # student_id -> list of semester records
        file_count = 0
        
        for json_file in data_dir.glob('*.json'):
            file_count += 1
            logger.info(f"Processing file: {json_file}")
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    students_in_file = len(data.get('students', []))
                    logger.info(f"Found {students_in_file} students in {json_file}")
                    
                    for student in data.get('students', []):
                        student_id = student.get('student_id', '').strip().upper()
                        # Check if student ID is in the exact range
                        if start <= student_id <= end:
                            if student_id not in student_records:
                                student_records[student_id] = []
                            student_records[student_id].append(student)
                            logger.info(f"Added student {student_id} to results")
            except Exception as e:
                logger.warning(f"Could not read {json_file}: {e}")
        
        logger.info(f"Processed {file_count} files, found {len(student_records)} students in range")
        
        # If no students found in range, return empty but valid response
        if not student_records:
            logger.warning(f"No students found in range {start} to {end}")
            return jsonify({
                'students': [], 
                'count': 0,
                'range': f"{start} to {end}",
                'message': f'No students found in range {start} to {end}'
            })
        
        # Aggregate data for each student in range
        aggregated_students = []
        
        for student_id, records in student_records.items():
            # Extract branch from student ID
            branch_code = student_id[5:7] if len(student_id) >= 7 else ''
            branch_names = {
                'A1': 'Computer Science', 'A2': 'Electrical', 'A3': 'Mechanical',
                'A4': 'Civil', 'A5': 'Electronics', 'A6': 'Chemical', 'A7': 'IT',
                'A8': 'Biotechnology', 'A9': 'Aeronautical', 'B1': 'ECE', 'B2': 'EEE'
            }
            student_branch = branch_names.get(branch_code, branch_code)
            
            # Calculate overall CGPA from all semesters
            total_credits = 0
            total_grade_points = 0
            backlogs_count = 0
            semesters_completed = len(records)
            
            for record in records:
                sgpa = record.get('sgpa', 0.0)
                subjects = record.get('subjectGrades', [])
                
                semester_credits = 0
                semester_grade_points = 0
                
                for subject in subjects:
                    credits = subject.get('credits', 0.0)
                    grade = subject.get('grade', '')
                    
                    # Count backlogs
                    if grade in ['F', 'ABSENT', 'MALPRACTICE']:
                        backlogs_count += 1
                    
                    # Grade to points mapping
                    grade_points = {
                        'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C': 5, 'D': 4
                    }.get(grade, 0)
                    
                    if credits > 0:
                        semester_credits += credits
                        semester_grade_points += grade_points * credits
                
                # If no subject-wise data, use SGPA
                if semester_credits == 0 and sgpa > 0:
                    semester_credits = 22  # Assume standard credits
                    semester_grade_points = sgpa * semester_credits
                
                total_credits += semester_credits
                total_grade_points += semester_grade_points
            
            # Calculate overall CGPA
            cgpa = round(total_grade_points / total_credits, 2) if total_credits > 0 else 0.0
            
            # Determine eligibility
            is_eligible = cgpa >= 6.0 and backlogs_count <= 5
            needs_training = cgpa < 7.0 or backlogs_count > 2
            
            aggregated_students.append({
                'student_id': student_id,
                'branch': branch_code,
                'branch_name': student_branch,
                'cgpa': cgpa,
                'backlogs': backlogs_count,
                'semesters_completed': semesters_completed,
                'eligible': is_eligible,
                'needs_training': needs_training
            })
        
        # Sort by student ID for consistent ordering
        aggregated_students.sort(key=lambda x: x['student_id'])
        
        return jsonify({
            'students': aggregated_students, 
            'count': len(aggregated_students),
            'range': f"{start} to {end}"
        })
        
    except Exception as e:
        logger.error(f"Error in register range API: {e}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

# API for placement students analysis with CGPA calculation from all semesters
@app.route('/api/placement/students-analysis', methods=['GET'])
def placement_students_analysis():
    try:
        # Get filter parameters
        min_cgpa = request.args.get('min_cgpa', type=float)
        max_backlogs = request.args.get('max_backlogs', type=int)
        branch = request.args.get('branch', '').strip()
        eligibility = request.args.get('eligibility', '').strip()
        
        # Collect all student records from JSON files
        data_dir = Path('data')
        student_records = {}  # student_id -> list of semester records
        
        for json_file in data_dir.glob('*.json'):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for student in data.get('students', []):
                        student_id = student.get('student_id', '')
                        if student_id:
                            if student_id not in student_records:
                                student_records[student_id] = []
                            student_records[student_id].append(student)
            except Exception as e:
                logger.warning(f"Could not read {json_file}: {e}")
        
        # Calculate aggregated data for each student
        analyzed_students = []
        
        for student_id, records in student_records.items():
            # Extract branch from student ID (format: YYB81AXXXX where XX is branch code)
            branch_code = student_id[5:7] if len(student_id) >= 7 else ''
            branch_names = {
                'A1': 'Computer Science', 'A2': 'Electrical', 'A3': 'Mechanical',
                'A4': 'Civil', 'A5': 'Electronics', 'A6': 'Chemical', 'A7': 'IT',
                'A8': 'Biotechnology', 'A9': 'Aeronautical', 'B1': 'ECE', 'B2': 'EEE'
            }
            student_branch = branch_names.get(branch_code, branch_code)
            
            # Apply branch filter
            if branch and branch != branch_code:
                continue
            
            # Calculate overall CGPA from all semesters
            total_credits = 0
            total_grade_points = 0
            backlogs_count = 0
            semesters_completed = len(records)
            
            for record in records:
                sgpa = record.get('sgpa', 0.0)
                subjects = record.get('subjectGrades', [])
                
                # Count credits and grade points for CGPA calculation
                semester_credits = 0
                semester_grade_points = 0
                
                for subject in subjects:
                    credits = subject.get('credits', 0.0)
                    grade = subject.get('grade', '')
                    
                    # Count backlogs (F grades or similar)
                    if grade in ['F', 'ABSENT', 'MALPRACTICE']:
                        backlogs_count += 1
                    
                    # Grade to points mapping
                    grade_points = {
                        'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C': 5, 'D': 4
                    }.get(grade, 0)
                    
                    if credits > 0:
                        semester_credits += credits
                        semester_grade_points += grade_points * credits
                
                # If no subject-wise data, use SGPA
                if semester_credits == 0 and sgpa > 0:
                    # Assume average credits per semester (typically 20-25)
                    semester_credits = 22
                    semester_grade_points = sgpa * semester_credits
                
                total_credits += semester_credits
                total_grade_points += semester_grade_points
            
            # Calculate overall CGPA
            cgpa = round(total_grade_points / total_credits, 2) if total_credits > 0 else 0.0
            
            # Apply CGPA filter
            if min_cgpa is not None and cgpa < min_cgpa:
                continue
            
            # Apply backlogs filter
            if max_backlogs is not None and backlogs_count > max_backlogs:
                continue
            
            # Determine eligibility (common criteria: CGPA >= 6.0 and backlogs <= 5)
            is_eligible = cgpa >= 6.0 and backlogs_count <= 5
            
            # Apply eligibility filter
            if eligibility == 'eligible' and not is_eligible:
                continue
            elif eligibility == 'not-eligible' and is_eligible:
                continue
            
            # Determine training need
            needs_training = cgpa < 7.0 or backlogs_count > 2
            
            analyzed_students.append({
                'student_id': student_id,
                'branch': branch_code,
                'branch_name': student_branch,
                'cgpa': cgpa,
                'backlogs': backlogs_count,
                'semesters_completed': semesters_completed,
                'eligible': is_eligible,
                'needs_training': needs_training
            })
        
        # Sort by CGPA descending
        analyzed_students.sort(key=lambda x: x['cgpa'], reverse=True)
        
        return jsonify({
            'success': True,
            'students': analyzed_students,
            'total_count': len(analyzed_students)
        })
        
    except Exception as e:
        logger.error(f"Error in placement students analysis: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/notifications')
def notifications_management():
    try:
        # Check if user is authenticated
        if 'user_token' not in session:
            return redirect(url_for('admin_login'))
        return render_template('notifications.html')
    except Exception as e:
        logger.error(f"Error rendering notifications page: {e}")
        return jsonify({"error": "Failed to load notifications page"}), 500

# -----------------------------------------------------------------------------
# Firebase helper functions (using optimized client)
# -----------------------------------------------------------------------------
def save_to_firebase(student_results, year, semesters, exam_types, format_type, doc_id, upload_id=None):
    """Save parsed results to Firebase Firestore with progress tracking"""
    if not FIREBASE_AVAILABLE or not db:
        logger.warning("Firebase not available - skipping Firebase upload")
        if upload_id:
            update_progress(upload_id, "firebase_disabled", firebase={"status": "disabled", "message": "Firebase not available"})
        return 0
    
    if upload_id:
        update_progress(upload_id, "firebase_uploading", firebase={"status": "uploading", "progress": 0, "batches": 0, "students_saved": 0})
    
    students_saved = 0
    students_skipped = 0
    batch = db.batch()
    batch_count = 0
    batch_number = 0
    MAX_BATCH_SIZE = 500
    total_students = len(student_results)
    
    try:
        for i, student_data in enumerate(student_results):
            student_id = student_data.get('student_id', '')
            if not student_id:
                continue
            
            # Detect semester from student data
            detected_semester = student_data.get('semester', semesters[0] if semesters else 'Unknown')
            detected_exam_type = exam_types[0] if exam_types else 'regular'
            
            # Create unique document ID
            student_doc_id = f"{student_id}_{year.replace(' ', '_')}_{detected_semester.replace(' ', '_')}_{detected_exam_type}"
            
            # Check for duplicates (with option to skip duplicate checking for fresh uploads)
            try:
                existing_doc = db.collection('student_results').document(student_doc_id).get()
                if existing_doc.exists:
                    students_skipped += 1
                    # Log first few duplicates to help user understand
                    if students_skipped <= 5:
                        logger.info(f"Duplicate found: {student_id} already exists in database")
                    elif students_skipped == 6:
                        logger.info(f"... and {total_students - i} more duplicates (suppressing further duplicate logs)")
                    continue
            except Exception as e:
                logger.warning(f"Error checking duplicate for {student_id}: {e}")
                continue
            
            # Add metadata to student record
            from firebase_admin import firestore as fb_firestore
            student_data.update({
                'year': year,
                'semester': detected_semester,
                'examType': detected_exam_type,
                'availableSemesters': semesters,
                'availableExamTypes': exam_types,
                'format': format_type,
                'uploadId': doc_id,
                'attempts': 0,
                'uploadedAt': fb_firestore.SERVER_TIMESTAMP,
                'supplyExamTypes': [],
                'isSupplyOnly': False
            })
            
            # Add to batch
            student_ref = db.collection('student_results').document(student_doc_id)
            batch.set(student_ref, student_data)
            students_saved += 1
            batch_count += 1
            
            # Commit batch when reaching limit
            if batch_count >= MAX_BATCH_SIZE:
                try:
                    batch.commit()
                    batch_number += 1
                    logger.info(f"Committed Firebase batch {batch_number}: {batch_count} records")
                    
                    # Update progress
                    if upload_id:
                        progress = (i + 1) / total_students * 100
                        update_progress(upload_id, "firebase_uploading", firebase={
                            "status": "uploading",
                            "progress": progress,
                            "batches": batch_number,
                            "students_saved": students_saved,
                            "total_students": total_students,
                            "message": f"Batch {batch_number} uploaded: {students_saved} students saved"
                        })
                    
                    batch = db.batch()
                    batch_count = 0
                except Exception as e:
                    logger.error(f"Error committing Firebase batch: {e}")
                    batch = db.batch()
                    batch_count = 0
                    students_saved -= batch_count
        
        # Commit remaining records
        if batch_count > 0:
            try:
                batch.commit()
                batch_number += 1
                logger.info(f"Committed final Firebase batch {batch_number}: {batch_count} records")
            except Exception as e:
                logger.error(f"Error committing final Firebase batch: {e}")
                students_saved -= batch_count
        
        logger.info(f"Firebase upload complete: {students_saved} saved, {students_skipped} skipped")
        
        # Update final progress
        if upload_id:
            update_progress(upload_id, "firebase_complete", firebase={
                "status": "completed",
                "progress": 100,
                "batches": batch_number,
                "students_saved": students_saved,
                "students_skipped": students_skipped,
                "total_students": total_students,
                "message": f"Firebase upload complete: {students_saved} saved, {students_skipped} duplicates skipped"
            })
        
        return students_saved
        
    except Exception as e:
        logger.error(f"Firebase upload error: {e}")
        if upload_id:
            update_progress(upload_id, "firebase_error", firebase={"status": "error", "message": str(e)})
        return 0

def upload_pdf_to_storage(file, filename):
    """Upload PDF file to Firebase Storage"""
    if not FIREBASE_AVAILABLE or not bucket:
        logger.warning("Firebase Storage not available - skipping file upload")
        return None
    
    try:
        file.seek(0)
        blob = bucket.blob(filename)
        content = file.read()
        
        blob.upload_from_string(content, content_type='application/pdf')
        blob.make_public()
        
        logger.info(f"PDF uploaded to Firebase Storage: {filename}")
        return blob.public_url
    except Exception as e:
        logger.error(f"Error uploading PDF to storage: {e}")
        return None

# -----------------------------------------------------------------------------
# Progress tracking for upload operations
# -----------------------------------------------------------------------------
upload_progress = {}

@app.route('/api/upload-progress/<upload_id>', methods=['GET'])
def get_upload_progress(upload_id):
    """Get real-time upload progress"""
    progress = upload_progress.get(upload_id, {
        "status": "not_found",
        "message": "Upload not found"
    })
    return jsonify(progress)

def update_progress(upload_id, status, **kwargs):
    """Update progress for an upload"""
    if upload_id not in upload_progress:
        upload_progress[upload_id] = {
            "status": "starting",
            "timestamp": time.time(),
            "parsing": {"status": "pending", "progress": 0},
            "firebase": {"status": "pending", "progress": 0, "batches": 0, "students_saved": 0},
            "storage": {"status": "pending"},
            "json": {"status": "pending"}
        }
    
    upload_progress[upload_id]["status"] = status
    upload_progress[upload_id]["timestamp"] = time.time()
    
    for key, value in kwargs.items():
        if key in upload_progress[upload_id]:
            if isinstance(upload_progress[upload_id][key], dict) and isinstance(value, dict):
                upload_progress[upload_id][key].update(value)
            else:
                upload_progress[upload_id][key] = value

# -----------------------------------------------------------------------------
# API key setup for authorization (store keys safely in production!)
# -----------------------------------------------------------------------------
VALID_API_KEYS = {"my-very-secret-admin-api-key"}

def require_api_key(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        key = request.headers.get('X-API-Key')
        if key not in VALID_API_KEYS:
            return jsonify({'error': 'Unauthorized'}), 401
        return func(*args, **kwargs)
    return wrapper

# -----------------------------------------------------------------------------
# File validation class
# -----------------------------------------------------------------------------
class PDFValidator:
    MAX_SIZE = 50 * 1024 * 1024  # 50 MB
    MIN_SIZE = 128  # Accept very tiny PDFs for testing

    @staticmethod
    def validate_file(file):
        """Validates that the file is a valid PDF"""
        if not file or not file.filename:
            return False, "No file provided"
            
        if not file.filename.lower().endswith('.pdf'):
            return False, "Only PDF files are allowed"
            
        # Check file size
        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(0)
        
        if size > PDFValidator.MAX_SIZE:
            return False, f"File too large. Maximum size is {PDFValidator.MAX_SIZE / 1024 / 1024}MB"
            
        if size < PDFValidator.MIN_SIZE:
            return False, "File too small or possibly corrupted"
            
        # Check PDF header
        header = file.read(1024)
        file.seek(0)
        
        if not header.startswith(b'%PDF-'):
            return False, "Invalid PDF file format"
            
        return True, None

# -----------------------------------------------------------------------------
# Secure temp file path helper
# -----------------------------------------------------------------------------
def secure_file_handling(file):
    if not file.filename:
        raise ValueError("No filename provided.")
    safe_name = secure_filename(file.filename)
    if not safe_name:
        raise ValueError("Invalid filename.")
    ext = Path(safe_name).suffix.lower()
    unique_filename = f"{secrets.token_hex(16)}{ext}"
    temp_dir = Path("temp").resolve()
    temp_dir.mkdir(exist_ok=True)
    secure_path = temp_dir / unique_filename
    if not str(secure_path).startswith(str(temp_dir)):
        raise ValueError("Security violation: Path traversal detected.")
    return str(secure_path), unique_filename

# -----------------------------------------------------------------------------
# Custom application error for consistent JSON error results
# -----------------------------------------------------------------------------
class AppError(Exception):
    def __init__(self, message, status_code=500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)

@app.errorhandler(AppError)
def handle_app_error(error):
    logger.error(f"AppError: {error.message}")
    return jsonify({'error': error.message}), error.status_code

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(Exception)
def handle_exception(e):
    logger.error(f"Unhandled Exception: {e}\n{traceback.format_exc()}")
    return jsonify({'error': 'Internal server error'}), 500

# -----------------------------------------------------------------------------
# Serve favicon.ico to avoid browser console 404s
# -----------------------------------------------------------------------------
@app.route('/favicon.ico')
def favicon():
    path = os.path.join(app.root_path, 'static')
    return send_from_directory(path, 'favicon.ico', mimetype='image/vnd.microsoft.icon')

# -----------------------------------------------------------------------------
# Data Files Management
# -----------------------------------------------------------------------------
@app.route('/data-files-page')
def data_files():
    try:
        # Check if user is authenticated
        if 'user_token' not in session:
            return redirect(url_for('admin_login'))
        return render_template('data_files_new.html')
    except Exception as e:
        logger.error(f"Error rendering data files page: {e}")
        return jsonify({"error": "Failed to load data files page"}), 500

# -----------------------------------------------------------------------------
# View saved JSON files endpoint
# -----------------------------------------------------------------------------
@app.route('/data-files', methods=['GET'])
def list_data_files():
    try:
        data_dir = Path("data")
        if not data_dir.exists():
            return jsonify({"files": [], "message": "No data directory found"}), 200
            
        json_files = []
        for file_path in data_dir.glob("*.json"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    file_info = {
                        "filename": file_path.name,
                        "size": file_path.stat().st_size,
                        "created": datetime.fromtimestamp(file_path.stat().st_ctime).isoformat(),
                        "metadata": data.get("metadata", {}),
                        "firebase_status": data.get("firebase_status", {})
                    }
                    json_files.append(file_info)
            except Exception as e:
                logger.warning(f"Could not read {file_path}: {e}")
        
        json_files.sort(key=lambda x: x["created"], reverse=True)
        return jsonify({"files": json_files}), 200
    except Exception as e:
        logger.error(f"Error listing data files: {e}")
        return jsonify({"error": "Failed to list data files"}), 500

@app.route('/data-files/<filename>', methods=['GET'])
def get_data_file(filename):
    try:
        file_path = Path("data") / filename
        if not file_path.exists() or not filename.endswith('.json'):
            return jsonify({"error": "File not found"}), 404
            
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return jsonify(data), 200
    except Exception as e:
        logger.error(f"Error reading data file {filename}: {e}")
        return jsonify({"error": "Failed to read data file"}), 500

# -----------------------------------------------------------------------------
# Helper function to extract year and semester from semester string
# -----------------------------------------------------------------------------
def extract_year_sem_from_semester(semester_str):
    """
    Extract year and semester from semester string
    Examples:
    - "II B.Tech I Semester" -> year="2", sem="1"
    - "III B.Tech II Semester" -> year="3", sem="2"
    - "1-1" -> year="1", sem="1"
    - "2-2" -> year="2", sem="2"
    """
    try:
        semester_str = semester_str.strip().lower()
        
        # Handle format like "1-1", "2-2", etc.
        if '-' in semester_str and len(semester_str.split('-')) == 2:
            parts = semester_str.split('-')
            return parts[0], parts[1]
        
        # Handle format like "II B.Tech I Semester"
        # Roman numeral mapping
        roman_to_num = {
            'i': '1', 'ii': '2', 'iii': '3', 'iv': '4', 'v': '5',
            'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'
        }
        
        # Extract year (first roman numeral before "b.tech")
        year = "unknown"
        sem = "unknown"
        
        words = semester_str.split()
        for i, word in enumerate(words):
            if word in roman_to_num:
                if i + 1 < len(words) and words[i + 1] == 'b.tech':
                    year = roman_to_num[word]
                elif 'semester' in words and word in roman_to_num:
                    # This might be the semester part
                    if year != "unknown":  # We already found year
                        sem = roman_to_num[word]
                    else:
                        # If no year found yet, this might be year
                        year = roman_to_num[word]
        
        # If we found year but not semester, try to find semester
        if year != "unknown" and sem == "unknown":
            for word in words:
                if word in roman_to_num and roman_to_num[word] != year:
                    sem = roman_to_num[word]
                    break
        
        # Default values if parsing fails
        if year == "unknown":
            year = "1"
        if sem == "unknown":
            sem = "1"
            
        return year, sem
        
    except Exception as e:
        logger.warning(f"Failed to parse semester '{semester_str}': {e}")
        return "1", "1"  # Default fallback

# -----------------------------------------------------------------------------
# Student Results Query Functions
# -----------------------------------------------------------------------------
def get_student_results(student_id, semester=None, exam_type=None, format_type=None):
    """Get student results from JSON files"""
    results = []
    data_dir = Path("data")
    
    if not data_dir.exists():
        return {"error": None, "data": []}
        
    for json_file in data_dir.glob("*.json"):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                file_format = data.get("metadata", {}).get("format", "").lower()
                file_exam_type = data.get("metadata", {}).get("exam_type", "").lower()
                
                # Filter by format and exam type if specified
                if (format_type and file_format != format_type.lower()) or \
                   (exam_type and file_exam_type != exam_type.lower()):
                    continue
                
                # Filter students by ID and semester
                for student in data.get("students", []):
                    if student.get("student_id") == student_id:
                        if not semester or student.get("semester") == semester:
                            # Add source file info
                            student["source_file"] = json_file.name
                            results.append(student)
        except Exception as e:
            logger.warning(f"Could not read {json_file}: {e}")
    
    return {"error": None, "data": results}

def get_all_students_by_semester(semester, exam_type=None, format_type=None):
    """Get all students for a specific semester from JSON files"""
    results = []
    data_dir = Path("data")
    
    if not data_dir.exists():
        return {"error": None, "data": []}
        
    for json_file in data_dir.glob("*.json"):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                file_format = data.get("metadata", {}).get("format", "").lower()
                file_exam_type = data.get("metadata", {}).get("exam_type", "").lower()
                
                # Filter by format and exam type if specified
                if (format_type and file_format != format_type.lower()) or \
                   (exam_type and file_exam_type != exam_type.lower()):
                    continue
                
                # Filter students by semester
                for student in data.get("students", []):
                    if student.get("semester") == semester:
                        # Add source file info
                        student["source_file"] = json_file.name
                        results.append(student)
        except Exception as e:
            logger.warning(f"Could not read {json_file}: {e}")
    
    return {"error": None, "data": results}

# -----------------------------------------------------------------------------
# Student Results API Endpoints
# -----------------------------------------------------------------------------
@app.route('/students/<student_id>/results', methods=['GET'])
def get_student_results_api(student_id):
    """Get results for a specific student"""
    try:
        semester = request.args.get('semester')
        exam_type = request.args.get('exam_type')
        format_type = request.args.get('format')
        
        result = get_student_results(student_id, semester, exam_type, format_type)
        
        if result["error"]:
            return jsonify({"error": result["error"]}), 500
        
        return jsonify({
            "student_id": student_id,
            "results": result["data"],
            "count": len(result["data"])
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_student_results_api: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/results/semester/<semester>', methods=['GET'])
def get_semester_results_api(semester):
    """Get all students results for a specific semester"""
    try:
        exam_type = request.args.get('exam_type')
        format_type = request.args.get('format')
        
        result = get_all_students_by_semester(semester, exam_type, format_type)
        
        if result["error"]:
            return jsonify({"error": result["error"]}), 500
        
        return jsonify({
            "semester": semester,
            "results": result["data"],
            "count": len(result["data"])
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_semester_results_api: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/results/semesters', methods=['GET'])
def get_available_semesters():
    """Get list of available semesters from JSON files"""
    try:
        # Get unique semesters from all JSON files
        semesters = set()
        data_dir = Path("data")
        if not data_dir.exists():
            return jsonify({"semesters": [], "count": 0}), 200
            
        for json_file in data_dir.glob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for student in data.get("students", []):
                        if "semester" in student:
                            semesters.add(student["semester"])
            except Exception as e:
                logger.warning(f"Could not read {json_file}: {e}")
        
        return jsonify({
            "semesters": sorted(list(semesters)),
            "count": len(semesters)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting available semesters: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/api/debug/student/<student_id>', methods=['GET'])
def debug_student_data(student_id):
    """Debug endpoint to see raw student data structure"""
    try:
        results = []
        
        # Get data from Firebase
        if FIREBASE_AVAILABLE and db:
            try:
                docs = db.collection('student_results').where('student_id', '==', student_id).limit(5).stream()
                for doc in docs:
                    doc_data = doc.to_dict()
                    doc_data['source'] = 'firebase'
                    results.append(doc_data)
            except Exception as e:
                logger.warning(f"Firebase debug error: {e}")
        
        # Get data from JSON files
        json_results = get_student_results(student_id)
        if json_results and json_results.get('data'):
            for result in json_results['data'][:2]:  # Limit to 2 results
                result['source'] = 'json'
                results.append(result)
        
        return jsonify({
            "student_id": student_id,
            "debug_results": results,
            "count": len(results),
            "note": "This is a debug endpoint to examine data structure"
        }), 200
        
    except Exception as e:
        logger.error(f"Debug endpoint error: {e}")
        return jsonify({"error": str(e)}), 500

# -----------------------------------------------------------------------------
# Firebase-based Student Results API Endpoints
# -----------------------------------------------------------------------------
@app.route('/api/students/<student_id>/results', methods=['GET'])
def get_student_results_from_firebase(student_id):
    """Get results for a specific student from Firebase Firestore"""
    try:
        if not FIREBASE_AVAILABLE or not db:
            return jsonify({"error": "Firebase not available"}), 503
        
        # Get query parameters
        semester = request.args.get('semester')
        year = request.args.get('year')
        exam_type = request.args.get('exam_type')
        limit = int(request.args.get('limit', 50))  # Default limit to 50 results
        
        # Start with basic query
        query = db.collection('student_results').where('student_id', '==', student_id)
        
        # Add filters if provided
        if semester:
            query = query.where('semester', '==', semester)
        if year:
            query = query.where('year', '==', year)
        if exam_type:
            query = query.where('exam_type', '==', exam_type)
        
        # Execute query with limit
        docs = query.limit(limit).stream()
        
        results = []
        for doc in docs:
            doc_data = doc.to_dict()
            doc_data['document_id'] = doc.id
            results.append(doc_data)
        
        return jsonify({
            "student_id": student_id,
            "results": results,
            "count": len(results),
            "filters": {
                "semester": semester,
                "year": year,
                "exam_type": exam_type,
                "limit": limit
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error fetching student results from Firebase: {e}")
        return jsonify({"error": f"Failed to fetch results: {str(e)}"}), 500

@app.route('/api/results/statistics', methods=['GET'])
def get_results_statistics():
    """Get overall statistics from Firebase Firestore"""
    try:
        if not FIREBASE_AVAILABLE or not db:
            return jsonify({"error": "Firebase not available"}), 503
        
        # Get query parameters
        semester = request.args.get('semester')
        year = request.args.get('year')
        exam_type = request.args.get('exam_type')
        
        # Start with the collection
        query = db.collection('student_results')
        
        # Add filters if provided
        if semester:
            query = query.where('semester', '==', semester)
        if year:
            query = query.where('year', '==', year)
        if exam_type:
            query = query.where('exam_type', '==', exam_type)
        
        # Get all documents (be careful with large datasets)
        docs = list(query.stream())
        
        if not docs:
            return jsonify({
                "statistics": {
                    "total_students": 0,
                    "average_sgpa": 0,
                    "pass_percentage": 0,
                    "grade_distribution": {},
                    "semester_distribution": {},
                    "year_distribution": {}
                }
            }), 200
        
        # Calculate statistics
        total_students = len(docs)
        sgpa_values = []
        passed_students = 0
        grade_counts = {}
        semester_counts = {}
        year_counts = {}
        
        for doc in docs:
            doc_data = doc.to_dict()
            
            # SGPA statistics
            sgpa = doc_data.get('sgpa', 0)
            if sgpa and sgpa > 0:
                sgpa_values.append(float(sgpa))
                if float(sgpa) >= 4.0:  # Assuming 4.0 is pass grade
                    passed_students += 1
            
            # Grade distribution
            for subject, grade in doc_data.get('subjects', {}).items():
                if isinstance(grade, str):
                    grade_counts[grade] = grade_counts.get(grade, 0) + 1
            
            # Semester distribution
            sem = doc_data.get('semester', 'Unknown')
            semester_counts[sem] = semester_counts.get(sem, 0) + 1
            
            # Year distribution
            yr = doc_data.get('year', 'Unknown')
            year_counts[yr] = year_counts.get(yr, 0) + 1
        
        # Calculate averages
        avg_sgpa = sum(sgpa_values) / len(sgpa_values) if sgpa_values else 0
        pass_percentage = (passed_students / total_students * 100) if total_students > 0 else 0
        
        return jsonify({
            "statistics": {
                "total_students": total_students,
                "average_sgpa": round(avg_sgpa, 2),
                "pass_percentage": round(pass_percentage, 2),
                "grade_distribution": grade_counts,
                "semester_distribution": semester_counts,
                "year_distribution": year_counts
            },
            "filters": {
                "semester": semester,
                "year": year,
                "exam_type": exam_type
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error calculating statistics: {e}")
        return jsonify({"error": f"Statistics calculation failed: {str(e)}"}), 500

# -----------------------------------------------------------------------------
# PDF upload endpoint (no student_id required, all extracted by parser)
# -----------------------------------------------------------------------------
@app.route('/upload-pdf', methods=['POST'])
@require_api_key
def upload_pdf():
    file_path = None
    try:
        file = request.files.get('pdf')
        format_type = request.form.get('format')
        exam_type = request.form.get('exam_type')
        # Only require the fields you actually use:
        if not all([file, format_type, exam_type]):
            raise AppError("Missing required fields.", 400)
        if format_type.lower() not in ('jntuk', 'autonomous'):
            raise AppError("Invalid format type. Must be 'jntuk' or 'autonomous'.", 400)
        if exam_type.lower() not in ('regular', 'supply'):
            raise AppError("Invalid exam type. Must be 'regular' or 'supply'.", 400)
        valid, error_msg = PDFValidator.validate_file(file)
        if not valid:
            raise AppError(error_msg, 400)
        file_path, _ = secure_file_handling(file)
        file.save(file_path)
        # Parse all student results from the PDF using the selected parser:
        if format_type.lower() == 'autonomous':
            results = parse_autonomous_pdf(file_path)
        else:
            results = parse_jntuk_pdf(file_path)
        if not results:
            raise AppError("No valid student results found in PDF.", 400)
        
        # Save parsed data to JSON file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_filename = f"parsed_results_{format_type}_{exam_type}_{timestamp}.json"
        json_filepath = os.path.join("data", json_filename)
        
        # Create data directory if it doesn't exist
        os.makedirs("data", exist_ok=True)
        
        # Generate unique document ID for Firebase
        doc_id = f"{format_type}_{exam_type}_{timestamp}"
        
        # Upload to Firebase
        firebase_start_time = time.time()
        students_saved = save_to_firebase(results, "Unknown", [exam_type], [exam_type], format_type, doc_id)
        firebase_time = time.time() - firebase_start_time
        
        # Upload PDF to Firebase Storage
        storage_url = None
        if file:
            file.seek(0)  # Reset file pointer
            storage_filename = f"pdfs/{format_type}_{exam_type}_{timestamp}_{file.filename}"
            storage_url = upload_pdf_to_storage(file, storage_filename)
        
        # Prepare data for JSON file with Firebase status
        json_data = {
            "metadata": {
                "format": format_type.lower(),
                "exam_type": exam_type.lower(),
                "processed_at": datetime.now().isoformat(),
                "total_students": len(results),
                "original_filename": file.filename
            },
            "students": results,
            "firebase_status": {
                "firebase_available": FIREBASE_AVAILABLE,
                "saved_count": students_saved,
                "failed_count": len(results) - students_saved if students_saved else len(results),
                "errors": [],
                "firebase_error": None,
                "status": "success" if students_saved > 0 else ("failed" if FIREBASE_AVAILABLE else "disabled"),
                "upload_time": firebase_time
            },
            "cloud_storage": {
                "uploaded": storage_url is not None,
                "url": storage_url or "",
                "filename": json_filename,
                "upload_completed_at": datetime.now().isoformat() if storage_url else ""
            }
        }
        
        # Save to JSON file
        with open(json_filepath, 'w', encoding='utf-8') as json_file:
            json.dump(json_data, json_file, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved parsed data to {json_filepath}")
        logger.info(f"Firebase upload: {students_saved}/{len(results)} students saved")
        
        return jsonify({
            "message": f"Successfully processed {len(results)} result(s). Saved to JSON file.",
            "processed_count": len(results),
            "json_file": json_filename,
            "firebase": {
                "enabled": FIREBASE_AVAILABLE,
                "students_saved": students_saved,
                "students_total": len(results),
                "upload_time": firebase_time,
                "storage_url": storage_url
            }
        }), 200
    except AppError:
        raise
    except Exception as ex:
        logger.error(f"Upload processing error: {ex}\n{traceback.format_exc()}")
        raise AppError("Internal server error while processing upload.", 500)
    finally:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                logger.warning(f"Failed to delete temp file {file_path}: {e}")

# -----------------------------------------------------------------------------
# API endpoints for frontend compatibility
# -----------------------------------------------------------------------------
@app.route('/api/uploaded-results', methods=['GET'])
def api_uploaded_results():
    """API endpoint for getting uploaded results (frontend compatibility)"""
    return list_data_files()

@app.route('/api/upload-result', methods=['POST'])
def api_upload_result():
    """API endpoint for uploading results (frontend compatibility) - Async version"""
    try:
        file = request.files.get('pdf') or request.files.get('file')
        format_type = request.form.get('format') or request.form.get('resultType', 'jntuk')
        exam_type = request.form.get('exam_type') or request.form.get('examType', 'regular')
        
        if not all([file, format_type, exam_type]):
            return jsonify({"error": "Missing required fields", "required": ["file", "format", "exam_type"]}), 400
            
        if format_type.lower() not in ('jntuk', 'autonomous'):
            return jsonify({"error": "Invalid format type. Must be 'jntuk' or 'autonomous'"}), 400
            
        if exam_type.lower() not in ('regular', 'supply'):
            return jsonify({"error": "Invalid exam type. Must be 'regular' or 'supply'"}), 400
            
        valid, error_msg = PDFValidator.validate_file(file)
        if not valid:
            return jsonify({"error": error_msg}), 400
            
        # Generate upload ID immediately
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        upload_id = f"upload_{timestamp}"
        
        # Save file temporarily
        file_path, _ = secure_file_handling(file)
        file.save(file_path)
        
        # Initialize progress tracking
        update_progress(upload_id, "started", parsing={"status": "started", "message": "Upload started, processing PDF..."})
        
        # Start background processing using threading
        import threading
        thread = threading.Thread(target=process_upload_background, args=(file_path, format_type, exam_type, file.filename, upload_id))
        thread.daemon = True
        thread.start()
        
        # Return immediately with upload_id
        return jsonify({
            "success": True,
            "message": "Upload started successfully",
            "upload_id": upload_id,
            "status": "processing"
        }), 200
        
    except Exception as ex:
        logger.error(f"Upload start error: {ex}\n{traceback.format_exc()}")
        return jsonify({"error": "Internal server error while starting upload"}), 500


def process_upload_background(file_path, format_type, exam_type, original_filename, upload_id):
    """Background processing function for file uploads using optimized batch processing"""
    try:
        # Use the new batch processing system
        update_progress(upload_id, "parsing", parsing={"status": "parsing", "message": "Starting optimized batch processing..."})
        
        # Use the optimized batch processor that includes PDF filename in documents
        if FIREBASE_AVAILABLE and db and bucket:
            # Use batch processing with Firebase
            result = process_single_pdf(file_path, db, bucket)
            
            # Extract results for progress tracking
            total_students = result.get('total_students', 0)
            firebase_saved = result.get('firebase_saved', 0)
            firebase_skipped = result.get('firebase_skipped', 0)
            json_filepath = result.get('json_filepath', '')
            
            # Update progress to completed
            update_progress(upload_id, "completed", 
                parsing={"status": "completed", "message": f"Processed {total_students} students"},
                firebase={"status": "completed", "saved": firebase_saved, "skipped": firebase_skipped},
                json={"status": "completed", "file": os.path.basename(json_filepath)}
            )
            
            # Store final result
            final_result = {
                "success": True,
                "message": f"Successfully processed {total_students} student(s) with PDF filename included",
                "processed_count": total_students,
                "json_file": os.path.basename(json_filepath),
                "file_id": os.path.basename(json_filepath).replace('.json', ''),
                "upload_id": upload_id,
                "firebase": {
                    "enabled": True,
                    "students_saved": firebase_saved,
                    "students_skipped": firebase_skipped,
                    "students_total": total_students
                },
                "data": {
                    "total_students": total_students,
                    "format": format_type.lower(),
                    "exam_type": exam_type.lower(),
                    "original_filename": original_filename,
                    "pdf_filename_included": True
                }
            }
        else:
            # Fallback to old system if Firebase not available
            update_progress(upload_id, "parsing", parsing={"status": "parsing", "message": "Extracting student data from PDF..."})
            
            if format_type.lower() == 'autonomous':
                results = parse_autonomous_pdf(file_path)
            else:
                results = parse_jntuk_pdf(file_path)
                
            if not results:
                update_progress(upload_id, "error", parsing={"status": "error", "message": "No valid student results found in PDF"})
                return
                
            # Add PDF filename to each student record manually
            for student in results:
                student['pdf_filename'] = original_filename
                student['source_document'] = original_filename
            
            # Save to JSON with PDF filename included
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            json_filename = f"parsed_results_{format_type}_{exam_type}_{timestamp}.json"
            json_filepath = os.path.join("data", json_filename)
            
            os.makedirs("data", exist_ok=True)
            
            json_data = {
                "metadata": {
                    "format": format_type.lower(),
                    "exam_type": exam_type.lower(),
                    "processed_at": datetime.now().isoformat(),
                    "total_students": len(results),
                    "original_filename": original_filename,
                    "processing_status": "completed",
                    "upload_id": upload_id,
                    "pdf_filename_included": True
                },
                "students": results
            }
            
            with open(json_filepath, 'w', encoding='utf-8') as json_file:
                json.dump(json_data, json_file, indent=2, ensure_ascii=False)
            
            update_progress(upload_id, "completed", 
                parsing={"status": "completed", "message": f"Processed {len(results)} students"},
                json={"status": "completed", "file": json_filename}
            )
            
            final_result = {
                "success": True,
                "message": f"Successfully processed {len(results)} student(s) with PDF filename included",
                "processed_count": len(results),
                "json_file": json_filename,
                "upload_id": upload_id,
                "firebase": {"enabled": False},
                "data": {
                    "total_students": len(results),
                    "format": format_type.lower(),
                    "exam_type": exam_type.lower(),
                    "original_filename": original_filename,
                    "pdf_filename_included": True
                }
            }
        
        # Store the final result in upload_progress for the frontend to access
        upload_progress[upload_id]["final_result"] = final_result
        
        logger.info(f"✅ Upload {upload_id} completed successfully with PDF filename included in documents")
        
    except Exception as ex:
        logger.error(f"Background processing error: {ex}\n{traceback.format_exc()}")
        update_progress(upload_id, "error", error={"status": "error", "message": f"Processing failed: {str(ex)}"})
    finally:
        # Clean up temp file
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except Exception as e:
                logger.warning(f"Failed to delete temp file {file_path}: {e}")


# -----------------------------------------------------------------------------
# Performance Monitoring and Optimization Routes
# -----------------------------------------------------------------------------

@app.route('/api/system/health', methods=['GET'])
def system_health():
    """System health check endpoint"""
    try:
        health_status = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '2.0.0',
            'firebase': {
                'available': FIREBASE_AVAILABLE,
                'stats': firebase_client.get_stats() if FIREBASE_AVAILABLE and firebase_client else None
            },
            'system': {
                'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
                'platform': os.name,
                'memory_usage': 'Available' if hasattr(os, 'getloadavg') else 'N/A'
            }
        }
        
        # Test Firebase connection
        if FIREBASE_AVAILABLE and firebase_client:
            try:
                # Quick test query
                test_collection = firebase_client.db.collection('health_check').limit(1)
                list(test_collection.stream())
                health_status['firebase']['connection'] = 'ok'
            except Exception as e:
                health_status['firebase']['connection'] = f'error: {str(e)}'
                health_status['status'] = 'degraded'
        
        return jsonify(health_status)
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/system/performance', methods=['GET'])
def performance_stats():
    """Get performance statistics"""
    try:
        from firebase_config import get_performance_stats
        
        stats = {
            'firebase_operations': get_performance_stats(),
            'system': {
                'uptime': 'Available',
                'requests_served': 'Available'
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/system/optimize-cache', methods=['POST'])
def optimize_cache():
    """Clear and optimize system cache"""
    try:
        # Clear Firebase collection cache
        if FIREBASE_AVAILABLE and firebase_client:
            firebase_client.get_collection_ref.cache_clear()
        
        import gc
        gc.collect()
        
        return jsonify({
            'status': 'success',
            'message': 'Cache optimized successfully',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# -----------------------------------------------------------------------------
# High-Performance Error Handlers
# -----------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(error):
    """Optimized 404 handler"""
    return jsonify({'error': 'Not found', 'status': 404}), 404

@app.errorhandler(500)
def internal_error(error):
    """Optimized 500 handler"""
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error', 'status': 500}), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    """File too large handler"""
    return jsonify({'error': 'File too large (max 50MB)', 'status': 413}), 413

# -----------------------------------------------------------------------------
# Performance Middleware
# -----------------------------------------------------------------------------

@app.before_request
def before_request():
    """Performance logging middleware"""
    request.start_time = time.time()

@app.after_request
def after_request(response):
    """Response optimization middleware"""
    # Add performance headers
    if hasattr(request, 'start_time'):
        duration = time.time() - request.start_time
        response.headers['X-Response-Time'] = f"{duration:.3f}s"
    
    # Add security headers
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Cache control for static files
    if request.endpoint == 'static':
        response.cache_control.public = True
        response.cache_control.max_age = 31536000  # 1 year
    
    return response

# -----------------------------------------------------------------------------
# Run server with optimized settings
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    import sys
    
    # Performance logging
    logger.info("Starting high-performance Result Analysis server...")
    logger.info(f"Firebase available: {FIREBASE_AVAILABLE}")
    logger.info(f"Python version: {sys.version}")
    
    # Run with optimized settings
    app.run(
        host='0.0.0.0', 
        port=int(os.environ.get('PORT', 5000)),
        debug=os.environ.get('DEBUG', 'True').lower() == 'true',
        threaded=True,  # Enable threading for better performance
        use_reloader=False if os.environ.get('PRODUCTION') else True
    )


#Copyright (c) 2023 Nene
