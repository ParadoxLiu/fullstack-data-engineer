"""
Example Backend Configuration File
===================================

This is a reference configuration for the licensing backend.
Copy to backend/config.py and customize for your environment.

SECURITY WARNING: Never commit actual SECRET_KEY or credentials to version control!
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.absolute()


class Config:
    """Base configuration"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = False
    TESTING = False
    
    # Server settings
    HOST = os.environ.get('FLASK_HOST', '0.0.0.0')
    PORT = int(os.environ.get('FLASK_PORT', 5000))
    
    # CORS settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:3000').split(',')
    
    # License file paths
    PUBLIC_KEY_PATH = os.environ.get('PUBLIC_KEY_PATH', 'keys/public.pem')
    LICENSE_FILE_PATH = os.environ.get('LICENSE_FILE_PATH', 'data/license.dat')
    LAST_CHECK_PATH = os.environ.get('LAST_CHECK_PATH', 'data/last_check.json')
    
    # Validation settings
    STRICT_TIME_CHECK = os.environ.get('STRICT_TIME_CHECK', 'true').lower() == 'true'
    GRACE_PERIOD_SECONDS = int(os.environ.get('GRACE_PERIOD_SECONDS', 300))  # 5 minutes
    
    # MAC address settings
    INTERFACE_BLACKLIST = ['lo', 'lo0', 'docker0', 'virbr0']  # Ignore loopback and virtual interfaces
    
    # Expiration warning thresholds (days)
    WARNING_DAYS = [30, 14, 7, 3, 1]
    
    # License grace period after expiration (seconds)
    EXPIRY_GRACE_PERIOD = int(os.environ.get('EXPIRY_GRACE_PERIOD', 0))  # 0 = no grace period
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'logs/backend.log')
    
    # API settings
    MAX_UPLOAD_SIZE = int(os.environ.get('MAX_UPLOAD_SIZE', 1048576))  # 1MB
    API_PREFIX = '/api'
    
    # Rate limiting (requests per minute)
    RATE_LIMIT = os.environ.get('RATE_LIMIT', '60/minute')


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    
    # Enforce HTTPS in production
    PREFERRED_URL_SCHEME = 'https'
    
    # Stricter security
    STRICT_TIME_CHECK = True
    EXPIRY_GRACE_PERIOD = 0
    
    # Production logging
    LOG_LEVEL = 'WARNING'


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    
    # Use test files
    LICENSE_FILE_PATH = 'tests/data/test_license.dat'
    LAST_CHECK_PATH = 'tests/data/test_last_check.json'
    
    # Disable time checks for testing
    STRICT_TIME_CHECK = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(env=None):
    """Get configuration based on environment"""
    if env is None:
        env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])


# Example usage in app.py:
# from config import get_config
# app.config.from_object(get_config())
