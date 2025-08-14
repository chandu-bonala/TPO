"""
Production Configuration for plant-ec218 Result Analysis System
High-Performance Settings and Environment Variables
"""

import os
from datetime import timedelta

class ProductionConfig:
    """Production configuration with high performance optimizations"""
    
    # Basic Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-ultra-secure-production-key-here'
    DEBUG = False
    TESTING = False
    
    # Firebase Configuration
    FIREBASE_PROJECT_ID = "plant-ec218"
    FIREBASE_STORAGE_BUCKET = "plant-ec218.appspot.com"
    FIREBASE_AUTH_DOMAIN = "plant-ec218.firebaseapp.com"
    SERVICE_ACCOUNT_PATH = "serviceAccount.json"
    
    # Performance Optimizations
    SEND_FILE_MAX_AGE_DEFAULT = timedelta(days=365).total_seconds()  # 1 year cache
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB max file upload
    
    # Session Configuration
    SESSION_COOKIE_SECURE = True  # Enable in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    
    # JSON Configuration (Performance)
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = False
    JSON_AS_ASCII = False
    
    # Database Configuration (if using SQL)
    DATABASE_URL = os.environ.get('DATABASE_URL')
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 3600,
        'pool_size': 20,
        'max_overflow': 30,
        'pool_timeout': 30
    }
    
    # Redis Configuration (Caching)
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = REDIS_URL
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Celery Configuration (Background Tasks)
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_ACCEPT_CONTENT = ['json']
    CELERY_TIMEZONE = 'UTC'
    
    # Rate Limiting
    RATELIMIT_STORAGE_URL = REDIS_URL
    RATELIMIT_DEFAULT = "1000 per hour"
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    
    # Security Headers
    SECURITY_HEADERS = {
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block',
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'Content-Security-Policy': "default-src 'self'"
    }
    
    # File Upload Configuration
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', '/tmp/uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'xlsx', 'xls', 'csv'}
    
    # Performance Monitoring
    ENABLE_PERFORMANCE_MONITORING = True
    SENTRY_DSN = os.environ.get('SENTRY_DSN')
    
    # Compression
    COMPRESS_MIMETYPES = [
        'text/html', 'text/css', 'text/xml',
        'application/json', 'application/javascript'
    ]
    COMPRESS_LEVEL = 6
    COMPRESS_MIN_SIZE = 500

class DevelopmentConfig(ProductionConfig):
    """Development configuration"""
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    CACHE_TYPE = "SimpleCache"
    LOG_LEVEL = 'DEBUG'
    ENABLE_PERFORMANCE_MONITORING = False

class TestingConfig(ProductionConfig):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SECURE = False
    CACHE_TYPE = "SimpleCache"

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

def get_config():
    """Get configuration based on environment"""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
