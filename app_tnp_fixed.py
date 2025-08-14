import os
import logging
import json
import time
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS

# -----------------------------------------------------------------------------
# Logging setup
# -----------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -----------------------------------------------------------------------------
# Flask app setup - TNP Fixed
# -----------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = 'tnp-secret-key-change-in-production'
CORS(app)

# Grade to point mapping for JNTUK
GRADE_POINTS = {
    'S': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6,
    'C+': 5, 'C': 4, 'D': 3, 'F': 0, 'MP': 0, 'ABSENT': 0, 'W': 0,
    'O': 10  # For R20 regulation
}

def calculate_student_cgpa(student_data):
    """Calculate CGPA for a student based on their subject grades across ALL semesters"""
    try:
        student_id = student_data.get('student_id', 'unknown')
        subject_grades = student_data.get('subjectGrades', [])
        if not subject_grades:
            logger.warning(f"No subject grades found for student {student_id}")
            return 0.0, 0
        
        total_points = 0
        total_credits = 0
        backlogs = 0
        
        # Group subjects by code to handle duplicates (pick best grade)
        subject_best_grades = {}
        
        logger.debug(f"Processing {len(subject_grades)} subjects for student {student_id}")
        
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
                    logger.debug(f"Student {student_id}: Updated {subject_code} from {subject_best_grades[subject_code]['grade']} to {grade}")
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
        
        logger.debug(f"Student {student_id}: Final CGPA={cgpa}, Backlogs={backlogs}, Total subjects={len(subject_best_grades)}")
        
        return cgpa, backlogs
        
    except Exception as e:
        logger.error(f"Error calculating CGPA for student {student_data.get('student_id', 'unknown')}: {e}")
        return 0.0, 0

def detect_regulation(student_id):
    """Detect regulation based on student ID"""
    try:
        if len(student_id) >= 2:
            year_prefix = student_id[:2]
            year = int(year_prefix)
            if year >= 23:
                return 'R23'
            elif year >= 20:
                return 'R20'
            elif year >= 17:
                return 'R17'
            else:
                return 'R16'
    except:
        pass
    return 'R20'  # Default

def load_all_students_data():
    """Load and process all student data with proper CGPA calculation - consolidated by student ID"""
    data_dir = Path('data')
    student_consolidated = {}  # Dictionary to consolidate all semester data per student
    
    if not data_dir.exists():
        logger.warning("Data directory not found")
        return []
    
    for json_file in data_dir.glob('*.json'):
        try:
            logger.info(f"Loading data from {json_file.name}")
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                students = data.get('students', [])
                logger.info(f"Found {len(students)} students in {json_file.name}")
                
                for student in students:
                    student_id = student.get('student_id', '')
                    if not student_id:
                        continue
                    
                    # If student already exists, merge their subject data
                    if student_id in student_consolidated:
                        # Merge subject grades from all semesters
                        existing_grades = student_consolidated[student_id].get('subjectGrades', [])
                        new_grades = student.get('subjectGrades', [])
                        student_consolidated[student_id]['subjectGrades'] = existing_grades + new_grades
                    else:
                        # First time seeing this student - add all their data
                        student_consolidated[student_id] = student.copy()
                        
                        # Add branch info from student ID
                        if len(student_id) >= 7:
                            branch_code = student_id[5:7]
                            branch_mapping = {
                                'A1': 'Computer Science',
                                'A2': 'Information Technology', 
                                'A3': 'Electronics & Communication',
                                'A4': 'Electrical',
                                'A5': 'Mechanical',
                                'A6': 'Civil',
                                'A7': 'Chemical',
                                'A8': 'Biotechnology'
                            }
                            student_consolidated[student_id]['branch'] = branch_code
                            student_consolidated[student_id]['branch_name'] = branch_mapping.get(branch_code, f'Branch {branch_code}')
                    
        except Exception as e:
            logger.error(f"Error loading {json_file}: {e}")
            continue
    
    # Now calculate overall CGPA and backlogs for each consolidated student
    final_students = []
    for student_id, student_data in student_consolidated.items():
        # Calculate correct CGPA and backlogs from ALL semesters combined
        cgpa, backlogs = calculate_student_cgpa(student_data)
        regulation = detect_regulation(student_id)
        
        # Update student data with calculated values
        student_data['cgpa'] = cgpa
        student_data['backlogs'] = backlogs
        student_data['regulation'] = regulation
        student_data['eligible'] = cgpa >= 6.0 and backlogs <= 5  # Basic eligibility criteria
        student_data['needs_training'] = cgpa < 7.0 or backlogs > 0
        
        final_students.append(student_data)
    
    logger.info(f"Total consolidated students: {len(final_students)}")
    return final_students

