# 📋 JobTrack — Job Application Tracker

A full-stack Flask web app for CS students to track job applications, deadlines, interview progress, and outcomes.

---

## ✨ Features

- **Secure Auth** — Signup/login/logout with bcrypt hashing, CSRF protection on all forms
- **CRUD** — Add, view, edit, delete job applications
- **Status Pipeline** — Applied → OA → Interview → HR → Offer / Rejected (with quick dropdown update)
- **Dashboard** — Stats cards, overdue alerts, 7-day deadline reminders, pipeline chart, priority companies
- **Search & Filter** — Search across company, role, location, notes; filter by status, tag, priority
- **Pagination** — 15 applications per page
- **Validation** — Deadline cannot precede application date; duplicate detection; URL validation; strong passwords
- **CSV Export** — Download all applications as a spreadsheet
- **Priority Tagging** — Star companies you really want
- **Tags** — On-Campus / Off-Campus / Referral
- **Resume Version Tracking** — Track which resume you sent
- **Interview Notes** — Record questions, rounds, feedback
- **Custom Error Pages** — 403, 404, 500
- **Responsive UI** — Bootstrap 5.3, works on mobile

---

## 🛠️ Tech Stack

| Layer      | Technology |
|------------|------------|
| Backend    | Python 3.10+, Flask 3.x |
| ORM        | SQLAlchemy (Flask-SQLAlchemy) |
| Auth       | Flask-Login + Werkzeug (PBKDF2) |
| Forms      | Flask-WTF + WTForms (CSRF enabled globally) |
| Database   | SQLite (dev) |
| Templates  | Jinja2 |
| Frontend   | Bootstrap 5.3 + Bootstrap Icons |

---

## 📁 Project Structure

```
job_tracker/
├── app/
│   ├── __init__.py          # App factory, CSRFProtect, LoginManager
│   ├── models.py            # User, JobApplication models
│   ├── forms.py             # WTForms with full validation
│   ├── errors.py            # 403/404/500 handlers
│   ├── auth/routes.py       # Signup, login, logout (POST)
│   ├── main/routes.py       # Dashboard, CRUD, export, pagination
│   ├── templates/
│   │   ├── base.html        # Layout (POST logout, CSRF-safe)
│   │   ├── auth/            # login.html, signup.html
│   │   ├── main/            # dashboard, applications, form, view
│   │   └── errors/          # 403.html, 404.html, 500.html
│   └── static/
│       ├── css/style.css
│       └── js/main.js       # No inline scripts in templates
├── run.py                   # Dev entry point (debug via env var)
├── seed.py                  # Sample data
├── requirements.txt
├── .env                     # Secrets (do NOT commit)
├── .env.example             # Safe template to commit
├── .gitignore
└── README.md
```

---

## 🚀 Quick Start

```bash
# 1. Unzip and enter folder
unzip job_tracker.zip && cd job_tracker

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env — replace SECRET_KEY with a real value:
#   python -c "import secrets; print(secrets.token_hex(32))"

# 5. Create the database
flask init-db

# 6. (Optional) Load sample data
python seed.py

# 7. Run
python run.py
# Open: http://localhost:5000

# Demo login (if seed.py was run):
#   Email:    demo@jobtrack.com
#   Password: Demo1234
```

---

## 🔒 Security Highlights

| Issue | Fix Applied |
|-------|------------|
| No global CSRF | `CSRFProtect(app)` initialized in factory |
| GET logout (CSRF risk) | Logout is now `POST` with CSRF token |
| Open redirect on login | `is_safe_redirect_url()` validates `next` param |
| Hardcoded secret key fallback | `RuntimeError` raised if `SECRET_KEY` missing |
| `debug=True` hardcoded | Debug mode controlled by `FLASK_DEBUG` env var |
| No `rel` on external links | `rel="noopener noreferrer"` added |
| No DB rollback | All commits wrapped in `try/except` with rollback |
| Weak passwords | Min 8 chars, at least one letter + one digit |
| User enumeration via casing | Email/username normalized to lowercase before lookup |
| No input validation on status | `STATUS_VALUES` set checked before any DB write |

---

## 🧪 What Was Fixed (Summary)

1. **CSRF** — CSRFProtect not initialized → `csrf_token()` failed everywhere
2. **Logout** — Was a GET link (CSRF-forgeable) → Changed to POST form
3. **Open redirect** — `next` param was trusted blindly → Validated with `urlparse`
4. **Secret key** — Had insecure string fallback → Now raises `RuntimeError`
5. **debug=True** — Hardcoded in `run.py` → Now reads `FLASK_DEBUG` env var
6. **db.create_all()** — Ran on every startup → Moved to `flask init-db` CLI
7. **Password strength** — Only min 6 chars → Min 8, must have letter + digit
8. **URL validation** — `job_link` was a plain StringField → Proper `URL` validator
9. **Deadline validation** — No cross-field check → Deadline ≥ application_date
10. **Search scope** — Only company/role → Also searches location and notes
11. **Pagination** — No pagination → 15 per page with nav controls
12. **Duplicate detection** — None → Warns on same company + role per user
13. **DB error handling** — No try/except → All commits have rollback on failure
14. **Status validation** — Any string accepted → Checked against `STATUS_VALUES`
15. **Inline scripts** — `onclick` and `<script>` in templates → Moved to `main.js`
16. **rel noopener** — Missing on `target="_blank"` links → Added
17. **Empty state** — Dashboard showed nothing for new users → Added welcome state
18. **Error pages** — Generic Flask errors → Custom 403/404/500 templates
19. **Input normalization** — Email stored as-is → Lowercased and stripped
20. **model timestamps** — `db.func.now()` evaluated at module load → `lambda: datetime.utcnow()`
