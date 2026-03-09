"""
Job Application Tracker - Flask Application Factory

Fixes:
- Added CSRFProtect so csrf_token() works globally in all templates
- SECRET_KEY now raises RuntimeError if missing (no insecure fallback)
- db.create_all() moved to CLI command (flask init-db)
- Session cookie hardened (HTTPOnly, SameSite=Lax)
"""

import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app():
    app = Flask(__name__)

    secret_key = os.environ.get("SECRET_KEY")
    if not secret_key:
        raise RuntimeError(
            "SECRET_KEY is not set. Add it to your .env file.\n"
            "Generate one: python -c \"import secrets; print(secrets.token_hex(32))\""
        )

    app.config["SECRET_KEY"] = secret_key
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///job_tracker.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access your tracker."
    login_manager.login_message_category = "warning"

    from app.auth.routes import auth_bp
    from app.main.routes import main_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(main_bp)

    from app.errors import register_error_handlers
    register_error_handlers(app)

    @app.cli.command("init-db")
    def init_db():
        """Create all database tables. Run once after setup: flask init-db"""
        db.create_all()
        print("Database tables created successfully.")

    return app
