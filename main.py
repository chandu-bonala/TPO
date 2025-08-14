#!/usr/bin/env python3
"""
Enhanced Production Entry Point for TNP Result Analysis System
Version: 2.0 - Optimized with Advanced Security and Monitoring
"""

import os
import sys
import logging
import signal
import atexit
import time
from pathlib import Path
from typing import Optional
from flask import request

# Set production environment
os.environ['FLASK_ENV'] = 'production'

# Create required directories
Path('logs').mkdir(exist_ok=True)
Path('temp').mkdir(exist_ok=True)

# Import enhanced configuration
try:
    from config_enhanced import config_manager, get_config
    config = get_config()
except ImportError:
    # Fallback to basic configuration
    config = None

# Import the optimized application
try:
    from app_tnp_optimized import app, initialize_app
    logger = logging.getLogger(__name__)
    logger.info("🚀 Loaded optimized TNP application")
except ImportError:
    # Fallback to original application
    from app_tnp_only import app
    logger = logging.getLogger(__name__)
    logger.warning("⚠️ Fallback to original TNP application")

# Production logging setup with enhanced configuration
def setup_production_logging():
    """Setup production logging with cloud and local support"""
    try:
        if os.getenv('GAE_ENV', '').startswith('standard'):
            # Google App Engine Cloud Logging
            try:
                import google.cloud.logging
                client = google.cloud.logging.Client()
                client.setup_logging(log_level=logging.INFO)
                logger.info("☁️ Google Cloud Logging initialized")
            except ImportError:
                logger.warning("Google Cloud Logging not available, using local logging")
                setup_local_logging()
        else:
            # Local/Docker production logging
            setup_local_logging()
    except Exception as e:
        logger.error(f"Logging setup failed: {e}")
        setup_fallback_logging()

def setup_local_logging():
    """Setup local file and console logging"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Clear existing handlers
    root_logger.handlers.clear()
    
    # File handler with rotation
    try:
        from logging.handlers import RotatingFileHandler
        file_handler = RotatingFileHandler(
            'logs/tnp_production.log',
            maxBytes=10485760,  # 10MB
            backupCount=5
        )
        file_handler.setFormatter(logging.Formatter(log_format))
        root_logger.addHandler(file_handler)
    except Exception as e:
        logger.warning(f"File logging setup failed: {e}")
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter(log_format))
    root_logger.addHandler(console_handler)
    
    logger.info("📝 Local production logging initialized")

def setup_fallback_logging():
    """Fallback logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(name)s %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )

# Enhanced security headers middleware
@app.after_request
def add_enhanced_security_headers(response):
    """Add comprehensive security headers"""
    try:
        # Basic security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # HSTS - only in production with HTTPS
        if request.is_secure or os.getenv('GAE_ENV'):
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
        
        # Content Security Policy
        csp_policy = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self' https://api.github.com; "
            "frame-ancestors 'none'; "
            "base-uri 'self';"
        )
        response.headers['Content-Security-Policy'] = csp_policy
        
        # Remove server information
        response.headers.pop('Server', None)
        
        # Add custom headers for monitoring
        response.headers['X-TNP-Version'] = '2.0-optimized'
        response.headers['X-Response-Time'] = str(time.time())
        
    except Exception as e:
        logger.warning(f"Error adding security headers: {e}")
    
    return response

# Request logging middleware
@app.before_request
def log_request_info():
    """Log request information for monitoring"""
    try:
        logger.info(f"📥 {request.method} {request.path} - {request.remote_addr}")
    except Exception:
        pass

# Error tracking middleware
@app.errorhandler(Exception)
def handle_exception(e):
    """Global exception handler with logging"""
    try:
        logger.error(f"Unhandled exception: {str(e)}", exc_info=True)
        
        # Return JSON error for API requests
        if request.path.startswith('/api/'):
            return {
                'error': 'Internal server error',
                'message': 'An unexpected error occurred'
            }, 500
        
        # Return HTML error page for web requests
        return f"""
        <!DOCTYPE html>
        <html>
        <head><title>Error</title></head>
        <body>
            <h1>Application Error</h1>
            <p>An unexpected error occurred. Please try again later.</p>
        </body>
        </html>
        """, 500
    except Exception:
        return "Internal Server Error", 500

