"""Skill development & course tracking routes."""
from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, CourseProgress
from datetime import datetime, timezone

skills_bp = Blueprint("skills", __name__)

SKILL_CATEGORIES = [
    "Digital Skills", "Construction & Labour", "Agriculture",
    "Textile & Handicrafts", "Driving & Transport",
    "Cooking & Food Processing", "Beauty & Wellness",
    "Electrical & Plumbing", "Healthcare & Caregiving",
    "Retail & Sales", "Business & Entrepreneurship", "English Communication",
]


@skills_bp.route("/skills")
@login_required
def index():
    courses = (CourseProgress.query
               .filter_by(user_id=current_user.id)
               .order_by(CourseProgress.enrolled_at.desc()).all())
    return render_template("skills.html", courses=courses, skill_categories=SKILL_CATEGORIES)


@skills_bp.route("/skills/enroll", methods=["POST"])
@login_required
def enroll():
    data = request.get_json(force=True)
    course = CourseProgress(
        user_id=current_user.id,
        course_name=data.get("course_name", "Course"),
        provider=data.get("provider", ""),
        skill_category=data.get("skill_category", ""),
    )
    db.session.add(course)
    db.session.commit()
    return jsonify({"status": "enrolled", "id": course.id})


@skills_bp.route("/skills/<int:course_id>/progress", methods=["POST"])
@login_required
def update_progress(course_id):
    course = CourseProgress.query.filter_by(id=course_id, user_id=current_user.id).first_or_404()
    data = request.get_json(force=True)
    pct = int(data.get("progress", course.progress_pct))
    course.progress_pct = min(100, max(0, pct))
    if course.progress_pct == 100:
        course.completed = True
        course.completed_at = datetime.now(timezone.utc)
    db.session.commit()
    return jsonify({"progress": course.progress_pct, "completed": course.completed})


@skills_bp.route("/skills/<int:course_id>/delete", methods=["POST"])
@login_required
def delete_course(course_id):
    course = CourseProgress.query.filter_by(id=course_id, user_id=current_user.id).first_or_404()
    db.session.delete(course)
    db.session.commit()
    return jsonify({"status": "deleted"})
