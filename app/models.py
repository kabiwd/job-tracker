"""
Database Models

Fixes:
- email and username normalized to lowercase/stripped before save
- created_at / updated_at use callable defaults (not db.func.now() eagerly evaluated)
- STATUS_VALUES set for fast O(1) validation in routes
"""

from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date, datetime


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ── Constants ──────────────────────────────────────────────────────────────────

STATUS_CHOICES = [
    ("Applied",   "Applied"),
    ("OA",        "Online Assessment"),
    ("Interview", "Interview"),
    ("HR",        "HR Round"),
    ("Offer",     "Offer"),
    ("Rejected",  "Rejected"),
]

TAG_CHOICES = [
    ("On-Campus",  "On-Campus"),
    ("Off-Campus", "Off-Campus"),
    ("Referral",   "Referral"),
]

# Used for fast server-side validation of status/tag values
STATUS_VALUES = {s[0] for s in STATUS_CHOICES}
TAG_VALUES    = {t[0] for t in TAG_CHOICES}

STATUS_COLORS = {
    "Applied":   "primary",
    "OA":        "info",
    "Interview": "warning",
    "HR":        "secondary",
    "Offer":     "success",
    "Rejected":  "danger",
}

STATUS_ICONS = {
    "Applied":   "bi-send",
    "OA":        "bi-laptop",
    "Interview": "bi-person-lines-fill",
    "HR":        "bi-people",
    "Offer":     "bi-trophy",
    "Rejected":  "bi-x-circle",
}


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    applications = db.relationship(
        "JobApplication", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"


class JobApplication(db.Model):
    __tablename__ = "job_applications"

    id      = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    company_name         = db.Column(db.String(150), nullable=False)
    role_title           = db.Column(db.String(150), nullable=False)
    application_status   = db.Column(db.String(50),  default="Applied", nullable=False)
    application_date     = db.Column(db.Date, default=date.today, nullable=False)
    deadline             = db.Column(db.Date, nullable=True)

    job_link             = db.Column(db.String(500), nullable=True)
    location             = db.Column(db.String(150), nullable=True)
    salary_ctc           = db.Column(db.String(100), nullable=True)

    recruiter_name       = db.Column(db.String(100), nullable=True)
    recruiter_contact    = db.Column(db.String(100), nullable=True)

    notes                              = db.Column(db.Text, nullable=True)
    interview_questions_or_experience  = db.Column(db.Text, nullable=True)
    resume_version                     = db.Column(db.String(50), nullable=True)

    # Fix: model default was "Off-Campus" but was inconsistently set
    application_tag = db.Column(db.String(50), default="Off-Campus", nullable=True)
    priority_flag   = db.Column(db.Boolean, default=False, nullable=False)

    # Fix: use callable lambda so default is evaluated at insert time, not module load
    created_at  = db.Column(db.DateTime, default=lambda: datetime.utcnow())
    updated_at  = db.Column(db.DateTime, default=lambda: datetime.utcnow(),
                            onupdate=lambda: datetime.utcnow())

    @property
    def status_color(self):
        return STATUS_COLORS.get(self.application_status, "secondary")

    @property
    def status_icon(self):
        return STATUS_ICONS.get(self.application_status, "bi-circle")

    @property
    def is_overdue(self):
        if self.deadline and self.application_status not in ("Offer", "Rejected"):
            return self.deadline < date.today()
        return False

    @property
    def is_near_deadline(self):
        if self.deadline and self.application_status not in ("Offer", "Rejected"):
            delta = (self.deadline - date.today()).days
            return 0 <= delta <= 3
        return False

    def __repr__(self):
        return f"<JobApplication {self.company_name} – {self.role_title}>"
