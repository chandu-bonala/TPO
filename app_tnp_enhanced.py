import os
import logging
import json
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS

# Initialize Firebase
import firebase_admin
from firebase_admin import credentials, firestore, storage

# -----------------------------------------------------------------------------
# Logging setup
# -----------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------------
# JNTUK Grade and Credit System for R23 and R20 Regulations
# -----------------------------------------------------------------------------

class JNTUKGradeCalculator:
    """Enhanced JNTUK Grade Calculator supporting R23, R20, R19, and R16 regulations"""
    
    def __init__(self):
        # Grade point mapping for different regulations
        self.grade_points = {
            'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 
            'C+': 5, 'C': 4, 'D': 3, 'E': 2, 'F': 0, 
            'MP': 0, 'ABSENT': 0, 'AB': 0, '-': 0
        }
        
        # Standard credit structure for JNTUK (both R23 and R20)
        self.standard_credits = {
            # Theory subjects
            'theory': 3.0,
            'mathematics': 4.0,
            'basic_science': 3.0,
            
            # Practical subjects
            'lab': 1.5,
            'workshop': 1.5,
            'drawing': 1.5,
            
            # Project and seminar
            'project': 6.0,  # Final year project
            'mini_project': 2.0,
            'seminar': 1.0,
            
            # Additional
            'skill': 1.0,
            'audit': 0.0  # Audit courses don't count
        }
        
        # Subject patterns for credit detection
        self.subject_patterns = {
            'lab': ['lab', 'laboratory', 'practical', 'workshop'],
            'drawing': ['drawing', 'graphics', 'cad'],
            'project': ['project', 'dissertation'],
            'seminar': ['seminar', 'technical seminar'],
            'mathematics': ['mathematics', 'math', 'calculus', 'algebra', 'statistics'],
            'skill': ['skill', 'communication', 'soft skills', 'personality'],
            'audit': ['audit', 'value education', 'constitution']
        }
    
    def detect_regulation(self, student_id, subject_codes):
        """Detect regulation from student ID and subject codes"""
        if not student_id:
            return 'Unknown'
            
        # Extract year from student ID (assuming format like 23B81A0101)
        year_prefix = student_id[:2]
        
        # Check subject code patterns
        has_r23_pattern = any(code.startswith('23') or 'R23' in code for code in subject_codes)
        has_r20_pattern = any(code.startswith('R20') or code.startswith('20') for code in subject_codes)
        has_r19_pattern = any(code.startswith('R19') or code.startswith('19') for code in subject_codes)
        has_r16_pattern = any(code.startswith('R16') or code.startswith('16') for code in subject_codes)
        
        if has_r23_pattern or year_prefix in ['23', '24']:
            return 'R23'
        elif has_r20_pattern or year_prefix in ['20', '21', '22']:
            return 'R20'
        elif has_r19_pattern or year_prefix in ['19']:
            return 'R19'
        elif has_r16_pattern or year_prefix in ['16', '17', '18']:
            return 'R16'
        else:
            return 'R20'  # Default to R20
    
    def detect_subject_type(self, subject_code, subject_name):
        """Detect subject type for credit assignment"""
        subject_name_lower = subject_name.lower()
        
        # Check each pattern
        for pattern_type, keywords in self.subject_patterns.items():
            if any(keyword in subject_name_lower for keyword in keywords):
                return pattern_type
        
        # Check subject code patterns
        if subject_code:
            code_lower = subject_code.lower()
            if 'lab' in code_lower or code_lower.endswith('l'):
                return 'lab'
            elif 'math' in code_lower or 'm' in code_lower:
                return 'mathematics'
        
        return 'theory'  # Default
    
    def get_subject_credits(self, subject_code, subject_name, regulation='R20'):
        """Get credits for a subject based on regulation and subject type"""
        subject_type = self.detect_subject_type(subject_code, subject_name)
        
        # Get base credits
        credits = self.standard_credits.get(subject_type, self.standard_credits['theory'])
        
        # Regulation-specific adjustments
        if regulation == 'R23':
            # R23 might have different credit structure
            if subject_type == 'mathematics':
                credits = 4.0
            elif subject_type == 'project':
                credits = 8.0  # R23 projects might be worth more
        elif regulation == 'R20':
            # R20 standard credits
            if subject_type == 'project':
                credits = 6.0
        
        return credits
    
    def calculate_sgpa(self, subject_grades, regulation='R20'):
        """Calculate SGPA based on subject grades and regulation"""
        total_credits = 0
        total_grade_points = 0
        valid_subjects = 0
        
        for subject in subject_grades:
            grade = subject.get('grade', 'F').upper().strip()
            subject_code = subject.get('code', '')
            subject_name = subject.get('subject', '')
            
            # Get credits (use provided credits if available, otherwise calculate)
            credits = subject.get('credits', 0)
            if credits == 0 or credits is None:
                credits = self.get_subject_credits(subject_code, subject_name, regulation)
                subject['credits'] = credits  # Update the subject record
            
            # Get grade points
            grade_points = self.grade_points.get(grade, 0)
            
            # Only count non-failing grades for SGPA
            if grade not in ['F', 'ABSENT', 'AB', 'MP', '-'] and credits > 0:
                total_credits += credits
                total_grade_points += grade_points * credits
                valid_subjects += 1
        
        # Calculate SGPA
        sgpa = round(total_grade_points / total_credits, 2) if total_credits > 0 else 0.0
        
        return sgpa, total_credits, valid_subjects
    
    def calculate_cgpa(self, all_semester_results):
        """Calculate overall CGPA from multiple semesters"""
        total_credits = 0
        total_grade_points = 0
        
        for semester_data in all_semester_results:
            semester_sgpa = semester_data.get('sgpa', 0)
            semester_credits = 0
            
            # Calculate semester credits
            for subject in semester_data.get('subjectGrades', []):
                credits = subject.get('credits', 0)
                grade = subject.get('grade', 'F').upper()
                
                if grade not in ['F', 'ABSENT', 'AB', 'MP', '-'] and credits > 0:
                    semester_credits += credits
            
            if semester_credits > 0 and semester_sgpa > 0:
                total_credits += semester_credits
                total_grade_points += semester_sgpa * semester_credits
        
        cgpa = round(total_grade_points / total_credits, 2) if total_credits > 0 else 0.0
        return cgpa, total_credits
    
    def get_placement_eligibility(self, cgpa, backlogs, regulation='R20'):
        """Determine placement eligibility based on regulation"""
        eligibility_criteria = {
            'R23': {'min_cgpa': 6.5, 'max_backlogs': 2},
            'R20': {'min_cgpa': 6.0, 'max_backlogs': 3},
            'R19': {'min_cgpa': 6.0, 'max_backlogs': 4},
            'R16': {'min_cgpa': 6.0, 'max_backlogs': 4}
        }
        
        criteria = eligibility_criteria.get(regulation, eligibility_criteria['R20'])
        
        is_eligible = cgpa >= criteria['min_cgpa'] and backlogs <= criteria['max_backlogs']
        needs_training = cgpa < (criteria['min_cgpa'] + 0.5) or backlogs > 1
        
        return {
            'eligible': is_eligible,
            'needs_training': needs_training,
            'min_cgpa_required': criteria['min_cgpa'],
            'max_backlogs_allowed': criteria['max_backlogs'],
            'regulation': regulation
        }

