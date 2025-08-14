#!/usr/bin/env python3
"""
Enhanced Configuration Module for TNP Result Analysis System
Version: 2.0 - Optimized with Environment-based Configuration
"""

import os
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class DatabaseConfig:
    """Database configuration settings"""
    firebase_credentials_path: str = "serviceAccount.json"
    firebase_storage_bucket: str = "plant-ec218.firebasestorage.app"
    firestore_collection: str = "student_results"
    connection_pool_size: int = 10
    retry_attempts: int = 3
    retry_delay: float = 1.0
    query_timeout: int = 30
    batch_size: int = 100

@dataclass
class CacheConfig:
    """Cache configuration settings"""
    enabled: bool = True
    max_size: int = 1000
    default_ttl: int = 300  # 5 minutes
    student_data_ttl: int = 180  # 3 minutes for dynamic data
    statistics_ttl: int = 600  # 10 minutes for statistics
    local_data_ttl: int = 600  # 10 minutes for local file data

@dataclass
class PerformanceConfig:
    """Performance optimization settings"""
    enable_monitoring: bool = True
    slow_request_threshold: float = 2.0  # seconds
    max_concurrent_requests: int = 50
    request_timeout: int = 30
    enable_compression: bool = True
    pagination_size: int = 100
    batch_processing_size: int = 50

@dataclass
class SecurityConfig:
    """Security configuration settings"""
    session_timeout: int = 7200  # 2 hours
    max_login_attempts: int = 5
    lockout_duration: int = 300  # 5 minutes
    enable_rate_limiting: bool = True
    secure_cookies: bool = True
    csrf_protection: bool = True
    allowed_origins: list = field(default_factory=lambda: [
        "http://localhost:3000",
        "http://127.0.0.1:5000",
        "https://plant-ec218.uc.r.appspot.com"
    ])

@dataclass
class LoggingConfig:
    """Logging configuration settings"""
    level: str = "INFO"
    file_path: str = "logs/tnp_system.log"
    max_file_size: int = 10485760  # 10MB
    backup_count: int = 5
    enable_console: bool = True
    enable_file: bool = True
    format: str = "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"

@dataclass
class CGPAConfig:
    """CGPA calculation configuration"""
    default_regulation: str = "R20"
    auto_detect_regulation: bool = True
    strict_validation: bool = True
    default_credits: Dict[str, int] = field(default_factory=lambda: {
        "R23": 3,
        "R20": 3,
        "R19": 4,
        "R16": 4
    })
    grade_normalization: bool = True
    enable_credit_estimation: bool = True

@dataclass
class APIConfig:
    """API configuration settings"""
    enable_swagger: bool = False  # Disabled in production
    max_response_size: int = 5242880  # 5MB
    enable_cors: bool = True
    api_version: str = "v2"
    rate_limit_per_minute: int = 100
    enable_api_keys: bool = False

@dataclass
class SystemConfig:
    """Main system configuration class"""
    # Environment
    environment: str = field(default_factory=lambda: os.getenv('FLASK_ENV', 'development'))
    debug: bool = field(default_factory=lambda: os.getenv('FLASK_ENV', 'development') == 'development')
    secret_key: str = field(default_factory=lambda: os.getenv('SECRET_KEY', 'dev-key-change-in-production'))
    
    # Server settings
    host: str = field(default_factory=lambda: os.getenv('HOST', '127.0.0.1'))
    port: int = field(default_factory=lambda: int(os.getenv('PORT', '5000')))
    
    # Component configurations
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    cgpa: CGPAConfig = field(default_factory=CGPAConfig)
    api: APIConfig = field(default_factory=APIConfig)
    
    def __post_init__(self):
        """Post-initialization configuration adjustments"""
        # Adjust settings based on environment
        if self.environment == 'production':
            self._configure_for_production()
        elif self.environment == 'testing':
            self._configure_for_testing()
        else:
            self._configure_for_development()
    
    def _configure_for_production(self):
        """Configure settings for production environment"""
        self.debug = False
        self.security.secure_cookies = True
        self.security.csrf_protection = True
        self.api.enable_swagger = False
        self.logging.level = "WARNING"
        self.cache.enabled = True
        self.performance.enable_monitoring = True
        self.performance.enable_compression = True
        
        # Increase timeouts and limits for production
        self.database.connection_pool_size = 20
        self.cache.max_size = 2000
        self.performance.max_concurrent_requests = 100
        
        # Enhanced security
        self.security.max_login_attempts = 3
        self.security.lockout_duration = 600  # 10 minutes
    
    def _configure_for_testing(self):
        """Configure settings for testing environment"""
        self.debug = True
        self.security.secure_cookies = False
        self.security.csrf_protection = False
        self.cache.enabled = False  # Disable cache for testing
        self.logging.level = "DEBUG"
        
        # Faster timeouts for testing
        self.database.query_timeout = 10
        self.cache.default_ttl = 60
        self.security.session_timeout = 300  # 5 minutes
    
    def _configure_for_development(self):
        """Configure settings for development environment"""
        self.debug = True
        self.security.secure_cookies = False
        self.security.csrf_protection = False
        self.api.enable_swagger = True
        self.logging.level = "DEBUG"
        self.logging.enable_console = True
        
        # Relaxed settings for development
        self.security.max_login_attempts = 10
        self.security.lockout_duration = 60  # 1 minute
        self.performance.slow_request_threshold = 5.0

