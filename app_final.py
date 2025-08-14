"""
FINAL OPTIMIZED TNP APPLICATION
Well-structured, clean code with proper Firebase integration
Author: System Optimization Team
Date: August 2025
"""

import os
import sys
import json
import logging
import traceback
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
import firebase_admin
from firebase_admin import credentials, firestore
from functools import lru_cache

# -----------------------------------------------------------------------------
# LOGGING SETUP
# -----------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------------
# FLASK APP CONFIGURATION
# -----------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app, resources={
    r"/api/*": {
        "origins": ["*"],
        "methods": ["GET", "POST", "PUT", "DELETE"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# -----------------------------------------------------------------------------
# FIREBASE INITIALIZATION
# -----------------------------------------------------------------------------
firebase_initialized = False
db = None

def initialize_firebase():
    """Initialize Firebase with proper error handling"""
    global firebase_initialized, db
    
    try:
        service_account_path = "serviceAccount.json"
        if not os.path.exists(service_account_path):
            logger.error("Service account file not found!")
            return False
            
        if not firebase_admin._apps:
            cred = credentials.Certificate(service_account_path)
            firebase_admin.initialize_app(cred, {
                'storageBucket': 'plant-ec218.appspot.com'
            })
            logger.info("✅ Firebase initialized successfully")
        
        db = firestore.client()
        firebase_initialized = True
        logger.info("✅ Firestore client connected")
        return True
        
    except Exception as e:
        logger.error(f"❌ Firebase initialization failed: {e}")
        firebase_initialized = False
        return False

# Initialize Firebase on startup
firebase_status = initialize_firebase()

# -----------------------------------------------------------------------------
# DATA ACCESS LAYER
# -----------------------------------------------------------------------------
class DataManager:
    """Centralized data management for student records"""
    
    def __init__(self):
        self.data_dir = Path("data")
        self.cache = {}
        
    @lru_cache(maxsize=100)
    def get_all_students(self):
        """Get all students from JSON files with caching"""
        try:
            all_students = []
            student_ids_seen = set()
            
            if not self.data_dir.exists():
                logger.error("Data directory not found!")
                return []
            
            json_files = list(self.data_dir.glob("*.json"))
            logger.info(f"Found {len(json_files)} JSON files")
            
            for json_file in json_files:
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        students = data.get('students', [])
                        
                        for student in students:
                            student_id = student.get('student_id')
                            if student_id and student_id not in student_ids_seen:
                                # Standardize student data
                                standardized_student = self._standardize_student_data(student)
                                all_students.append(standardized_student)
                                student_ids_seen.add(student_id)
                                
                except Exception as e:
                    logger.error(f"Error reading {json_file}: {e}")
                    continue
            
            logger.info(f"✅ Loaded {len(all_students)} unique students")
            return all_students
            
        except Exception as e:
            logger.error(f"Error loading student data: {e}")
            return []
    
    def _standardize_student_data(self, student):
        """Standardize student data format"""
        try:
            # Calculate CGPA from SGPA values
            sgpa_values = []
            if 'sgpa' in student and isinstance(student['sgpa'], (int, float)):
                sgpa_values.append(float(student['sgpa']))
            elif 'subject_grades' in student:
                # Extract SGPA from subject grades if available
                for grade_data in student['subject_grades'].values():
                    if isinstance(grade_data, dict) and 'sgpa' in grade_data:
                        try:
                            sgpa_val = float(grade_data['sgpa'])
                            if sgpa_val > 0:
                                sgpa_values.append(sgpa_val)
                        except (ValueError, TypeError):
                            continue
            
            # Calculate CGPA
            cgpa = sum(sgpa_values) / len(sgpa_values) if sgpa_values else 0.0
            
            # Count backlogs
            backlogs = 0
            if 'subject_grades' in student:
                for grade_data in student['subject_grades'].values():
                    if isinstance(grade_data, dict):
                        grade = grade_data.get('grade', '').upper()
                        if grade in ['F', 'AB', 'ABSENT']:
                            backlogs += 1
            
            # Extract branch information
            student_id = student.get('student_id', '')
            branch_code = student_id[4:6] if len(student_id) >= 6 else ''
            
            branch_mapping = {
                '81': 'Computer Science',
                '85': 'Electronics',
                '04': 'Mechanical',
                '02': 'Electrical',
                '01': 'Civil'
            }
            
            branch_name = branch_mapping.get(branch_code, f'Branch {branch_code}')
            
            # Determine eligibility (CGPA >= 6.0 and backlogs <= 3)
            eligible = cgpa >= 6.0 and backlogs <= 3
            needs_training = cgpa < 7.5 or backlogs > 0
            
            return {
                'student_id': student_id,
                'branch': branch_code,
                'branch_name': branch_name,
                'cgpa': round(cgpa, 2),
                'backlogs': backlogs,
                'semesters_completed': student.get('semester', 'Unknown'),
                'eligible': eligible,
                'needs_training': needs_training,
                'exam_type': student.get('exam_type', 'regular'),
                'raw_data': student  # Keep original data for reference
            }
            
        except Exception as e:
            logger.error(f"Error standardizing student data: {e}")
            return {
                'student_id': student.get('student_id', 'Unknown'),
                'branch': 'Unknown',
                'branch_name': 'Unknown',
                'cgpa': 0.0,
                'backlogs': 0,
                'semesters_completed': 'Unknown',
                'eligible': False,
                'needs_training': True,
                'exam_type': 'unknown',
                'raw_data': student
            }
    
    def get_students_by_range(self, start_reg, end_reg):
        """Get students within register number range"""
        try:
            all_students = self.get_all_students()
            
            # Filter students by register number range
            filtered_students = []
            for student in all_students:
                student_id = student['student_id']
                if start_reg <= student_id <= end_reg:
                    filtered_students.append(student)
            
            # Sort by student ID
            filtered_students.sort(key=lambda x: x['student_id'])
            
            logger.info(f"Found {len(filtered_students)} students in range {start_reg} to {end_reg}")
            return filtered_students
            
        except Exception as e:
            logger.error(f"Error filtering students by range: {e}")
            return []

# Initialize data manager
data_manager = DataManager()

# -----------------------------------------------------------------------------
# ROUTES
# -----------------------------------------------------------------------------

@app.route('/')
def home():
    """Home page"""
    return render_template('index.html')

@app.route('/training_placement')
def training_placement():
    """Training and placement page"""
    return render_template('training_placement.html')

@app.route('/api/system/status')
def system_status():
    """System status check"""
    return jsonify({
        'status': 'healthy',
        'firebase_connected': firebase_initialized,
        'data_files_available': len(list(Path("data").glob("*.json"))) if Path("data").exists() else 0,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/students/count')
def students_count():
    """Get total student count"""
    try:
        students = data_manager.get_all_students()
        return jsonify({
            'success': True,
            'total_students': len(students),
            'sample_ids': [s['student_id'] for s in students[:10]]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/tnp/register-range')
def get_register_range():
    """Get students by register number range"""
    try:
        start_reg = request.args.get('start', '').strip().upper()
        end_reg = request.args.get('end', '').strip().upper()
        
        # Validation
        if not start_reg or not end_reg:
            return jsonify({
                'success': False,
                'error': 'Both start and end register numbers are required'
            }), 400
        
        if len(start_reg) < 10 or len(end_reg) < 10:
            return jsonify({
                'success': False,
                'error': 'Register numbers must be at least 10 characters long'
            }), 400
        
        # Get students in range
        students = data_manager.get_students_by_range(start_reg, end_reg)
        
        return jsonify({
            'success': True,
            'students': students,
            'count': len(students),
            'range': {
                'start': start_reg,
                'end': end_reg
            }
        })
        
    except Exception as e:
        logger.error(f"Error in register range endpoint: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'Internal server error: {str(e)}'
        }), 500

@app.route('/api/debug/student-ids')
def debug_student_ids():
    """Debug endpoint to show available student IDs"""
    try:
        students = data_manager.get_all_students()
        student_ids = [s['student_id'] for s in students]
        student_ids.sort()
        
        # Group by year/batch
        by_year = {}
        for sid in student_ids:
            if len(sid) >= 2:
                year = sid[:2]
                if year not in by_year:
                    by_year[year] = []
                by_year[year].append(sid)
        
        return jsonify({
            'success': True,
            'total_students': len(student_ids),
            'students_by_year': {k: {
                'count': len(v),
                'sample': v[:5],
                'range': f"{v[0]} to {v[-1]}" if v else "None"
            } for k, v in by_year.items()},
            'first_10_ids': student_ids[:10],
            'last_10_ids': student_ids[-10:] if len(student_ids) > 10 else student_ids
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# -----------------------------------------------------------------------------
# ERROR HANDLERS
# -----------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# -----------------------------------------------------------------------------
# MAIN
# -----------------------------------------------------------------------------

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    logger.info("🚀 Starting Final TNP Application")
    logger.info(f"🔥 Firebase Status: {'✅ Connected' if firebase_initialized else '❌ Disconnected'}")
    logger.info(f"📁 Data Files: {len(list(Path('data').glob('*.json'))) if Path('data').exists() else 0}")
    logger.info(f"🌐 Running on port {port}")
    
    # Test data loading
    try:
        test_students = data_manager.get_all_students()
        logger.info(f"📊 Loaded {len(test_students)} students successfully")
        if test_students:
            sample_ids = [s['student_id'] for s in test_students[:5]]
            logger.info(f"📋 Sample Student IDs: {sample_ids}")
    except Exception as e:
        logger.error(f"❌ Error loading test data: {e}")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug,
        threaded=True
    )
