"""
Authentication Blueprint

Fixes:
- Logout changed to POST (GET logout is a CSRF vulnerability)
- Open redirect fixed: next param is validated with url_parse before use
- Email normalized to lowercase before DB lookup
- DB commit wrapped in try/except with rollback on failure
- Username/email saved normalized (lowercase, stripped)
"""

from urllib.parse import urlparse, urljoin
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User
from app.forms import SignupForm, LoginForm

auth_bp = Blueprint("auth", __name__)


def is_safe_redirect_url(target):
    """Reject absolute URLs pointing to different hosts (open redirect prevention)."""
    if not target:
        return False
    ref_url   = urlparse(request.host_url)
    test_url  = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ("http", "https") and ref_url.netloc == test_url.netloc


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = SignupForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip().lower(),
            email=form.email.data.strip().lower(),
        )
        user.set_password(form.password.data)
        try:
            db.session.add(user)
            db.session.commit()
            flash(f"Account created! Welcome, {user.username}. Please log in.", "success")
            return redirect(url_for("auth.login"))
        except Exception:
            db.session.rollback()
            flash("Something went wrong. Please try again.", "danger")

    return render_template("auth/signup.html", form=form, title="Sign Up")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        # Normalize email before lookup
        email = form.email.data.strip().lower()
        user  = User.query.filter_by(email=email).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f"Welcome back, {user.username}! 👋", "success")
            next_page = request.args.get("next")
            if is_safe_redirect_url(next_page):
                return redirect(next_page)
            return redirect(url_for("main.dashboard"))
        flash("Invalid email or password. Please try again.", "danger")

    return render_template("auth/login.html", form=form, title="Login")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    """POST-only logout prevents CSRF-based forced logouts via GET links."""
    logout_user()
    flash("You've been logged out. See you soon!", "info")
    return redirect(url_for("auth.login"))
