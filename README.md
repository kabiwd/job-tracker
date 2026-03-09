# 📋 JobTrack — Job Application Tracker

A full-stack Flask web app for CS students to track job applications, deadlines, interview progress, and outcomes in one place.

## 🌐 Live Demo
[Open JobTrack](https://job-tracker-p01w.onrender.com)

> Note: This project currently uses SQLite, which is suitable for local development and demo hosting. For long-term production persistence, PostgreSQL or another managed database would be a better choice.

---

## ✨ Features

- **Secure Auth** — Signup, login, and logout with password hashing via Werkzeug and CSRF protection on all forms
- **CRUD Operations** — Add, view, edit, and delete job applications
- **Status Pipeline** — Track applications through Applied → OA → Interview → HR → Offer / Rejected
- **Dashboard Analytics** — Stats cards, upcoming deadlines, recent applications, priority companies, and pipeline summary
- **Search & Filter** — Search across company, role, location, and notes; filter by status, tag, and priority
- **Pagination** — Applications list paginated for cleaner browsing
- **Validation** — Strong password checks, URL validation, duplicate detection, and deadline validation
- **CSV Export** — Export all tracked applications as a spreadsheet-friendly CSV
- **Priority Tagging** — Highlight companies you especially care about
- **Application Tags** — On-Campus, Off-Campus, Referral
- **Resume Tracking** — Record which resume version was used
- **Interview Notes** — Store rounds, questions asked, and feedback
- **Custom Error Pages** — 403, 404, and 500 pages for better UX
- **Responsive UI** — Built with Bootstrap 5.3 for desktop and mobile use

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.10+, Flask 3.x |
| ORM | Flask-SQLAlchemy / SQLAlchemy |
| Auth | Flask-Login + Werkzeug password hashing |
| Forms | Flask-WTF + WTForms |
| Database | SQLite |
| Templates | Jinja2 |
| Frontend | Bootstrap 5.3 + Bootstrap Icons |
| Deployment | Render |

---

## 📁 Project Structure

```text
job-tracker/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── forms.py
│   ├── errors.py
│   ├── auth/
│   │   └── routes.py
│   ├── main/
│   │   └── routes.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── auth/
│   │   ├── main/
│   │   └── errors/
│   └── static/
│       ├── css/
│       └── js/
├── instance/
├── run.py
├── seed.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
