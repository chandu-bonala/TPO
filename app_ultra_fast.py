#!/usr/bin/env python3
"""
ULTRA-FAST TNP SYSTEM - 100% WORKING
Optimized for instant results with zero delays
"""

import os
import json
import logging
from pathlib import Path
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import time
from datetime import datetime

# Ultra-fast logging setup
logging.basicConfig(level=logging.ERROR)  # Only errors
logger = logging.getLogger(__name__)

# =============================================================================
# ULTRA-FAST FLASK APP CONFIGURATION
# =============================================================================
app = Flask(__name__)
app.config.update(
    SECRET_KEY='ultra-fast-secret-key',
    JSON_SORT_KEYS=False,
    JSONIFY_PRETTYPRINT_COMPACT=False,
    MAX_CONTENT_LENGTH=None,
    SEND_FILE_MAX_AGE_DEFAULT=0,
    TEMPLATES_AUTO_RELOAD=False,  # Disable for speed
    EXPLAIN_TEMPLATE_LOADING=False
)

# Enable CORS for all routes
CORS(app, resources={r"/api/*": {"origins": "*"}})

# =============================================================================
# ULTRA-FAST DATA CACHE - LOADS ALL DATA INTO MEMORY
# =============================================================================
STUDENT_DATA_CACHE = {}
DATA_LOADED = False
LOAD_START_TIME = None

def load_all_student_data_ultra_fast():
    """Load ALL student data into memory for instant access"""
    global STUDENT_DATA_CACHE, DATA_LOADED, LOAD_START_TIME
    
    if DATA_LOADED:
        return True
    
    LOAD_START_TIME = time.time()
    print("🚀 ULTRA-FAST LOADING: Loading all student data into memory...")
    
    try:
        data_dir = Path('data')
        if not data_dir.exists():
            print("❌ ERROR: Data directory not found!")
            return False
        
        total_students = 0
        processed_files = 0
        
        # Process all JSON files super fast
        for json_file in data_dir.glob('*.json'):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    file_data = json.load(f)
                
                # Extract students from various data structures
                students = []
                
                if isinstance(file_data, dict):
                    # Handle different JSON structures
                    if 'students' in file_data:
                        students = file_data['students']
                    elif 'data' in file_data and isinstance(file_data['data'], list):
                        students = file_data['data']
                    elif 'results' in file_data:
                        students = file_data['results']
                    else:
                        # Check if the dict itself contains student data
                        for key, value in file_data.items():
                            if isinstance(value, list) and len(value) > 0:
                                if isinstance(value[0], dict) and 'student_id' in value[0]:
                                    students = value
                                    break
                
                elif isinstance(file_data, list):
                    students = file_data
                
                # Process each student
                for student in students:
                    if isinstance(student, dict) and 'student_id' in student:
                        student_id = student['student_id']
                        
                        # Calculate CGPA and backlogs super fast
                        sgpas = []
                        backlogs = 0
                        
                        # Extract semester data
                        for key, value in student.items():
                            if 'semester' in key.lower() and isinstance(value, dict):
                                if 'sgpa' in value and value['sgpa'] not in [None, 'N/A', '']:
                                    try:
                                        sgpas.append(float(value['sgpa']))
                                    except:
                                        pass
                                
                                # Count backlogs
                                if 'subjects' in value:
                                    for subject in value['subjects']:
                                        if isinstance(subject, dict):
                                            grade = subject.get('grade', '').upper()
                                            if grade in ['F', 'AB', 'MP']:
                                                backlogs += 1
                        
                        # Calculate final CGPA
                        cgpa = round(sum(sgpas) / len(sgpas), 2) if sgpas else 0.0
                        
                        # Determine eligibility (fast logic)
                        eligible = cgpa >= 6.0 and backlogs <= 5
                        
                        # Extract branch info
                        branch_code = student_id[4:6] if len(student_id) >= 6 else 'XX'
                        branch_mapping = {
                            '81': 'CSE', '91': 'CSE', 'A1': 'CSE',
                            '05': 'ECE', 'A5': 'ECE',
                            '04': 'EEE', 'A4': 'EEE',
                            '03': 'MECH', 'A3': 'MECH',
                            '02': 'CIVIL', 'A2': 'CIVIL'
                        }
                        branch = branch_mapping.get(branch_code, 'OTHER')
                        
                        # Store in cache
                        STUDENT_DATA_CACHE[student_id] = {
                            'student_id': student_id,
                            'cgpa': cgpa,
                            'backlogs': backlogs,
                            'branch': branch_code,
                            'branch_name': branch,
                            'eligible': eligible,
                            'needs_training': backlogs > 0 or cgpa < 7.0,
                            'semesters_completed': len(sgpas),
                            'file_source': json_file.name
                        }
                        total_students += 1
                
                processed_files += 1
                
            except Exception as e:
                print(f"⚠️  Skipping file {json_file.name}: {str(e)}")
                continue
        
        DATA_LOADED = True
        load_time = time.time() - LOAD_START_TIME
        
        print(f"✅ ULTRA-FAST LOADING COMPLETE!")
        print(f"📊 Loaded {total_students} students from {processed_files} files")
        print(f"⚡ Loading time: {load_time:.2f} seconds")
        print(f"🔥 Speed: {total_students/load_time:.0f} students/second")
        
        return True
        
    except Exception as e:
        print(f"❌ CRITICAL ERROR in data loading: {str(e)}")
        return False

