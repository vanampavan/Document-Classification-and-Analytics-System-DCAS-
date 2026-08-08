"""
config.py — Application Configuration
DCAS: Document Classification and Analytics System
"""

import os
from datetime import timedelta

class Config:
    # ── Security ──────────────────────────────────────────
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dcas-secret-key-change-in-production-2024')

    # ── Database ──────────────────────────────────────────
    # MySQL connection string
    # Format: mysql+pymysql://user:password@host/dbname
    DB_USER     = os.environ.get('DB_USER',     'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'your_password')
    DB_HOST     = os.environ.get('DB_HOST',     'localhost')
    DB_NAME     = os.environ.get('DB_NAME',     'dcas_db')

    # Support explicit override with DATABASE_URL.
    # If DATABASE_URL is unset, use MySQL only when DB_PASSWORD is configured;
    # otherwise fall back to local SQLite for development.
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL:
        SQLALCHEMY_DATABASE_URI = DATABASE_URL
    elif DB_PASSWORD not in (None, '', 'your_password'):
        SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'dcas.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── File Upload ───────────────────────────────────────
    UPLOAD_FOLDER      = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload

    # ── Session ───────────────────────────────────────────
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)

    # ── ML Model Paths ────────────────────────────────────
    ML_MODELS_DIR = os.path.join(os.path.dirname(__file__), 'ml', 'models')

    # ── Document Categories ───────────────────────────────
    CATEGORIES = [
        'Technology',
        'Sports',
        'Politics',
        'Business',
        'Entertainment',
        'Science',
        'Health',
        'Education',
    ]

    # ── Pagination ────────────────────────────────────────
    DOCS_PER_PAGE = 10


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # Use stronger secret key in production


# Active config
config = DevelopmentConfig