# Cache for students data
students_cache = None
cache_timestamp = None

def get_students_data():
    """Get students data with caching"""
    global students_cache, cache_timestamp
    
    current_time = time.time()
    if students_cache is None or (current_time - cache_timestamp > 300):  # 5 minute cache
        logger.info("Loading fresh student data...")
        students_cache = load_all_students_data()
        cache_timestamp = current_time
        logger.info(f"Cached {len(students_cache)} consolidated students")
    
    return students_cache

def clear_cache():
    """Clear the students cache to force reload"""
    global students_cache, cache_timestamp
    students_cache = None
    cache_timestamp = None
    logger.info("Students cache cleared")

# -----------------------------------------------------------------------------
# Routes
# -----------------------------------------------------------------------------

@app.route('/')
def root():
    """Root route - go to TNP directly"""
    return redirect(url_for('training_placement'))

@app.route('/training-placement')
def training_placement():
    """Training and placement analysis page"""
    return render_template('tnp_simple.html')

@app.route('/api/tnp/register-range')
def get_students_by_register_range():
    """Get students by register number range with proper CGPA calculation"""
    try:
        start_reg = request.args.get('start', '').strip().upper()
        end_reg = request.args.get('end', '').strip().upper()
        
        if not start_reg or not end_reg:
            return jsonify({'error': 'Start and end register numbers are required'}), 400
        
        # Load all students
        all_students = get_students_data()
        
        # Filter by register range
        filtered_students = []
        for student in all_students:
            student_id = student.get('student_id', '').upper()
            if start_reg <= student_id <= end_reg:
                filtered_students.append(student)
        
        # Sort by student ID
        filtered_students.sort(key=lambda x: x.get('student_id', ''))
        
        # Calculate statistics
        total = len(filtered_students)
        eligible = len([s for s in filtered_students if s.get('eligible', False)])
        avg_cgpa = sum(s.get('cgpa', 0) for s in filtered_students) / total if total > 0 else 0
        zero_backlogs = len([s for s in filtered_students if s.get('backlogs', 0) == 0])
        
        logger.info(f"Found {total} students in range {start_reg} to {end_reg}")
        
        return jsonify({
            'success': True,
            'students': filtered_students,
            'count': total,
            'statistics': {
                'total': total,
                'eligible': eligible,
                'avg_cgpa': round(avg_cgpa, 2),
                'zero_backlogs': zero_backlogs
            },
            'range': {
                'start': start_reg,
                'end': end_reg
            }
        })
        
    except Exception as e:
        logger.error(f"Error in get_students_by_register_range: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tnp/statistics')
def get_tnp_statistics():
    """Get overall TNP statistics"""
    try:
        all_students = get_students_data()
        
        total = len(all_students)
        eligible = len([s for s in all_students if s.get('eligible', False)])
        avg_cgpa = sum(s.get('cgpa', 0) for s in all_students) / total if total > 0 else 0
        zero_backlogs = len([s for s in all_students if s.get('backlogs', 0) == 0])
        
        # Branch distribution
        branch_dist = {}
        regulation_dist = {}
        for student in all_students:
            branch = student.get('branch_name', 'Unknown')
            regulation = student.get('regulation', 'Unknown')
            branch_dist[branch] = branch_dist.get(branch, 0) + 1
            regulation_dist[regulation] = regulation_dist.get(regulation, 0) + 1
        
        return jsonify({
            'total_students': total,
            'eligible_students': eligible,
            'eligibility_percentage': round((eligible / total * 100) if total > 0 else 0, 2),
            'avg_cgpa': round(avg_cgpa, 2),
            'zero_backlogs': zero_backlogs,
            'branch_distribution': branch_dist,
            'regulation_distribution': regulation_dist,
            'data_source': 'local_files'
        })
        
    except Exception as e:
        logger.error(f"Error calculating statistics: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/clear-cache')
def clear_cache_endpoint():
    """Clear the students cache"""
    clear_cache()
    return jsonify({
        'success': True,
        'message': 'Cache cleared successfully'
    })

@app.route('/health')
def health_check():
    """Health check endpoint"""
    students_count = len(get_students_data())
    return jsonify({
        'status': 'healthy',
        'message': 'TNP System is running',
        'students_loaded': students_count,
        'version': '2.0.0'
    })

if __name__ == '__main__':
    logger.info("🚀 Starting TNP Fixed System...")
    
    # Warm up cache
    students_count = len(get_students_data())
    logger.info(f"✅ Loaded {students_count} students with corrected CGPA calculations")
    
    logger.info("🌐 TNP Fixed System ready at http://127.0.0.1:5000")
    logger.info("📊 TNP Dashboard: http://127.0.0.1:5000/training-placement")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )
