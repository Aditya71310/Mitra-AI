"""Chat routes — AI Job Mentor conversation."""
import logging
from datetime import datetime, timezone

from flask import Blueprint, render_template, request, jsonify, session
from flask_login import login_required, current_user

from models import db, ChatSession, ChatMessage
from watsonx_client import watsonx
from agent_instructions import build_system_prompt, QUICK_ACTIONS, MAX_CHAT_HISTORY

logger = logging.getLogger(__name__)

MAX_CHAT_HISTORY = 10

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/chat")
@login_required
def index():
    sessions = (ChatSession.query
                .filter_by(user_id=current_user.id)
                .order_by(ChatSession.updated_at.desc())
                .limit(10).all())
    return render_template("chat.html", chat_sessions=sessions, quick_actions=QUICK_ACTIONS)


@chat_bp.route("/chat/new", methods=["POST"])
@login_required
def new_session():
    lang = request.json.get("language", current_user.preferred_lang)
    chat = ChatSession(user_id=current_user.id, language=lang, title="New Chat")
    db.session.add(chat)
    db.session.commit()
    return jsonify({"session_id": chat.id})


@chat_bp.route("/chat/<int:session_id>/messages")
@login_required
def get_messages(session_id):
    chat = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first_or_404()
    return jsonify([m.to_dict() for m in chat.messages])


@chat_bp.route("/chat/<int:session_id>/send", methods=["POST"])
@login_required
def send_message(session_id):
    chat = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first_or_404()
    data = request.get_json(force=True)
    user_text = (data.get("message") or "").strip()
    if not user_text:
        return jsonify({"error": "Empty message"}), 400

    # Save user message
    user_msg = ChatMessage(session_id=session_id, role="user", content=user_text)
    db.session.add(user_msg)
    db.session.flush()

    # Build system prompt with user context
    profile = current_user.profile
    worker_type  = profile.worker_type if profile else "all"
    user_lang    = data.get("language", chat.language or current_user.preferred_lang)
    system_prompt = build_system_prompt(user_language=user_lang, worker_type=worker_type)

    # Add profile context
    if profile:
        system_prompt += f"\n\nUSER PROFILE:\n{profile.to_context_string()}"

    # Prior messages for context
    prior = [{"role": m.role, "content": m.content} for m in chat.messages[:-1]]

    # Auto-title the session from the first user message
    if len(chat.messages) == 1:
        chat.title = user_text[:60] + ("…" if len(user_text) > 60 else "")

    try:
        response_text = watsonx.chat(
            system_prompt=system_prompt,
            messages=prior,
            user_message=user_text,
        )
    except ValueError as exc:
        # Config error — guide user
        response_text = (
            "⚠️ The AI service is not configured yet. "
            "Please add your IBM API Key and Project ID to the .env file and restart the app. "
            f"Details: {exc}"
        )
    except Exception as exc:
        logger.error("Chat error: %s", exc)
        response_text = (
            "I'm having trouble connecting right now. Please try again in a moment. "
            "If this continues, check the server logs."
        )

    # Save assistant response
    ai_msg = ChatMessage(session_id=session_id, role="assistant", content=response_text)
    db.session.add(ai_msg)
    chat.updated_at = datetime.now(timezone.utc)
    db.session.commit()

    return jsonify({
        "message": response_text,
        "timestamp": ai_msg.timestamp.strftime("%H:%M"),
    })


@chat_bp.route("/chat/<int:session_id>/delete", methods=["POST"])
@login_required
def delete_session(session_id):
    chat = ChatSession.query.filter_by(id=session_id, user_id=current_user.id).first_or_404()
    db.session.delete(chat)
    db.session.commit()
    return jsonify({"status": "deleted"})
