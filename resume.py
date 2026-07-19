"""Resume builder route."""
from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from agent_instructions import build_system_prompt
from watsonx_client import watsonx

resume_bp = Blueprint("resume", __name__)


@resume_bp.route("/resume")
@login_required
def index():
    profile = current_user.profile
    return render_template("resume.html", profile=profile)


@resume_bp.route("/resume/generate", methods=["POST"])
@login_required
def generate():
    """AI-powered resume generation."""
    data = request.get_json(force=True)
    target_job = data.get("target_job", "general job")
    profile = current_user.profile
    lang = current_user.preferred_lang

    system_prompt = build_system_prompt(user_language=lang)
    if profile:
        system_prompt += f"\n\nUSER PROFILE:\n{profile.to_context_string()}"

    user_message = (
        f"Create a simple, clean resume for me targeting the role of '{target_job}'. "
        "Use my profile information. Format it clearly with sections: "
        "Personal Details, Objective, Skills, Work Experience, Education, Certifications. "
        "Keep language simple and professional. Output in plain text format."
    )

    try:
        resume_text = watsonx.chat(
            system_prompt=system_prompt,
            messages=[],
            user_message=user_message,
        )
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500

    return jsonify({"resume": resume_text})
