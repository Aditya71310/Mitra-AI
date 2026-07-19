"""Government schemes explorer route."""
from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from agent_instructions import KEY_GOVT_SCHEMES, SUPPORTED_WORKER_TYPES, WORKER_TYPE_LABELS

schemes_bp = Blueprint("schemes", __name__)


@schemes_bp.route("/schemes")
@login_required
def index():
    worker_type = request.args.get("worker_type", "all")
    search_q    = request.args.get("q", "").strip().lower()

    schemes = KEY_GOVT_SCHEMES

    if worker_type and worker_type != "all":
        schemes = [
            s for s in schemes
            if s["target"] in ("all", "all_informal", worker_type)
            or worker_type in s["target"]
        ]

    if search_q:
        schemes = [
            s for s in schemes
            if search_q in s["name"].lower() or search_q in s["benefit"].lower()
        ]

    return render_template(
        "schemes.html",
        schemes=schemes,
        worker_type=worker_type,
        search_q=search_q,
        worker_type_labels=WORKER_TYPE_LABELS,
        supported_worker_types=SUPPORTED_WORKER_TYPES,
    )
