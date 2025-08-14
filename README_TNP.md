# 🎓 Training & Placement Cell - Student Management System

## 🚀 Overview

This is a **simplified Training & Placement (TNP) system** for **Sir C.R. Reddy College** with only essential features:

1. **Authentication & Access Control**
2. **Training & Placement Module**

All other features (PDF processing, notice management, etc.) have been removed to focus solely on TNP operations.

## 🔐 Access Credentials

- **URL**: `http://127.0.0.1:5000/admin`
- **Email**: `admin@scrreddy.edu.in`
- **Password**: `admin123456`

## 🎯 Available Features

### 1. Authentication System
- Secure login with session management
- Admin access control
- Automatic redirects to TNP dashboard after login

### 2. Training & Placement Dashboard
- **Student Register Range Queries**: Search students by ID ranges
- **Placement Statistics**: Real-time analytics and eligibility tracking
- **Student Analysis**: Filter by SGPA, year, semester
- **Export Functionality**: Download student data in JSON/CSV formats
- **Eligibility Tracking**: Students with SGPA ≥ 6.0 for placements

## 🛠 Technical Stack

- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, JavaScript
- **Data Storage**: Local JSON files
- **Dependencies**: Flask, Flask-CORS

## 📊 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `GET /logout` - User logout

### TNP Operations
- `GET /api/tnp/statistics` - Get placement statistics
- `GET /api/tnp/register-range` - Query students by ID range
- `GET /api/tnp/all-students` - Get all students with filters
- `GET /api/tnp/export` - Export student data

### System
- `GET /api/health` - Health check

## 🚀 How to Run

### Prerequisites
```bash
pip install Flask==2.3.3 Flask-CORS==4.0.0
```

### Start the Application
```bash
python app_tnp_only.py
```

### Access the System
1. Open browser and go to: `http://127.0.0.1:5000/admin`
2. Login with provided credentials
3. You'll be redirected to the TNP dashboard automatically

## 📁 Data Structure

The system reads student data from JSON files in the `data/` directory. Sample structure:

```json
{
  "metadata": {
    "format": "autonomous",
    "exam_type": "regular",
    "total_students": 5
  },
  "students": [
    {
      "student_id": "21B81A0101",
      "year": "4 Year",
      "semester": "Semester 8", 
      "sgpa": 8.5,
      "subjectGrades": [...]
    }
  ]
}
```

## 🎯 TNP Features in Detail

### Student Eligibility Analysis
- Automatically calculates placement eligibility (SGPA ≥ 6.0)
- Shows eligibility percentage across all students
- Provides SGPA distribution charts

### Register Range Queries
```
Example: Search students from 21B81A0101 to 21B81A0150
Returns: All students within that ID range with their details
```

### Statistics Dashboard
- Total students count
- Placement eligible students
- Year-wise distribution
- Semester-wise distribution
- SGPA range analysis

### Export Capabilities
- Export eligible students list
- Filter by minimum SGPA requirements
- JSON and CSV format support

## 🔧 Configuration

### File Locations
- **Application**: `app_tnp_only.py`
- **Data Directory**: `data/`
- **Templates**: `templates/`
- **Static Files**: `static/`

### Customization
- Modify SGPA eligibility criteria in the statistics functions
- Add new filter options in the API endpoints
- Customize the frontend dashboard as needed

## 🧪 Testing

Run the test script to verify functionality:
```bash
python test_tnp.py
```

This will test:
- Health check endpoint
- Authentication system
- TNP statistics API
- Register range queries

## 🏆 Success Indicators

The application is working correctly when you see:
- ✅ Server starts on `http://127.0.0.1:5000`
- ✅ Login page loads without errors
- ✅ Authentication succeeds with valid credentials
- ✅ TNP dashboard displays student statistics
- ✅ API endpoints return proper JSON responses

## 📞 Support

For issues or questions:
1. Check the server logs for error messages
2. Verify data files exist in the `data/` directory
3. Ensure proper JSON format in data files
4. Check browser console for frontend errors

---

**Status**: ✅ Application Running Successfully  
**Last Updated**: August 13, 2025  
**Version**: TNP-Only v1.0