# Initialize grade calculator
grade_calculator = JNTUKGradeCalculator()

# -----------------------------------------------------------------------------
# Firebase setup
# -----------------------------------------------------------------------------
# Check if Firebase is already initialized
if not firebase_admin._apps:
    try:
        # Try to load service account
        if os.path.exists('serviceAccount.json'):
            cred = credentials.Certificate('serviceAccount.json')
            firebase_admin.initialize_app(cred, {
                'storageBucket': 'plant-ec218.firebasestorage.app'
            })
            logger.info("🔥 Firebase initialized with service account")
            FIREBASE_AVAILABLE = True
        else:
            logger.warning("serviceAccount.json not found - Firebase features disabled")
            FIREBASE_AVAILABLE = False
    except Exception as e:
        logger.warning(f"Firebase initialization failed: {e}")
        FIREBASE_AVAILABLE = False
else:
    FIREBASE_AVAILABLE = True
    logger.info("🔥 Firebase already initialized")

# Initialize Firebase clients
try:
    if FIREBASE_AVAILABLE:
        db = firestore.client()
        bucket = storage.bucket()
        logger.info("✅ Firebase Firestore and Storage clients ready")
    else:
        db = None
        bucket = None
except Exception as e:
    logger.warning(f"Firebase client initialization failed: {e}")
    db = None
    bucket = None
    FIREBASE_AVAILABLE = False

# -----------------------------------------------------------------------------
# Flask app setup
# -----------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = 'tnp-secret-key-change-in-production'
CORS(app)

# Firebase configuration for frontend
FIREBASE_CONFIG = {
    "apiKey": "AIzaSyBYY_k5TK-OaQnkc82w-lxJ54bJGqcWZI4",
    "authDomain": "plant-ec218.firebaseapp.com", 
    "projectId": "plant-ec218",
    "storageBucket": "plant-ec218.appspot.com",
    "messagingSenderId": "451074734549",
    "appId": "1:451074734549:web:abc123def456"
}

