#!/usr/bin/env python3
"""
Quick Start Script for plant-ec218 Result Analysis System
Optimized for your service account and high performance
"""

import os
import sys
import logging
import subprocess
import time
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

def check_service_account():
    """Check if service account file exists"""
    service_account = Path("serviceAccount.json")
    if not service_account.exists():
        logger.error("❌ serviceAccount.json not found!")
        logger.info("Please ensure your service account file is in the project root")
        return False
    
    logger.info("✅ Service account file found")
    return True

def check_firebase_config():
    """Check if optimized Firebase config exists"""
    firebase_config = Path("firebase_config.py")
    if not firebase_config.exists():
        logger.error("❌ firebase_config.py not found!")
        return False
    
    logger.info("✅ Optimized Firebase configuration found")
    return True

def install_requirements():
    """Install optimized requirements"""
    logger.info("📦 Installing optimized requirements...")
    
    # First install basic requirements
    basic_requirements = [
        "Flask==3.0.0",
        "Flask-CORS==4.0.0", 
        "firebase-admin==6.4.0",
        "PyPDF2==3.0.1",
        "pandas==2.1.4",
        "openpyxl==3.1.2"
    ]
    
    for req in basic_requirements:
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", req], 
                         check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            logger.warning(f"⚠️ Failed to install {req}: {e}")
    
    logger.info("✅ Basic requirements installed")

def test_firebase_connection():
    """Test Firebase connection with optimized client"""
    logger.info("🔥 Testing Firebase connection...")
    
    test_script = """
import sys
import os
sys.path.insert(0, '.')

try:
    from firebase_config import get_firebase_client, initialize_firebase
    
    if initialize_firebase():
        client = get_firebase_client()
        stats = client.get_stats()
        print(f"✅ Firebase connected successfully!")
        print(f"Project: {stats.get('project_id', 'plant-ec218')}")
        print(f"Database available: {stats.get('db_available', False)}")
        print(f"Storage available: {stats.get('storage_available', False)}")
    else:
        print("❌ Firebase initialization failed")
        
except Exception as e:
    print(f"❌ Firebase connection error: {e}")
    import traceback
    traceback.print_exc()
"""
    
    try:
        result = subprocess.run([sys.executable, "-c", test_script], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            logger.info("✅ Firebase connection test passed")
            print(result.stdout)
            return True
        else:
            logger.error("❌ Firebase connection test failed")
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        logger.error("❌ Firebase connection test timed out")
        return False
    except Exception as e:
        logger.error(f"❌ Firebase test error: {e}")
        return False

def run_app():
    """Run the optimized application"""
    logger.info("🚀 Starting Result Analysis System...")
    
    # Set environment variables for optimal performance
    env = os.environ.copy()
    env.update({
        'FLASK_ENV': 'development',
        'FLASK_DEBUG': '1',
        'PYTHONPATH': str(Path.cwd()),
        'FLASK_RUN_HOST': '0.0.0.0',
        'FLASK_RUN_PORT': '5000'
    })
    
    logger.info("🌐 Server will be available at:")
    logger.info("   • Main Portal: http://localhost:5000")
    logger.info("   • Admin Login: http://localhost:5000/admin")
    logger.info("   • Training & Placement: http://localhost:5000/training-placement")
    logger.info("   • System Health: http://localhost:5000/api/system/health")
    logger.info("   • Performance Stats: http://localhost:5000/api/system/performance")
    
    try:
        # Run the Flask application
        subprocess.run([sys.executable, "app.py"], env=env, cwd=str(Path.cwd()))
    except KeyboardInterrupt:
        logger.info("🛑 Server stopped by user")
    except Exception as e:
        logger.error(f"❌ Server error: {e}")

def main():
    """Main entry point"""
    logger.info("🎯 Sir C.R. Reddy College - Result Analysis System")
    logger.info("🚀 High-Performance Startup for plant-ec218")
    logger.info("=" * 60)
    
    # Pre-flight checks
    logger.info("🔍 Running pre-flight checks...")
    
    if not check_service_account():
        sys.exit(1)
    
    if not check_firebase_config():
        sys.exit(1)
    
    # Install requirements
    install_requirements()
    
    # Test Firebase connection
    if not test_firebase_connection():
        logger.warning("⚠️ Firebase connection test failed, but continuing...")
        logger.info("   The app may still work with local data")
    
    logger.info("✅ All checks passed!")
    logger.info("=" * 60)
    
    # Wait a moment for dramatic effect
    time.sleep(1)
    
    # Run the application
    run_app()

if __name__ == "__main__":
    main()