class ConfigManager:
    """Configuration manager with environment variable support"""
    
    def __init__(self):
        self._config = None
        self._load_config()
    
    def _load_config(self):
        """Load configuration with environment variable overrides"""
        self._config = SystemConfig()
        
        # Override with environment variables
        self._apply_env_overrides()
        
        # Validate configuration
        self._validate_config()
        
        # Setup logging based on configuration
        self._setup_logging()
    
    def _apply_env_overrides(self):
        """Apply environment variable overrides"""
        env_mappings = {
            # Database
            'FIREBASE_CREDENTIALS_PATH': ('database', 'firebase_credentials_path'),
            'FIREBASE_STORAGE_BUCKET': ('database', 'firebase_storage_bucket'),
            'DB_CONNECTION_POOL_SIZE': ('database', 'connection_pool_size', int),
            'DB_BATCH_SIZE': ('database', 'batch_size', int),
            
            # Cache
            'CACHE_ENABLED': ('cache', 'enabled', bool),
            'CACHE_MAX_SIZE': ('cache', 'max_size', int),
            'CACHE_DEFAULT_TTL': ('cache', 'default_ttl', int),
            
            # Performance
            'ENABLE_MONITORING': ('performance', 'enable_monitoring', bool),
            'SLOW_REQUEST_THRESHOLD': ('performance', 'slow_request_threshold', float),
            'MAX_CONCURRENT_REQUESTS': ('performance', 'max_concurrent_requests', int),
            'PAGINATION_SIZE': ('performance', 'pagination_size', int),
            
            # Security
            'SESSION_TIMEOUT': ('security', 'session_timeout', int),
            'MAX_LOGIN_ATTEMPTS': ('security', 'max_login_attempts', int),
            'LOCKOUT_DURATION': ('security', 'lockout_duration', int),
            
            # Logging
            'LOG_LEVEL': ('logging', 'level'),
            'LOG_FILE_PATH': ('logging', 'file_path'),
            'LOG_MAX_FILE_SIZE': ('logging', 'max_file_size', int),
            
            # CGPA
            'DEFAULT_REGULATION': ('cgpa', 'default_regulation'),
            'AUTO_DETECT_REGULATION': ('cgpa', 'auto_detect_regulation', bool),
            'STRICT_VALIDATION': ('cgpa', 'strict_validation', bool),
        }
        
        for env_var, config_path in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                try:
                    # Parse value type
                    if len(config_path) > 2:
                        value_type = config_path[2]
                        if value_type == bool:
                            env_value = env_value.lower() in ('true', '1', 'yes', 'on')
                        elif value_type == int:
                            env_value = int(env_value)
                        elif value_type == float:
                            env_value = float(env_value)
                    
                    # Set configuration value
                    section = getattr(self._config, config_path[0])
                    setattr(section, config_path[1], env_value)
                    
                except (ValueError, AttributeError) as e:
                    logging.warning(f"Invalid environment variable {env_var}={env_value}: {e}")
    
    def _validate_config(self):
        """Validate configuration settings"""
        config = self._config
        
        # Validate required files exist
        if not os.path.exists(config.database.firebase_credentials_path):
            logging.warning(f"Firebase credentials file not found: {config.database.firebase_credentials_path}")
        
        # Validate numeric ranges
        if config.cache.max_size < 1:
            raise ValueError("Cache max_size must be positive")
        
        if config.performance.batch_processing_size < 1:
            raise ValueError("Batch processing size must be positive")
        
        if config.security.session_timeout < 60:
            logging.warning("Session timeout is very short (< 1 minute)")
        
        # Validate log directory
        log_dir = Path(config.logging.file_path).parent
        log_dir.mkdir(parents=True, exist_ok=True)
    
    def _setup_logging(self):
        """Setup logging based on configuration"""
        config = self._config.logging
        
        # Create formatters
        formatter = logging.Formatter(config.format)
        
        # Setup root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, config.level.upper()))
        
        # Clear existing handlers
        root_logger.handlers.clear()
        
        # Console handler
        if config.enable_console:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            root_logger.addHandler(console_handler)
        
        # File handler with rotation
        if config.enable_file:
            from logging.handlers import RotatingFileHandler
            file_handler = RotatingFileHandler(
                config.file_path,
                maxBytes=config.max_file_size,
                backupCount=config.backup_count
            )
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
    
    @property
    def config(self) -> SystemConfig:
        """Get the current configuration"""
        return self._config
    
    def get_flask_config(self) -> Dict[str, Any]:
        """Get Flask-specific configuration"""
        config = self._config
        
        return {
            'SECRET_KEY': config.secret_key,
            'DEBUG': config.debug,
            'TESTING': config.environment == 'testing',
            'SESSION_COOKIE_SECURE': config.security.secure_cookies,
            'SESSION_COOKIE_HTTPONLY': True,
            'SESSION_COOKIE_SAMESITE': 'Lax',
            'PERMANENT_SESSION_LIFETIME': config.security.session_timeout,
            'JSON_SORT_KEYS': False,
            'JSONIFY_PRETTYPRINT_REGULAR': config.debug,
            'MAX_CONTENT_LENGTH': config.api.max_response_size
        }
    
    def get_cors_config(self) -> Dict[str, Any]:
        """Get CORS configuration"""
        if not self._config.api.enable_cors:
            return {}
        
        return {
            'origins': self._config.security.allowed_origins,
            'methods': ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
            'allow_headers': ['Content-Type', 'Authorization', 'X-Requested-With'],
            'supports_credentials': True
        }
    
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self._config.environment == 'production'
    
    def is_development(self) -> bool:
        """Check if running in development environment"""
        return self._config.environment == 'development'
    
    def is_testing(self) -> bool:
        """Check if running in testing environment"""
        return self._config.environment == 'testing'

