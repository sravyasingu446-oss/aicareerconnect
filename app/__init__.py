"""
Application Factory (app/__init__.py)
-------------------------------------
Uses the Flask "Application Factory" pattern so the app can be created with
different configurations (dev / test / prod) without import-time side effects.
Every extension (DB, login manager, migrations) is initialised here.
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

from config import config_by_name

# Create extension instances outside the factory so blueprints can import them
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'


def create_app(config_name: str = 'development') -> Flask:
    """Build and return a fully-configured Flask application."""

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name['development']))

    # Ensure runtime directories exist
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)
    os.makedirs(app.config.get('TTS_CACHE_DIR', 'tts_cache'), exist_ok=True)

    # Initialise extensions with this app instance
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # ------------------------------------------------------------------
    # Register Blueprints — each feature lives in its own blueprint
    # ------------------------------------------------------------------
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.career import career_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.speech import speech_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(career_bp, url_prefix='/career')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(speech_bp, url_prefix='/speech')

    # Create all tables on first run (dev convenience)
    with app.app_context():
        from app import models  # noqa: F401  — ensure models are loaded
        db.create_all()

    return app
