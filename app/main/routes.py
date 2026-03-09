"""
Main Blueprint - Dashboard, CRUD, Search/Filter/Sort, CSV Export

Fixes:
- DB commits wrapped in try/except with rollback
- status update validates against STATUS_VALUES set
- search extended to location and notes fields
- Pagination added to applications list (15 per page)
- update_status redirects back to referring page (referer-aware)
- Duplicate application check (same user + company + role)
- noopener noreferrer on external links (template-level, noted here)
- Invalid enum values for status/tag rejected before save
"""

from flask import (
    Blueprint, render_template, redirect, url_for,
    flash, request, Response, abort
)
from flask_login import login_required, current_user
from app import db
from app.models import (
    JobApplication, STATUS_CHOICES, TAG_CHOICES,
    STATUS_COLORS, STATUS_ICONS, STATUS_VALUES, TAG_VALUES,
)
from app.forms import JobApplicationForm
from datetime import date, timedelta
import csv
import io

main_bp = Blueprint("main", __name__)

PER_PAGE = 15   # Applications per page


# ── Dashboard ─────────────────────────────────────────────────────────────────

@main_bp.route("/")
@main_bp.route("/dashboard")
@login_required
def dashboard():
    base_q = JobApplication.query.filter_by(user_id=current_user.id)
    total  = base_q.count()

    status_counts = {s: base_q.filter_by(application_status=s).count()
                     for s, _ in STATUS_CHOICES}

    today      = date.today()
    week_later = today + timedelta(days=7)

    upcoming = (base_q
                .filter(JobApplication.deadline.isnot(None),
                        JobApplication.deadline >= today,
                        JobApplication.deadline <= week_later,
                        JobApplication.application_status.notin_(["Offer", "Rejected"]))
                .order_by(JobApplication.deadline.asc())
                .all())

    overdue = (base_q
               .filter(JobApplication.deadline.isnot(None),
                       JobApplication.deadline < today,
                       JobApplication.application_status.notin_(["Offer", "Rejected"]))
               .order_by(JobApplication.deadline.asc())
               .all())

    recent        = base_q.order_by(JobApplication.created_at.desc()).limit(5).all()
    priority_apps = (base_q.filter_by(priority_flag=True)
                           .order_by(JobApplication.application_date.desc())
                           .limit(5).all())

    return render_template(
        "main/dashboard.html",
        title="Dashboard",
        total=total,
        status_counts=status_counts,
        upcoming=upcoming,
        overdue=overdue,
        recent=recent,
        priority_apps=priority_apps,
        STATUS_COLORS=STATUS_COLORS,
        STATUS_ICONS=STATUS_ICONS,
        STATUS_CHOICES=STATUS_CHOICES,
        today=today,
    )


# ── Applications List ─────────────────────────────────────────────────────────

@main_bp.route("/applications")
@login_required
def applications():
    query = JobApplication.query.filter_by(user_id=current_user.id)

    search          = request.args.get("search", "").strip()
    status_filter   = request.args.get("status", "").strip()
    tag_filter      = request.args.get("tag", "").strip()
    priority_filter = request.args.get("priority", "").strip()
    sort_by         = request.args.get("sort", "date_desc").strip()
    page            = request.args.get("page", 1, type=int)

    # Validate filter values to avoid DB errors from garbage input
    if status_filter and status_filter not in STATUS_VALUES:
        status_filter = ""
    if tag_filter and tag_filter not in TAG_VALUES:
        tag_filter = ""

    if search:
        like = f"%{search}%"
        query = query.filter(
            db.or_(
                JobApplication.company_name.ilike(like),
                JobApplication.role_title.ilike(like),
                JobApplication.location.ilike(like),
                JobApplication.notes.ilike(like),
            )
        )

    if status_filter:
        query = query.filter_by(application_status=status_filter)
    if tag_filter:
        query = query.filter_by(application_tag=tag_filter)
    if priority_filter == "1":
        query = query.filter_by(priority_flag=True)

    sort_map = {
        "date_asc":     JobApplication.application_date.asc(),
        "deadline_asc": JobApplication.deadline.asc().nullslast(),
        "deadline_desc":JobApplication.deadline.desc().nullslast(),
        "company_asc":  JobApplication.company_name.asc(),
        "date_desc":    JobApplication.application_date.desc(),
    }
    query = query.order_by(sort_map.get(sort_by, JobApplication.application_date.desc()))

    pagination   = query.paginate(page=page, per_page=PER_PAGE, error_out=False)
    all_apps     = pagination.items

    return render_template(
        "main/applications.html",
        title="My Applications",
        applications=all_apps,
        pagination=pagination,
        search=search,
        status_filter=status_filter,
        tag_filter=tag_filter,
        priority_filter=priority_filter,
        sort_by=sort_by,
        STATUS_CHOICES=STATUS_CHOICES,
        TAG_CHOICES=TAG_CHOICES,
        STATUS_COLORS=STATUS_COLORS,
        STATUS_ICONS=STATUS_ICONS,
        today=date.today(),
    )


# ── Add Application ───────────────────────────────────────────────────────────

