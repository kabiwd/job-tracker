"""
Seed script — populate DB with 12 sample applications for demo/testing.

Usage:
    1. flask init-db        (create tables first)
    2. python seed.py       (load sample data)

Demo login: demo@jobtrack.com / Demo1234
"""

import os
os.environ.setdefault("SECRET_KEY", "seed-script-temp-key-not-for-production")

from app import create_app, db
from app.models import User, JobApplication
from datetime import date, timedelta

app = create_app()

SAMPLE_APPS = [
    dict(company_name="Google",      role_title="Software Engineer Intern",    application_status="Interview",
         application_date=date.today()-timedelta(days=15), deadline=date.today()+timedelta(days=5),
         job_link="https://careers.google.com", location="Bangalore, India",
         salary_ctc="₹1.2 LPA (Internship)", recruiter_name="Priya Sharma",
         notes="Got OA link after portal application.",
         interview_questions_or_experience="Round 1: 2 DSA (Medium). Round 2 next week.",
         resume_version="v3.2_Google", application_tag="Off-Campus", priority_flag=True),

    dict(company_name="Microsoft",   role_title="SDE Intern",                  application_status="OA",
         application_date=date.today()-timedelta(days=10), deadline=date.today()+timedelta(days=2),
         location="Hyderabad, India", salary_ctc="₹90,000/month",
         notes="Referred by senior. OA has 3 coding questions.",
         resume_version="v3.1_MS", application_tag="Referral", priority_flag=True),

    dict(company_name="Amazon",      role_title="SDE-1",                       application_status="Applied",
         application_date=date.today()-timedelta(days=5),  deadline=date.today()+timedelta(days=12),
         location="Remote / Bangalore", salary_ctc="24 LPA",
         notes="Applied via LinkedIn Easy Apply.", resume_version="v3.2_Amazon",
         application_tag="Off-Campus", priority_flag=True),

    dict(company_name="Flipkart",    role_title="SDE Intern",                  application_status="HR",
         application_date=date.today()-timedelta(days=25), deadline=date.today()-timedelta(days=3),
         location="Bangalore", salary_ctc="₹75,000/month",
         notes="On-campus drive. 3 technical rounds cleared.",
         interview_questions_or_experience="R1: DSA+OS. R2: System Design basics. R3: Managerial.",
         resume_version="v2.9_Campus", application_tag="On-Campus", priority_flag=False),

    dict(company_name="Atlassian",   role_title="Graduate Software Engineer",  application_status="Offer",
         application_date=date.today()-timedelta(days=40),
         location="Remote", salary_ctc="₹28 LPA",
         notes="Offer received! 4 rounds total.",
         interview_questions_or_experience="2 coding + 1 system design + culture fit.",
         resume_version="v3.0", application_tag="Off-Campus", priority_flag=True),

    dict(company_name="Infosys",     role_title="Systems Engineer",            application_status="Rejected",
         application_date=date.today()-timedelta(days=30),
         location="Pune", salary_ctc="3.6 LPA",
         notes="Campus placement. Did not clear HR round.",
         application_tag="On-Campus", priority_flag=False),

    dict(company_name="Swiggy",      role_title="Backend Engineer",            application_status="Applied",
         application_date=date.today()-timedelta(days=3),  deadline=date.today()+timedelta(days=20),
         location="Bangalore", salary_ctc="18 LPA",
         resume_version="v3.2", application_tag="Off-Campus", priority_flag=False),

    dict(company_name="Razorpay",    role_title="SDE-1 (Backend)",             application_status="Interview",
         application_date=date.today()-timedelta(days=8),  deadline=date.today()+timedelta(days=4),
         location="Bangalore", salary_ctc="22 LPA", recruiter_name="Karan Mehta",
         notes="Referral from LinkedIn. Technical round 1 scheduled.",
         resume_version="v3.2_FinTech", application_tag="Referral", priority_flag=True),

    dict(company_name="Cred",        role_title="Software Development Engineer",application_status="Applied",
         application_date=date.today()-timedelta(days=1),  deadline=date.today()+timedelta(days=15),
         location="Bangalore", application_tag="Off-Campus", priority_flag=False),

    dict(company_name="Zepto",       role_title="SDE Intern",                  application_status="OA",
         application_date=date.today()-timedelta(days=6),  deadline=date.today()+timedelta(days=1),
         location="Mumbai / Remote", salary_ctc="₹60,000/month",
         notes="OA due tomorrow!", resume_version="v3.2",
         application_tag="Off-Campus", priority_flag=False),

    dict(company_name="Meesho",      role_title="Backend Intern",              application_status="Applied",
         application_date=date.today()-timedelta(days=2),  deadline=date.today()+timedelta(days=10),
         location="Bangalore", application_tag="Off-Campus", priority_flag=False),

    dict(company_name="Deutsche Bank",role_title="Technology Analyst",         application_status="Applied",
         application_date=date.today()-timedelta(days=4),  deadline=date.today()+timedelta(days=7),
         location="Pune / Bangalore", salary_ctc="14 LPA",
         notes="On-campus drive.", application_tag="On-Campus", priority_flag=False),
]


def seed():
    with app.app_context():
        db.create_all()
        if User.query.filter_by(email="demo@jobtrack.com").first():
            print("Demo user already exists. Skipping seed.")
            return

        user = User(username="demo", email="demo@jobtrack.com")
        user.set_password("Demo1234")
        db.session.add(user)
        db.session.flush()

        for data in SAMPLE_APPS:
            db.session.add(JobApplication(user_id=user.id, **data))

        db.session.commit()
        print("✅ Seed complete!")
        print("   Email:    demo@jobtrack.com")
        print("   Password: Demo1234")
        print(f"   {len(SAMPLE_APPS)} applications added.")


if __name__ == "__main__":
    seed()
