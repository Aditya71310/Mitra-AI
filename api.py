"""REST API endpoints for AJAX calls (notifications, settings, health)."""
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models import db, Notification, User
from watsonx_client import watsonx

api_bp = Blueprint("api", __name__)


@api_bp.route("/notifications")
@login_required
def notifications():
    notifs = (Notification.query
              .filter_by(user_id=current_user.id)
              .order_by(Notification.created_at.desc())
              .limit(20).all())
    return jsonify([{
        "id":        n.id,
        "type":      n.type,
        "title":     n.title,
        "message":   n.message,
        "is_read":   n.is_read,
        "created_at": n.created_at.strftime("%b %d, %H:%M"),
    } for n in notifs])


@api_bp.route("/notifications/<int:notif_id>/read", methods=["POST"])
@login_required
def mark_read(notif_id):
    n = Notification.query.filter_by(id=notif_id, user_id=current_user.id).first_or_404()
    n.is_read = True
    db.session.commit()
    return jsonify({"status": "read"})


@api_bp.route("/notifications/read-all", methods=["POST"])
@login_required
def mark_all_read():
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    return jsonify({"status": "all_read"})


@api_bp.route("/settings/theme", methods=["POST"])
@login_required
def set_theme():
    theme = request.get_json(force=True).get("theme", "light")
    if theme not in ("light", "dark"):
        return jsonify({"error": "Invalid theme"}), 400
    current_user.theme = theme
    db.session.commit()
    return jsonify({"theme": theme})


@api_bp.route("/settings/language", methods=["POST"])
@login_required
def set_language():
    lang = request.get_json(force=True).get("language", "en")
    current_user.preferred_lang = lang
    db.session.commit()
    return jsonify({"language": lang})


@api_bp.route("/health")
def health():
    return jsonify({"status": "ok", "service": "AI Job Mentor Agent"})


@api_bp.route("/health/watsonx")
def health_watsonx():
    result = watsonx.health_check()
    return jsonify(result)


@api_bp.route("/profile/completion")
@login_required
def profile_completion():
    return jsonify({"completion": current_user.profile_completion})
