"""
Application Configuration
-------------------------
Centralizes all configuration settings (DB URI, API keys, secret keys).
Keeps secrets out of application code and supports environment-based overrides.
"""

import os
from dotenv import load_dotenv, find_dotenv

# Load environment variables from a .env file if present. Using find_dotenv
# makes loading robust when the app is started from different working dirs.
load_dotenv(find_dotenv())


class Config:
    """Base configuration shared across all environments."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    # SQLite database — stored in the /instance folder (auto-created by Flask)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///aicareerconnect.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Mistral AI API
    MISTRAL_API_KEY = os.environ.get('MISTRAL_API_KEY', '')
    MISTRAL_MODEL = os.environ.get('MISTRAL_MODEL', 'mistral-large-latest')

    # Upload settings for audio files (speech-to-text)
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload

    # Text-to-Speech cache directory
    TTS_CACHE_DIR = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'tts_cache')


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///test.db'


config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
}
