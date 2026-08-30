"""
Database Models (app/models.py)
-------------------------------
Defines every SQLAlchemy ORM model used by the application.
All models live in one file for a project of this size; split into
individual files under app/models/ if the project grows.
"""

from datetime import datetime, timezone
from flask_login import UserMixin
from app import db, login_manager


# ── Flask-Login user loader ───────────────────────────────────────────
@login_manager.user_loader
def load_user(user_id: int):
    return User.query.get(int(user_id))


# ── User ──────────────────────────────────────────────────────────────
class User(db.Model, UserMixin):
    """Registered user who can receive career advice and view the dashboard."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    career_sessions = db.relationship('CareerSession', backref='user', lazy='dynamic')
    profile = db.relationship('StudentProfile', backref='user', uselist=False,
                              cascade='all, delete-orphan')
    courses = db.relationship('Course', backref='user', lazy='dynamic')
    applications = db.relationship('Application', backref='user', lazy='dynamic')

    def __repr__(self):
        return f'<User {self.username}>'


# ── Student Profile ───────────────────────────────────────────────────
class StudentProfile(db.Model):
    __tablename__ = 'student_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    education = db.Column(db.Text, default='')
    skills = db.Column(db.Text, default='')
    interests = db.Column(db.Text, default='')
    certifications = db.Column(db.Text, default='')
    experience = db.Column(db.Text, default='')
    career_goal = db.Column(db.String(200), default='')
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<StudentProfile {self.user_id}>'


# ── Course ───────────────────────────────────────────────────────────
class Course(db.Model):
    __tablename__ = 'courses'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    provider = db.Column(db.String(120), nullable=True)
    level = db.Column(db.String(50), default='Beginner')
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Course {self.title}>'


# ── Application ───────────────────────────────────────────────────────
class Application(db.Model):
    __tablename__ = 'applications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    role = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(150), nullable=True)
    location = db.Column(db.String(120), nullable=True)
    status = db.Column(db.String(80), default='Pending')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Application {self.role} @ {self.company}>'


# ── Career Session ────────────────────────────────────────────────────
class CareerSession(db.Model):
    """One conversation between a user and the Mistral AI career advisor."""
    __tablename__ = 'career_sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), default='New Session')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    messages = db.relationship('ChatMessage', backref='session', lazy='dynamic',
                               order_by='ChatMessage.created_at')

    def __repr__(self):
        return f'<CareerSession {self.id} – {self.title}>'


# ── Chat Message ──────────────────────────────────────────────────────
class ChatMessage(db.Model):
    """A single message (user or AI) within a career session."""
    __tablename__ = 'chat_messages'

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('career_sessions.id'), nullable=False)
    role = db.Column(db.String(20), nullable=False)       # 'user' | 'assistant'
    content = db.Column(db.Text, nullable=False)
    audio_path = db.Column(db.String(500), nullable=True)  # path to TTS mp3, if generated
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<ChatMessage {self.role}: {self.content[:40]}>'


# ── Skill (for dashboard analytics) ──────────────────────────────────
class Skill(db.Model):
    """Skill recommended or identified by the AI for a user."""
    __tablename__ = 'skills'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    proficiency = db.Column(db.Integer, default=0)  # 0-100 self-assessed or AI-assessed
    recommended = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Skill {self.name} ({self.proficiency}%)>'