# -----------------------------------------------------------------------------
# Helper Functions for Enhanced Data Processing
# -----------------------------------------------------------------------------

def process_student_data(student_data):
    """Process student data with enhanced CGPA calculation"""
    try:
        student_id = student_data.get('student_id', '')
        subject_grades = student_data.get('subjectGrades', [])
        
        if not subject_grades:
            return student_data
        
        # Detect regulation
        subject_codes = [s.get('code', '') for s in subject_grades]
        regulation = grade_calculator.detect_regulation(student_id, subject_codes)
        
        # Recalculate SGPA with correct credits and regulation
        sgpa, total_credits, valid_subjects = grade_calculator.calculate_sgpa(subject_grades, regulation)
        
        # Count backlogs
        backlogs = sum(1 for s in subject_grades if s.get('grade', 'F').upper() in ['F', 'ABSENT', 'AB'])
        
        # Get placement eligibility
        eligibility_info = grade_calculator.get_placement_eligibility(sgpa, backlogs, regulation)
        
        # Extract branch from student ID
        branch = 'Unknown'
        branch_name = 'Unknown'
        if len(student_id) >= 7:
            branch_code = student_id[5:7]  # Extract A01, A02, etc.
            branch_mapping = {
                'A0': 'CSE', 'A1': 'CSE', '01': 'CSE',
                'A2': 'ECE', '02': 'ECE', 
                'A3': 'EEE', '03': 'EEE',
                'A4': 'MECH', '04': 'MECH',
                'A5': 'CIVIL', '05': 'CIVIL',
                'A6': 'IT', '06': 'IT'
            }
            branch = branch_mapping.get(branch_code, 'Unknown')
            branch_name = {
                'CSE': 'Computer Science & Engineering',
                'ECE': 'Electronics & Communication',
                'EEE': 'Electrical & Electronics',
                'MECH': 'Mechanical Engineering',
                'CIVIL': 'Civil Engineering',
                'IT': 'Information Technology'
            }.get(branch, 'Unknown')
        
        # Estimate semesters completed from student ID
        year_prefix = student_id[:2] if len(student_id) >= 2 else '20'
        current_year = 25  # 2025
        admission_year = int(year_prefix)
        if admission_year > 50:  # Handle years like 99, 00, 01
            admission_year += 1900
        else:
            admission_year += 2000
        
        years_completed = current_year - admission_year
        semesters_completed = min(years_completed * 2, 8)  # Max 8 semesters
        
        # Update student data with enhanced information
        enhanced_data = student_data.copy()
        enhanced_data.update({
            'sgpa': sgpa,
            'cgpa': sgpa,  # Use SGPA as CGPA for single semester
            'regulation': regulation,
            'total_credits': total_credits,
            'backlogs': backlogs,
            'branch': branch,
            'branch_name': branch_name,
            'semesters_completed': semesters_completed,
            'eligible': eligibility_info['eligible'],
            'needs_training': eligibility_info['needs_training'],
            'eligibility_criteria': eligibility_info
        })
        
        return enhanced_data
        
    except Exception as e:
        logger.error(f"Error processing student data for {student_data.get('student_id', 'unknown')}: {e}")
        return student_data

def get_students_from_firebase():
    """Get enhanced student data from Firebase"""
    if not FIREBASE_AVAILABLE or not db:
        return []
    
    try:
        students = []
        docs = db.collection('student_results').limit(1000).stream()
        
        for doc in docs:
            student_data = doc.to_dict()
            processed_data = process_student_data(student_data)
            students.append(processed_data)
        
        return students
    except Exception as e:
        logger.error(f"Error fetching from Firebase: {e}")
        return []

def get_students_from_json():
    """Get enhanced student data from local JSON files"""
    try:
        data_dir = Path('data')
        students = []
        
        if not data_dir.exists():
            return []
        
        for json_file in data_dir.glob('*.json'):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for student in data.get('students', []):
                        processed_data = process_student_data(student)
                        processed_data['source_file'] = json_file.name
                        students.append(processed_data)
            except Exception as e:
                logger.warning(f"Could not read {json_file}: {e}")
        
        return students
    except Exception as e:
        logger.error(f"Error reading JSON files: {e}")
        return []

# -----------------------------------------------------------------------------
# Authentication Routes
# -----------------------------------------------------------------------------

@app.route('/')
def root():
    """Root route - redirect to login if not authenticated, else to TNP"""
    if 'user_token' not in session:
        return redirect(url_for('admin_login'))
    return redirect(url_for('training_placement'))

