"""
Entry point for local development.

Usage:
    python run.py

For production, use a proper WSGI server (gunicorn, waitress) instead:
    gunicorn "app:create_app()"

NEVER run with debug=True in production.
"""

import os
from app import create_app

app = create_app()

if __name__ == "__main__":
    # Debug mode is controlled by the FLASK_DEBUG env var, not hardcoded here.
    # Set FLASK_DEBUG=1 in .env for development, omit or set to 0 for production.
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug, port=5000)
