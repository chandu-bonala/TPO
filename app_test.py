"""
Simplified Flask App for Testing Training & Placement Interface
"""
import os
import logging
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-key-for-testing-only')

# Enable CORS
CORS(app)

@app.route('/')
def home():
    """Home page"""
    return render_template('index.html')

@app.route('/training_placement')
def training_placement():
    """Training and placement analysis page"""
    return render_template('training_placement.html')

@app.route('/api/students/range', methods=['POST'])
def get_students_by_range():
    """Mock API endpoint for testing the interface"""
    try:
        data = request.get_json()
        start_reg = data.get('start_register_number', '')
        end_reg = data.get('end_register_number', '')
        
        # Mock student data for testing
        mock_students = [
            {
                'register_number': '22A91A0501',
                'name': 'John Doe',
                'cgpa': 8.5,
                'backlogs': 0,
                'department': 'CSE',
                'year': '3rd Year'
            },
            {
                'register_number': '22A91A0502', 
                'name': 'Jane Smith',
                'cgpa': 7.8,
                'backlogs': 1,
                'department': 'CSE',
                'year': '3rd Year'
            },
            {
                'register_number': '22A91A0503',
                'name': 'Mike Johnson',
                'cgpa': 9.2,
                'backlogs': 0,
                'department': 'CSE', 
                'year': '3rd Year'
            },
            {
                'register_number': '22A91A0504',
                'name': 'Sarah Wilson',
                'cgpa': 6.5,
                'backlogs': 2,
                'department': 'CSE',
                'year': '3rd Year'
            },
            {
                'register_number': '22A91A0505',
                'name': 'David Brown',
                'cgpa': 8.9,
                'backlogs': 0,
                'department': 'CSE',
                'year': '3rd Year'
            }
        ]
        
        return jsonify({
            'success': True,
            'students': mock_students,
            'count': len(mock_students),
            'range': {
                'start': start_reg,
                'end': end_reg
            }
        })
        
    except Exception as e:
        logger.error(f"Error in get_students_by_range: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/students/filter', methods=['POST'])
def filter_students():
    """Mock API endpoint for filtering students"""
    try:
        data = request.get_json()
        min_cgpa = float(data.get('min_cgpa', 0))
        max_backlogs = int(data.get('max_backlogs', 10))
        students = data.get('students', [])
        
        # Filter students based on criteria
        filtered_students = [
            student for student in students
            if student['cgpa'] >= min_cgpa and student['backlogs'] <= max_backlogs
        ]
        
        return jsonify({
            'success': True,
            'students': filtered_students,
            'count': len(filtered_students),
            'criteria': {
                'min_cgpa': min_cgpa,
                'max_backlogs': max_backlogs
            }
        })
        
    except Exception as e:
        logger.error(f"Error in filter_students: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Training & Placement System is running',
        'version': '1.0.0'
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    logger.info(f"Starting Training & Placement System on port {port}")
    logger.info(f"Debug mode: {debug}")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug,
        threaded=True
    )