# Global configuration manager instance
config_manager = ConfigManager()
config = config_manager.config

# Convenience functions for accessing configuration
def get_config() -> SystemConfig:
    """Get the system configuration"""
    return config

def get_database_config() -> DatabaseConfig:
    """Get database configuration"""
    return config.database

def get_cache_config() -> CacheConfig:
    """Get cache configuration"""
    return config.cache

def get_performance_config() -> PerformanceConfig:
    """Get performance configuration"""
    return config.performance

def get_security_config() -> SecurityConfig:
    """Get security configuration"""
    return config.security

def get_logging_config() -> LoggingConfig:
    """Get logging configuration"""
    return config.logging

def get_cgpa_config() -> CGPAConfig:
    """Get CGPA configuration"""
    return config.cgpa

def get_api_config() -> APIConfig:
    """Get API configuration"""
    return config.api

# Authentication credentials (can be moved to environment variables)
AUTHENTICATION_CREDENTIALS = {
    'admin@scrreddy.edu.in': 'admin123456',
    'tnp@scrreddy.edu.in': 'tnp123456',
    'placement@scrreddy.edu.in': 'placement123',
    'coordinator@scrreddy.edu.in': 'coord123'
}

# TNP specific configurations
TNP_CONFIG = {
    'eligibility_criteria': {
        'min_cgpa': 6.0,
        'max_backlogs': 5
    },
    'training_criteria': {
        'optional_threshold': {
            'min_cgpa': 7.0,
            'max_backlogs': 2
        },
        'required_threshold': {
            'min_cgpa': 6.0,
            'max_backlogs': 5
        }
    },
    'export_formats': ['json', 'csv', 'excel'],
    'supported_regulations': ['R23', 'R20', 'R19', 'R16'],
    'default_filters': {
        'year': 'All',
        'branch': 'All',
        'regulation': 'All',
        'eligibility': 'All'
    }
}

# Data validation rules
VALIDATION_RULES = {
    'student_id': {
        'required': True,
        'pattern': r'^[0-9]{2}[A-Z][0-9]{2}[A-Z][0-9]{4}$',
        'max_length': 10
    },
    'cgpa': {
        'min_value': 0.0,
        'max_value': 10.0,
        'decimal_places': 2
    },
    'backlogs': {
        'min_value': 0,
        'max_value': 50
    },
    'grade': {
        'valid_values': ['S', 'A+', 'A', 'B+', 'B', 'C+', 'C', 'D', 'F', 'O', 'MP', 'ABSENT', 'W', 'I']
    }
}

if __name__ == "__main__":
    # Test configuration
    print("System Configuration Test:")
    print(f"Environment: {config.environment}")
    print(f"Debug Mode: {config.debug}")
    print(f"Cache Enabled: {config.cache.enabled}")
    print(f"Database Pool Size: {config.database.connection_pool_size}")
    print(f"Performance Monitoring: {config.performance.enable_monitoring}")
    print(f"Security - Max Login Attempts: {config.security.max_login_attempts}")
    print(f"CGPA - Default Regulation: {config.cgpa.default_regulation}")
    print(f"Flask Config Keys: {list(config_manager.get_flask_config().keys())}")