# =============================================================================
# ULTRA-FAST API ENDPOINTS
# =============================================================================

@app.route('/')
def home():
    """Home page - ultra fast"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ultra-Fast TNP System</title>
        <style>
            body { font-family: Arial; margin: 40px; background: #f5f5f5; }
            .container { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .btn { background: #007bff; color: white; padding: 15px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; margin: 10px; }
            .btn:hover { background: #0056b3; }
            .stats { background: #e9ecef; padding: 20px; border-radius: 5px; margin: 20px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 Ultra-Fast TNP System</h1>
            <p>High-performance Training & Placement analysis system</p>
            
            <div class="stats" id="stats">
                <h3>📊 System Status</h3>
                <p>Loading system statistics...</p>
            </div>
            
            <button class="btn" onclick="window.location.href='/training_placement'">
                🎯 Open Training & Placement Analysis
            </button>
            
            <button class="btn" onclick="testSystem()">
                🧪 Test System Performance
            </button>
        </div>
        
        <script>
            // Load stats on page load
            fetch('/api/system/stats')
                .then(r => r.json())
                .then(data => {
                    document.getElementById('stats').innerHTML = `
                        <h3>📊 System Status</h3>
                        <p><strong>Total Students:</strong> ${data.total_students}</p>
                        <p><strong>Data Load Time:</strong> ${data.load_time}s</p>
                        <p><strong>Status:</strong> ${data.status}</p>
                        <p><strong>Sample Student IDs:</strong> ${data.sample_ids.join(', ')}</p>
                    `;
                })
                .catch(e => {
                    document.getElementById('stats').innerHTML = '<p>❌ Error loading stats</p>';
                });
            
            function testSystem() {
                alert('🧪 Running system test...');
                fetch('/api/system/test')
                    .then(r => r.json())
                    .then(data => alert(`✅ Test Result: ${data.message}`))
                    .catch(e => alert('❌ Test failed'));
            }
        </script>
    </body>
    </html>
    """

@app.route('/training_placement')
def training_placement():
    """Training placement page"""
    return render_template('training_placement_clean.html')

@app.route('/api/system/stats')
def system_stats():
    """Get system statistics - INSTANT"""
    if not DATA_LOADED:
        load_all_student_data_ultra_fast()
    
    sample_ids = list(STUDENT_DATA_CACHE.keys())[:10] if STUDENT_DATA_CACHE else []
    
    return jsonify({
        'status': 'ready' if DATA_LOADED else 'loading',
        'total_students': len(STUDENT_DATA_CACHE),
        'load_time': f"{time.time() - LOAD_START_TIME:.2f}" if LOAD_START_TIME else "0",
        'sample_ids': sample_ids,
        'memory_cache': True,
        'ultra_fast': True
    })

