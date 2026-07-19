"""Dashboard route."""
from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import db, JobApplication, SavedJob, CourseProgress, Notification
from agent_instructions import KEY_GOVT_SCHEMES

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
@login_required
def index():
    profile = current_user.profile
    worker_type = profile.worker_type if profile else "all"

    # Stats
    applied_jobs    = JobApplication.query.filter_by(user_id=current_user.id).count()
    saved_jobs      = SavedJob.query.filter_by(user_id=current_user.id).count()
    courses_total   = CourseProgress.query.filter_by(user_id=current_user.id).count()
    courses_done    = CourseProgress.query.filter_by(user_id=current_user.id, completed=True).count()
    unread_notifs   = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()

    # Recent activity
    recent_apps    = (JobApplication.query
                      .filter_by(user_id=current_user.id)
                      .order_by(JobApplication.applied_date.desc())
                      .limit(5).all())
    recent_courses = (CourseProgress.query
                      .filter_by(user_id=current_user.id)
                      .order_by(CourseProgress.enrolled_at.desc())
                      .limit(4).all())
    recent_notifs  = (Notification.query
                      .filter_by(user_id=current_user.id)
                      .order_by(Notification.created_at.desc())
                      .limit(5).all())

    # Relevant schemes
    relevant_schemes = [
        s for s in KEY_GOVT_SCHEMES
        if s["target"] in ("all", "all_informal", worker_type)
        or (worker_type and worker_type in s["target"])
    ][:4]

    skill_progress = 0
    if courses_total > 0:
        skill_progress = int((courses_done / courses_total) * 100)

    return render_template(
        "dashboard.html",
        profile=profile,
        applied_jobs=applied_jobs,
        saved_jobs=saved_jobs,
        courses_total=courses_total,
        courses_done=courses_done,
        unread_notifs=unread_notifs,
        recent_apps=recent_apps,
        recent_courses=recent_courses,
        recent_notifs=recent_notifs,
        relevant_schemes=relevant_schemes,
        skill_progress=skill_progress,
        profile_completion=current_user.profile_completion,
    )
