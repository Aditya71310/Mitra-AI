"""Job recommendations & saved jobs routes."""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, SavedJob, JobApplication
from datetime import datetime, timezone

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.route("/jobs")
@login_required
def index():
    saved  = SavedJob.query.filter_by(user_id=current_user.id).order_by(SavedJob.saved_at.desc()).all()
    apps   = (JobApplication.query
              .filter_by(user_id=current_user.id)
              .order_by(JobApplication.applied_date.desc()).all())
    return render_template("jobs.html", saved_jobs=saved, applications=apps)


@jobs_bp.route("/jobs/save", methods=["POST"])
@login_required
def save_job():
    data = request.get_json(force=True)
    job = SavedJob(
        user_id=current_user.id,
        title=data.get("title", "Job"),
        company=data.get("company", ""),
        location=data.get("location", ""),
        salary=data.get("salary", ""),
        job_type=data.get("job_type", ""),
        description=data.get("description", ""),
        source_url=data.get("source_url", ""),
    )
    db.session.add(job)
    db.session.commit()
    return jsonify({"status": "saved", "id": job.id})


@jobs_bp.route("/jobs/<int:job_id>/remove", methods=["POST"])
@login_required
def remove_saved(job_id):
    job = SavedJob.query.filter_by(id=job_id, user_id=current_user.id).first_or_404()
    db.session.delete(job)
    db.session.commit()
    return jsonify({"status": "removed"})


@jobs_bp.route("/jobs/apply", methods=["POST"])
@login_required
def apply_job():
    data = request.get_json(force=True)
    app_record = JobApplication(
        user_id=current_user.id,
        job_title=data.get("title", "Job"),
        company=data.get("company", ""),
        status="applied",
        notes=data.get("notes", ""),
    )
    db.session.add(app_record)
    db.session.commit()
    return jsonify({"status": "applied", "id": app_record.id})


@jobs_bp.route("/jobs/application/<int:app_id>/status", methods=["POST"])
@login_required
def update_status(app_id):
    app_record = JobApplication.query.filter_by(id=app_id, user_id=current_user.id).first_or_404()
    new_status = request.get_json(force=True).get("status", "applied")
    app_record.status = new_status
    db.session.commit()
    return jsonify({"status": new_status})