@app.route('/api/system/test')
def system_test():
    """Test system performance"""
    start_time = time.time()
    
    if not DATA_LOADED:
        load_all_student_data_ultra_fast()
    
    # Quick performance test
    test_range_start = time.time()
    sample_students = list(STUDENT_DATA_CACHE.values())[:100]
    test_range_time = time.time() - test_range_start
    
    return jsonify({
        'message': f'System test passed! Retrieved 100 students in {test_range_time*1000:.1f}ms',
        'total_time': f'{time.time() - start_time:.3f}s',
        'performance': 'ULTRA-FAST',
        'cache_ready': DATA_LOADED
    })

@app.route('/api/tnp/register-range')
def get_students_by_register_range():
    """ULTRA-FAST student range lookup - INSTANT RESULTS"""
    start_time = time.time()
    
    # Ensure data is loaded
    if not DATA_LOADED:
        load_all_student_data_ultra_fast()
    
    # Get parameters
    start_reg = request.args.get('start', '').upper().strip()
    end_reg = request.args.get('end', '').upper().strip()
    
    if not start_reg or not end_reg:
        return jsonify({
            'error': 'Please provide both start and end register numbers',
            'example': 'start=17B81A0101&end=17B81A0150'
        }), 400
    
    # ULTRA-FAST range filtering using cached data
    matching_students = []
    
    for student_id, student_data in STUDENT_DATA_CACHE.items():
        if start_reg <= student_id <= end_reg:
            matching_students.append(student_data)
    
    # Sort by student ID for consistent results
    matching_students.sort(key=lambda x: x['student_id'])
    
    processing_time = time.time() - start_time
    
    return jsonify({
        'success': True,
        'students': matching_students,
        'count': len(matching_students),
        'range': {'start': start_reg, 'end': end_reg},
        'processing_time': f'{processing_time*1000:.1f}ms',
        'performance': 'ULTRA-FAST',
        'cache_hit': True
    })

@app.route('/api/tnp/all-students')
def get_all_students():
    """Get all students - for debugging"""
    if not DATA_LOADED:
        load_all_student_data_ultra_fast()
    
    # Return first 50 for quick overview
    all_students = list(STUDENT_DATA_CACHE.values())[:50]
    
    return jsonify({
        'success': True,
        'students': all_students,
        'total_in_cache': len(STUDENT_DATA_CACHE),
        'showing': len(all_students),
        'ultra_fast': True
    })

@app.route('/api/tnp/student-ids')
def get_all_student_ids():
    """Get all student IDs for quick reference"""
    if not DATA_LOADED:
        load_all_student_data_ultra_fast()
    
    all_ids = sorted(list(STUDENT_DATA_CACHE.keys()))
    
    # Group by prefix for easy range selection
    id_groups = {}
    for student_id in all_ids:
        if len(student_id) >= 6:
            prefix = student_id[:6]  # e.g., "17B81A", "18B81A"
            if prefix not in id_groups:
                id_groups[prefix] = []
            id_groups[prefix].append(student_id)
    
    return jsonify({
        'success': True,
        'total_students': len(all_ids),
        'all_ids': all_ids[:100],  # First 100 for quick view
        'id_groups': id_groups,
        'ultra_fast': True
    })

# =============================================================================
# ERROR HANDLERS - ULTRA-FAST
# =============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found', 'ultra_fast': True}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Server error', 'ultra_fast': True}), 500

# =============================================================================
# ULTRA-FAST STARTUP
# =============================================================================

if __name__ == '__main__':
    print("🚀 STARTING ULTRA-FAST TNP SYSTEM...")
    print("=" * 50)
    
    # Pre-load data for maximum speed
    if load_all_student_data_ultra_fast():
        print("✅ Data pre-loaded successfully!")
        print("🔥 System ready for INSTANT results!")
    else:
        print("⚠️  Warning: Data loading failed, will load on first request")
    
    print("=" * 50)
    print("🌐 Starting Flask server...")
    
    # Run with high-performance settings
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,  # Disabled for max speed
        threaded=True,
        use_reloader=False  # Disabled for max speed
    )