# Health check for load balancers
@app.route('/_health')
def health_check_lb():
    """Health check endpoint for load balancers"""
    try:
        return {
            'status': 'healthy',
            'timestamp': time.time(),
            'version': '2.0-optimized'
        }, 200
    except Exception:
        return {'status': 'unhealthy'}, 503

# Startup tasks
def startup_tasks():
    """Perform startup tasks"""
    try:
        logger.info("🚀 Starting TNP Result Analysis System v2.0")
        
        # Initialize application if function exists
        if 'initialize_app' in globals():
            initialize_app()
        
        # Log system information
        logger.info(f"🐍 Python version: {sys.version}")
        logger.info(f"💻 Platform: {sys.platform}")
        logger.info(f"📁 Working directory: {os.getcwd()}")
        logger.info(f"🌍 Environment: {os.getenv('FLASK_ENV', 'unknown')}")
        
        # Check critical files
        critical_files = ['serviceAccount.json', 'templates/training_placement.html']
        for file_path in critical_files:
            if os.path.exists(file_path):
                logger.info(f"✅ Found: {file_path}")
            else:
                logger.warning(f"⚠️ Missing: {file_path}")
        
        logger.info("✅ Startup tasks completed")
        
    except Exception as e:
        logger.error(f"❌ Startup tasks failed: {e}")

# Graceful shutdown handler
def shutdown_handler(signum: int, frame) -> None:
    """Handle graceful shutdown"""
    logger.info(f"🛑 Received signal {signum}, shutting down gracefully...")
    
    try:
        # Perform cleanup tasks
        logger.info("🧹 Performing cleanup tasks...")
        
        # Close any open resources here
        # cache.clear() if cache exists
        
        logger.info("✅ Cleanup completed")
        
    except Exception as e:
        logger.error(f"❌ Error during shutdown: {e}")
    
    finally:
        logger.info("👋 TNP System shutdown complete")
        sys.exit(0)

# Register shutdown handlers
def register_shutdown_handlers():
    """Register graceful shutdown handlers"""
    signal.signal(signal.SIGTERM, shutdown_handler)
    signal.signal(signal.SIGINT, shutdown_handler)
    
    # Register cleanup function to run at exit
    atexit.register(lambda: logger.info("📋 Application exit cleanup"))

def get_port() -> int:
    """Get port from environment with validation"""
    try:
        port = int(os.environ.get('PORT', 8080))
        if not (1024 <= port <= 65535):
            logger.warning(f"Invalid port {port}, using default 8080")
            port = 8080
        return port
    except (ValueError, TypeError):
        logger.warning("Invalid PORT environment variable, using default 8080")
        return 8080

def get_host() -> str:
    """Get host from environment"""
    # In production, bind to all interfaces
    if os.getenv('GAE_ENV') or os.getenv('FLASK_ENV') == 'production':
        return '0.0.0.0'
    return os.environ.get('HOST', '127.0.0.1')

def main():
    """Main application entry point"""
    try:
        # Setup logging
        setup_production_logging()
        
        # Register shutdown handlers
        register_shutdown_handlers()
        
        # Perform startup tasks
        startup_tasks()
        
        # Get server configuration
        host = get_host()
        port = get_port()
        
        logger.info(f"🌐 Starting server on {host}:{port}")
        
        # Configure Flask for production
        app.config.update(
            DEBUG=False,
            TESTING=False,
            ENV='production'
        )
        
        # Start the application
        if config and hasattr(config, 'performance'):
            # Use enhanced configuration
            app.run(
                host=host,
                port=port,
                debug=False,
                threaded=True,
                use_reloader=False,
                use_debugger=False
            )
        else:
            # Fallback configuration
            app.run(
                host=host,
                port=port,
                debug=False,
                threaded=True
            )
            
    except Exception as e:
        logger.error(f"❌ Failed to start application: {e}", exc_info=True)
        sys.exit(1)

# Configure Flask for production
app.config['ENV'] = 'production'
app.config['DEBUG'] = False
app.config['TESTING'] = False

if __name__ == '__main__':
    main()
else:
    # When imported (e.g., by gunicorn), setup logging and startup tasks
    setup_production_logging()
    startup_tasks()
    application = app
