# TNP Result Analysis System

A comprehensive Training and Placement (TNP) result analysis system for educational institutions.

## Features

- 🔐 **Authentication & Access Control**: Secure login system with Firebase authentication
- 📊 **TNP Analytics**: Comprehensive placement analysis with CGPA filtering
- 🎓 **CGPA Calculator**: Support for R23 and R20 JNTUK regulations
- 🔍 **Advanced Filtering**: Filter students by CGPA, backlogs, and register number ranges
- ☁️ **Cloud Ready**: Firebase integration with Google Cloud deployment support
- 🐳 **Docker Support**: Containerized deployment for easy scaling

## Tech Stack

- **Backend**: Python Flask
- **Database**: Firebase Firestore
- **Authentication**: Firebase Auth
- **Frontend**: HTML, CSS, JavaScript
- **Deployment**: Google Cloud Platform, Docker
- **Storage**: Firebase Storage

## Quick Start

### Local Development

1. **Clone the repository**:
   ```bash
   git clone https://github.com/mjeshwanth/tnp-result-analysis.git
   cd tnp-result-analysis
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Firebase**:
   - Add your `serviceAccount.json` file
   - Update Firebase configuration in `firebase_config.py`

4. **Run the application**:
   ```bash
   python app_tnp_only.py
   ```

### Docker Deployment

1. **Build Docker image**:
   ```bash
   docker build -t tnp-system .
   ```

2. **Run container**:
   ```bash
   docker run -p 8080:8080 tnp-system
   ```

### Google Cloud Deployment

1. **Using App Engine**:
   ```bash
   gcloud app deploy app.yaml
   ```

2. **Using Cloud Run**:
   ```bash
   gcloud run deploy tnp-system --source .
   ```

## Configuration

### Environment Variables

- `FLASK_ENV`: Set to `production` for production deployment
- `PORT`: Port number for the application (default: 8080)

### Firebase Setup

1. Create a Firebase project
2. Enable Firestore database
3. Generate service account key
4. Save as `serviceAccount.json` in the root directory

## File Structure

```
├── app_tnp_only.py          # Main TNP application
├── main.py                  # Production entry point
├── cgpa_calculator.py       # CGPA calculation logic
├── auth.py                  # Authentication handlers
├── config.py                # Configuration settings
├── Dockerfile               # Docker configuration
├── app.yaml                 # Google App Engine config
├── requirements.txt         # Python dependencies
├── templates/               # HTML templates
├── static/                  # CSS, JS, images
└── serviceAccount.json      # Firebase credentials
```

## Features Overview

### TNP Dashboard
- Student placement analysis
- CGPA-based filtering (≥ threshold)
- Backlog filtering (≤ threshold)
- Register number range filtering
- Export functionality

### CGPA Calculator
- **R23 Regulation**: Latest JNTUK grading system
- **R20 Regulation**: Previous JNTUK grading system
- Automatic grade point calculation
- Semester-wise CGPA computation

### Authentication
- Firebase-based secure authentication
- Role-based access control
- Session management

## Deployment Options

### 1. Google Cloud App Engine
- Automatic scaling
- HTTPS enabled
- No server management
- Pay-per-use pricing

### 2. Google Cloud Run
- Containerized deployment
- Serverless container platform
- Auto-scaling to zero
- Pay-per-request

### 3. Docker
- Portable deployment
- Consistent environments
- Easy scaling
- Works on any cloud platform

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support and questions:
- Create an issue in the repository
- Email: dexgenlabs@gmail.com

## Acknowledgments

- JNTUK for grading system specifications
- Firebase for backend services
- Google Cloud Platform for hosting

---

**Made with ❤️ for educational institutions**
# TPO
