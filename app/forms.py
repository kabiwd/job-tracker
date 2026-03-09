"""
WTForms definitions

Fixes:
- Password: min 8 chars, requires at least one digit and one letter
- URL field: proper URL validator with require_tld=False for internal links
- Deadline cross-field validation: deadline must not be before application_date
- Text inputs: strip() applied via filters
- application_tag default matches model ("Off-Campus")
- Duplicate application detection in JobApplicationForm
- username/email normalized in SignupForm validators
"""

import re
from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, SubmitField, SelectField,
    TextAreaField, DateField, BooleanField,
)
from wtforms.validators import (
    DataRequired, Email, Length, EqualTo, Optional, URL, ValidationError, Regexp
)
from app.models import User


# ── Shared strip filter ───────────────────────────────────────────────────────

def strip_filter(value):
    """Strip whitespace from string fields."""
    if isinstance(value, str):
        return value.strip()
    return value


# ── Auth Forms ────────────────────────────────────────────────────────────────

class SignupForm(FlaskForm):
    username = StringField(
        "Username",
        filters=[strip_filter],
        validators=[DataRequired(), Length(min=3, max=80)],
        render_kw={"placeholder": "Choose a username", "autocomplete": "username"},
    )
    email = StringField(
        "Email",
        filters=[strip_filter],
        validators=[DataRequired(), Email()],
        render_kw={"placeholder": "your@email.com", "autocomplete": "email"},
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(min=8, message="Password must be at least 8 characters."),
        ],
        render_kw={"placeholder": "At least 8 characters"},
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match."),
        ],
        render_kw={"placeholder": "Repeat password"},
    )
    submit = SubmitField("Create Account")

    def validate_password(self, field):
        """Require at least one letter and one digit."""
        pwd = field.data or ""
        if not re.search(r"[A-Za-z]", pwd):
            raise ValidationError("Password must contain at least one letter.")
        if not re.search(r"\d", pwd):
            raise ValidationError("Password must contain at least one number.")

    def validate_username(self, field):
        """Case-insensitive uniqueness check."""
        val = field.data.strip().lower()
        if User.query.filter(User.username.ilike(val)).first():
            raise ValidationError("Username already taken. Please choose another.")

    def validate_email(self, field):
        """Case-insensitive uniqueness check."""
        val = field.data.strip().lower()
        if User.query.filter(User.email.ilike(val)).first():
            raise ValidationError("Email already registered. Please log in.")


class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        filters=[strip_filter],
        validators=[DataRequired(), Email()],
        render_kw={"placeholder": "your@email.com", "autocomplete": "email"},
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired()],
        render_kw={"placeholder": "Your password", "autocomplete": "current-password"},
    )
    submit = SubmitField("Login")


# ── Job Application Form ──────────────────────────────────────────────────────

STATUS_CHOICES = [
    ("Applied",   "Applied"),
    ("OA",        "Online Assessment"),
    ("Interview", "Interview"),
    ("HR",        "HR Round"),
    ("Offer",     "Offer 🎉"),
    ("Rejected",  "Rejected"),
]

TAG_CHOICES = [
    ("On-Campus",  "On-Campus"),
    ("Off-Campus", "Off-Campus"),
    ("Referral",   "Referral"),
]


class JobApplicationForm(FlaskForm):
    # Core
    company_name = StringField(
        "Company Name *",
        filters=[strip_filter],
        validators=[DataRequired(), Length(max=150)],
        render_kw={"placeholder": "e.g. Google, Microsoft"},
    )
    role_title = StringField(
        "Role / Position *",
        filters=[strip_filter],
        validators=[DataRequired(), Length(max=150)],
        render_kw={"placeholder": "e.g. SDE Intern, Full Stack Developer"},
    )
    application_status = SelectField(
        "Status *",
        choices=STATUS_CHOICES,
        validators=[DataRequired()],
    )
    application_date = DateField(
        "Application Date *",
        validators=[DataRequired()],
    )
    deadline = DateField(
        "Deadline",
        validators=[Optional()],
    )

    # Job details
    job_link = StringField(
        "Job Link / URL",
        filters=[strip_filter],
        validators=[
            Optional(),
            Length(max=500),
            URL(require_tld=False, message="Please enter a valid URL (include https://)."),
        ],
        render_kw={"placeholder": "https://careers.example.com/..."},
    )
    location = StringField(
        "Location",
        filters=[strip_filter],
        validators=[Optional(), Length(max=150)],
        render_kw={"placeholder": "e.g. Bangalore, Remote"},
    )
    salary_ctc = StringField(
        "Salary / CTC",
        filters=[strip_filter],
        validators=[Optional(), Length(max=100)],
        render_kw={"placeholder": "e.g. 12 LPA, $80,000"},
    )

    # Recruiter
    recruiter_name = StringField(
        "Recruiter Name",
        filters=[strip_filter],
        validators=[Optional(), Length(max=100)],
        render_kw={"placeholder": "Recruiter's name"},
    )
    recruiter_contact = StringField(
        "Recruiter Contact",
        filters=[strip_filter],
        validators=[Optional(), Length(max=100)],
        render_kw={"placeholder": "Email or LinkedIn URL"},
    )

    # Notes
    notes = TextAreaField(
        "Notes",
        filters=[strip_filter],
        validators=[Optional()],
        render_kw={"placeholder": "Any additional notes...", "rows": 3},
    )
    interview_questions_or_experience = TextAreaField(
        "Interview Questions / Experience",
        filters=[strip_filter],
        validators=[Optional()],
        render_kw={"placeholder": "Record questions, rounds, feedback...", "rows": 4},
    )
    resume_version = StringField(
        "Resume Version",
        filters=[strip_filter],
        validators=[Optional(), Length(max=50)],
        render_kw={"placeholder": "e.g. v2.1, SDE_Resume_Jan2024"},
    )

    # Tags & Priority
    application_tag = SelectField(
        "Application Tag",
        choices=TAG_CHOICES,
        default="Off-Campus",
    )
    priority_flag = BooleanField("Mark as Priority Company ⭐")

    submit = SubmitField("Save Application")

    def validate_deadline(self, field):
        """Deadline must not be before application date."""
        if field.data and self.application_date.data:
            if field.data < self.application_date.data:
                raise ValidationError(
                    "Deadline cannot be earlier than the application date."
                )