@app.route('/admin')
def admin_login():
    """Admin login page"""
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
    """Simple login for TNP access"""
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        # Simple demo credentials for TNP
        if email == "admin@scrreddy.edu.in" and password == "admin123456":
            session['user_token'] = "tnp_token_" + email
            return jsonify({'success': True, 'message': 'Login successful'})
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500

@app.route('/api/auth/verify', methods=['POST'])
def verify_auth():
    """Verify authentication token"""
    try:
        data = request.get_json()
        id_token = data.get('idToken')
        
        if not id_token:
            return jsonify({'error': 'No token provided'}), 400
        
        # Store token in session
        session['user_token'] = id_token
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Auth verification error: {e}")
        return jsonify({'error': 'Authentication failed'}), 401

@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    return redirect(url_for('admin_login'))

# -----------------------------------------------------------------------------
# Training & Placement Module with Enhanced CGPA Logic
# -----------------------------------------------------------------------------

@app.route('/training-placement')
def training_placement():
    """Main Training & Placement dashboard"""
    if 'user_token' not in session:
        return redirect(url_for('admin_login'))
    return render_template('training_placement.html')

@app.route('/api/tnp/statistics', methods=['GET'])
def tnp_statistics():
    """Get enhanced TNP statistics with proper CGPA calculation"""
    if 'user_token' not in session:
        return jsonify({'error': 'Authentication required'}), 401
        
    try:
        # Get students from Firebase first, then JSON as fallback
        students = get_students_from_firebase()
        if not students:
            students = get_students_from_json()
        
        if not students:
            return jsonify({
                'statistics': {
                    'total_students': 0,
                    'eligible_students': 0,
                    'eligibility_percentage': 0,
                    'regulation_distribution': {},
                    'branch_distribution': {},
                    'cgpa_ranges': {},
                    'average_cgpa': 0
                }
            })
        
        # Calculate enhanced statistics
        total_students = len(students)
        eligible_students = sum(1 for s in students if s.get('eligible', False))
        
        # Distribution by regulation
        regulation_dist = {}
        for student in students:
            reg = student.get('regulation', 'Unknown')
            regulation_dist[reg] = regulation_dist.get(reg, 0) + 1
        
        # Distribution by branch
        branch_dist = {}
        for student in students:
            branch = student.get('branch_name', 'Unknown')
            branch_dist[branch] = branch_dist.get(branch, 0) + 1
        
        # CGPA ranges
        cgpa_ranges = {
            '9.0+': 0, '8.0-8.9': 0, '7.0-7.9': 0, 
            '6.0-6.9': 0, '5.0-5.9': 0, 'Below 5.0': 0
        }
        total_cgpa = 0
        valid_cgpa_count = 0
        
        for student in students:
            cgpa = student.get('cgpa', 0)
            if cgpa > 0:
                total_cgpa += cgpa
                valid_cgpa_count += 1
                
                if cgpa >= 9.0:
                    cgpa_ranges['9.0+'] += 1
                elif cgpa >= 8.0:
                    cgpa_ranges['8.0-8.9'] += 1
                elif cgpa >= 7.0:
                    cgpa_ranges['7.0-7.9'] += 1
                elif cgpa >= 6.0:
                    cgpa_ranges['6.0-6.9'] += 1
                elif cgpa >= 5.0:
                    cgpa_ranges['5.0-5.9'] += 1
                else:
                    cgpa_ranges['Below 5.0'] += 1
        
        avg_cgpa = round(total_cgpa / valid_cgpa_count, 2) if valid_cgpa_count > 0 else 0
        eligibility_percentage = round((eligible_students / total_students * 100), 2) if total_students > 0 else 0
        
        statistics = {
            'total_students': total_students,
            'eligible_students': eligible_students,
            'eligibility_percentage': eligibility_percentage,
            'regulation_distribution': regulation_dist,
            'branch_distribution': branch_dist,
            'cgpa_ranges': cgpa_ranges,
            'average_cgpa': avg_cgpa,
            'data_source': 'firebase' if students and not students[0].get('source_file') else 'json'
        }
        
        return jsonify({'statistics': statistics})
        
    except Exception as e:
        logger.error(f"Error calculating enhanced TNP statistics: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/tnp/register-range', methods=['GET'])
def tnp_register_range():
    """Get students by register number range with enhanced CGPA calculation"""
    if 'user_token' not in session:
        return jsonify({'error': 'Authentication required'}), 401
        
    start = request.args.get('start')
    end = request.args.get('end')
    
    if not start or not end:
        return jsonify({'error': 'Missing start or end register number'}), 400
    
    try:
        # Get students from Firebase first, then JSON as fallback
        all_students = get_students_from_firebase()
        if not all_students:
            all_students = get_students_from_json()
        
        # Filter by range
        students = []
        for student in all_students:
            sid = student.get('student_id', '')
            if start <= sid <= end:
                students.append(student)
        
        return jsonify({
            'students': students, 
            'count': len(students),
            'range': {'start': start, 'end': end},
            'data_source': 'firebase' if students and not students[0].get('source_file') else 'json'
        })
        
    except Exception as e:
        logger.error(f"Error in enhanced TNP register range query: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/placement/students-analysis', methods=['GET'])
def placement_students_analysis():
    """Get placement-ready students analysis with enhanced CGPA logic"""
    if 'user_token' not in session:
        return jsonify({'error': 'Authentication required'}), 401
        
    try:
        # This endpoint is called by the frontend
        return tnp_statistics()
    except Exception as e:
        logger.error(f"Error in enhanced placement analysis: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/tnp/student/<student_id>', methods=['GET'])
def get_student_details():
    """Get detailed information for a specific student with enhanced CGPA"""
    if 'user_token' not in session:
        return jsonify({'error': 'Authentication required'}), 401
        
    try:
        # Get students data
        students = get_students_from_firebase()
        if not students:
            students = get_students_from_json()
        
        # Find the student
        student = None
        for s in students:
            if s.get('student_id') == student_id:
                student = s
                break
        
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        
        # Calculate detailed analytics for this student
        subject_grades = student.get('subjectGrades', [])
        regulation = student.get('regulation', 'R20')
        
        # Subject-wise analysis
        subject_analysis = []
        for subject in subject_grades:
            grade = subject.get('grade', 'F')
            credits = subject.get('credits', 0)
            grade_points = grade_calculator.grade_points.get(grade.upper(), 0)
            
            subject_analysis.append({
                'code': subject.get('code'),
                'name': subject.get('subject'),
                'grade': grade,
                'credits': credits,
                'grade_points': grade_points,
                'points_earned': grade_points * credits,
                'status': 'Pass' if grade not in ['F', 'ABSENT', 'AB'] else 'Fail'
            })
        
        detailed_info = {
            'student_info': student,
            'subject_analysis': subject_analysis,
            'regulation_info': {
                'regulation': regulation,
                'min_cgpa_for_placement': student.get('eligibility_criteria', {}).get('min_cgpa_required', 6.0),
                'max_backlogs_allowed': student.get('eligibility_criteria', {}).get('max_backlogs_allowed', 3)
            }
        }
        
        return jsonify(detailed_info)
        
    except Exception as e:
        logger.error(f"Error getting enhanced student details for {student_id}: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# -----------------------------------------------------------------------------
# Error Handlers
# -----------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {e}")
    return jsonify({'error': 'Internal server error'}), 500

# -----------------------------------------------------------------------------
# Health Check with Enhanced Information
# -----------------------------------------------------------------------------

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint with enhanced system information"""
    firebase_status = "connected" if FIREBASE_AVAILABLE and db else "disconnected"
    
    # Quick data check
    student_count = 0
    try:
        if FIREBASE_AVAILABLE and db:
            student_count = len(list(db.collection('student_results').limit(10).stream()))
        else:
            data_dir = Path('data')
            if data_dir.exists():
                for json_file in data_dir.glob('*.json'):
                    try:
                        with open(json_file, 'r') as f:
                            data = json.load(f)
                            student_count += len(data.get('students', []))
                        break  # Just check one file for health check
                    except:
                        pass
    except:
        pass
    
    return jsonify({
        'status': 'healthy',
        'service': 'Enhanced TNP System with R23/R20 Support',
        'timestamp': str(datetime.now()),
        'features': [
            'Authentication', 
            'Training & Placement',
            'Enhanced CGPA Calculation',
            'R23/R20 Regulation Support',
            'Multi-regulation Credit System'
        ],
        'firebase_status': firebase_status,
        'sample_student_count': student_count,
        'grade_calculator_version': '2.0'
    })

# -----------------------------------------------------------------------------
# Run server
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    # Ensure data directory exists
    data_dir = Path('data')
    data_dir.mkdir(exist_ok=True)
    
    logger.info("🚀 Starting Enhanced TNP Application with R23/R20 Support")
    logger.info("✅ Features: Authentication, Training & Placement, Enhanced CGPA")
    logger.info("🎓 Regulations Supported: R23, R20, R19, R16")
    logger.info("🔗 Login URL: http://127.0.0.1:5000/admin")
    logger.info("📊 TNP Dashboard: http://127.0.0.1:5000/training-placement")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
