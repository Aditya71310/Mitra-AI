"""Worker profile routes."""
from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from models import db, WorkerProfile
from agent_instructions import WORKER_TYPE_LABELS, SUPPORTED_LANGUAGES

profile_bp = Blueprint("profile", __name__)

EDUCATION_LEVELS = [
    "No formal education", "Up to Class 5", "Up to Class 8 (Middle School)",
    "10th Pass (SSC)", "12th Pass (HSC)", "ITI / Vocational Diploma",
    "Polytechnic Diploma", "Graduate", "Post Graduate",
]
JOB_TYPE_OPTIONS = ["Full-time", "Part-time", "Gig / Freelance", "Contract", "Any"]
INCOME_RANGES = [
    "0–5,000", "5,000–10,000", "10,000–15,000", "15,000–25,000",
    "25,000–40,000", "40,000+",
]


@profile_bp.route("/profile")
@login_required
def view():
    return render_template(
        "profile.html",
        profile=current_user.profile,
        worker_type_labels=WORKER_TYPE_LABELS,
    )


@profile_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit():
    p = current_user.profile
    if not p:
        p = WorkerProfile(user_id=current_user.id)
        db.session.add(p)

    if request.method == "POST":
        p.worker_type          = request.form.get("worker_type")
        p.location             = request.form.get("location", "").strip()
        p.state                = request.form.get("state", "").strip()
        p.district             = request.form.get("district", "").strip()
        p.education            = request.form.get("education")
        p.work_experience      = request.form.get("work_experience", "").strip()
        p.skills               = request.form.get("skills", "").strip()
        p.certifications       = request.form.get("certifications", "").strip()
        p.interests            = request.form.get("interests", "").strip()
        p.preferred_job_type   = request.form.get("preferred_job_type")
        p.monthly_income_range = request.form.get("monthly_income_range")
        p.languages_known      = request.form.get("languages_known", "").strip()
        p.has_smartphone       = request.form.get("has_smartphone") == "yes"
        p.has_vehicle          = request.form.get("has_vehicle") == "yes"
        p.eshram_registered    = request.form.get("eshram_registered") == "yes"
        fam = request.form.get("family_size", "").strip()
        p.family_size = int(fam) if fam.isdigit() else None

        # Update user-level settings
        current_user.name           = request.form.get("name", current_user.name).strip()
        current_user.email          = request.form.get("email", "").strip() or None
        current_user.preferred_lang = request.form.get("preferred_lang", "en")

        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("profile.view"))

    return render_template(
        "profile_edit.html",
        profile=p,
        worker_type_labels=WORKER_TYPE_LABELS,
        education_levels=EDUCATION_LEVELS,
        job_type_options=JOB_TYPE_OPTIONS,
        income_ranges=INCOME_RANGES,
        supported_languages=SUPPORTED_LANGUAGES,
    )