@main_bp.route("/applications/add", methods=["GET", "POST"])
@login_required
def add_application():
    form = JobApplicationForm()

    if request.method == "GET":
        form.application_date.data = date.today()

    if form.validate_on_submit():
        # Duplicate check: same user + same company (case-insensitive) + same role
        duplicate = JobApplication.query.filter_by(user_id=current_user.id).filter(
            JobApplication.company_name.ilike(form.company_name.data.strip()),
            JobApplication.role_title.ilike(form.role_title.data.strip()),
        ).first()
        if duplicate:
            flash(
                f"You already have an application for {form.company_name.data} – "
                f"{form.role_title.data}. Edit the existing one instead.",
                "warning",
            )
            return render_template(
                "main/application_form.html",
                title="Add Application", form=form, form_action="Add"
            )

        # Validate enum values (extra safety beyond form validators)
        if form.application_status.data not in STATUS_VALUES:
            flash("Invalid status value.", "danger")
            return render_template(
                "main/application_form.html",
                title="Add Application", form=form, form_action="Add"
            )

        entry = JobApplication(
            user_id=current_user.id,
            company_name=form.company_name.data,
            role_title=form.role_title.data,
            application_status=form.application_status.data,
            application_date=form.application_date.data,
            deadline=form.deadline.data,
            job_link=form.job_link.data or None,
            location=form.location.data or None,
            salary_ctc=form.salary_ctc.data or None,
            recruiter_name=form.recruiter_name.data or None,
            recruiter_contact=form.recruiter_contact.data or None,
            notes=form.notes.data or None,
            interview_questions_or_experience=form.interview_questions_or_experience.data or None,
            resume_version=form.resume_version.data or None,
            application_tag=form.application_tag.data,
            priority_flag=form.priority_flag.data,
        )
        try:
            db.session.add(entry)
            db.session.commit()
            flash(f"Application to {entry.company_name} added! ✅", "success")
            return redirect(url_for("main.applications"))
        except Exception:
            db.session.rollback()
            flash("Could not save. Please try again.", "danger")

    return render_template(
        "main/application_form.html",
        title="Add Application", form=form, form_action="Add"
    )


# ── Edit Application ──────────────────────────────────────────────────────────

@main_bp.route("/applications/<int:app_id>/edit", methods=["GET", "POST"])
@login_required
def edit_application(app_id):
    entry = db.session.get(JobApplication, app_id)
    if entry is None:
        abort(404)
    if entry.user_id != current_user.id:
        abort(403)

    form = JobApplicationForm(obj=entry)

    if form.validate_on_submit():
        if form.application_status.data not in STATUS_VALUES:
            flash("Invalid status value.", "danger")
        else:
            form.populate_obj(entry)
            try:
                db.session.commit()
                flash(f"Application to {entry.company_name} updated! ✏️", "success")
                return redirect(url_for("main.view_application", app_id=entry.id))
            except Exception:
                db.session.rollback()
                flash("Could not update. Please try again.", "danger")

    return render_template(
        "main/application_form.html",
        title="Edit Application", form=form, form_action="Edit", app_entry=entry
    )


# ── View Application ──────────────────────────────────────────────────────────

@main_bp.route("/applications/<int:app_id>")
@login_required
def view_application(app_id):
    entry = db.session.get(JobApplication, app_id)
    if entry is None:
        abort(404)
    if entry.user_id != current_user.id:
        abort(403)
    return render_template(
        "main/view_application.html",
        title=f"{entry.company_name} – {entry.role_title}",
        app=entry,
        STATUS_COLORS=STATUS_COLORS,
        STATUS_ICONS=STATUS_ICONS,
        STATUS_CHOICES=STATUS_CHOICES,
        today=date.today(),
    )


# ── Delete Application ────────────────────────────────────────────────────────

@main_bp.route("/applications/<int:app_id>/delete", methods=["POST"])
@login_required
def delete_application(app_id):
    entry = db.session.get(JobApplication, app_id)
    if entry is None:
        abort(404)
    if entry.user_id != current_user.id:
        abort(403)
    company = entry.company_name
    try:
        db.session.delete(entry)
        db.session.commit()
        flash(f"Application to {company} deleted.", "warning")
    except Exception:
        db.session.rollback()
        flash("Could not delete. Please try again.", "danger")
    return redirect(url_for("main.applications"))


# ── Quick Status Update ───────────────────────────────────────────────────────

@main_bp.route("/applications/<int:app_id>/status", methods=["POST"])
@login_required
def update_status(app_id):
    entry = db.session.get(JobApplication, app_id)
    if entry is None:
        abort(404)
    if entry.user_id != current_user.id:
        abort(403)

    new_status = request.form.get("status", "").strip()
    if new_status not in STATUS_VALUES:
        flash("Invalid status value.", "danger")
        return redirect(url_for("main.applications"))

    try:
        entry.application_status = new_status
        db.session.commit()
        flash(f"{entry.company_name} → {new_status}.", "success")
    except Exception:
        db.session.rollback()
        flash("Could not update status.", "danger")

    # Return to the page the user came from (list or detail view)
    referer = request.referrer
    if referer and "applications" in referer:
        return redirect(referer)
    return redirect(url_for("main.applications"))


# ── CSV Export ────────────────────────────────────────────────────────────────

@main_bp.route("/applications/export")
@login_required
def export_csv():
    entries = (JobApplication.query
               .filter_by(user_id=current_user.id)
               .order_by(JobApplication.application_date.desc())
               .all())

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Company", "Role", "Status", "Application Date", "Deadline",
        "Tag", "Priority", "Location", "Salary/CTC",
        "Resume Version", "Job Link",
        "Recruiter Name", "Recruiter Contact",
        "Notes", "Interview Experience",
    ])
    for a in entries:
        writer.writerow([
            a.company_name, a.role_title, a.application_status,
            a.application_date.strftime("%Y-%m-%d") if a.application_date else "",
            a.deadline.strftime("%Y-%m-%d") if a.deadline else "",
            a.application_tag or "", "Yes" if a.priority_flag else "No",
            a.location or "", a.salary_ctc or "", a.resume_version or "",
            a.job_link or "", a.recruiter_name or "", a.recruiter_contact or "",
            a.notes or "", a.interview_questions_or_experience or "",
        ])

    csv_data = output.getvalue()
    output.close()
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=job_applications.csv"},
    )
