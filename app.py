"""
AI Job Mentor Agent — Flask Application Entry Point
"""
import os
import logging
from datetime import datetime, timezone

from flask import Flask, render_template, redirect, url_for
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

from models import db, User, Notification
from agent_instructions import AGENT_NAME, SUPPORTED_LANGUAGES, QUICK_ACTIONS

# ---------------------------------------------------------------------------
# Load environment variables
# ---------------------------------------------------------------------------
load_dotenv()

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


def create_app() -> Flask:
    app = Flask(__name__, instance_relative_config=False)

    # -----------------------------------------------------------------------
    # Configuration
    # -----------------------------------------------------------------------
    app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        os.getenv("DATABASE_URL", "sqlite:///instance/job_mentor.db")
        .replace("sqlite:///instance/", "sqlite:///")
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["WTF_CSRF_ENABLED"] = True
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit

    # -----------------------------------------------------------------------
    # Extensions
    # -----------------------------------------------------------------------
    db.init_app(app)
    CSRFProtect(app)

    login_manager = LoginManager(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access your career dashboard."
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # -----------------------------------------------------------------------
    # Register Blueprints
    # -----------------------------------------------------------------------
    from routes.auth    import auth_bp
    from routes.chat    import chat_bp
    from routes.profile import profile_bp
    from routes.jobs    import jobs_bp
    from routes.skills  import skills_bp
    from routes.schemes import schemes_bp
    from routes.resume  import resume_bp
    from routes.dashboard import dashboard_bp
    from routes.api     import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(skills_bp)
    app.register_blueprint(schemes_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    # -----------------------------------------------------------------------
    # Context processors (available in ALL templates)
    # -----------------------------------------------------------------------
    @app.context_processor
    def inject_globals():
        unread_count = 0
        if current_user.is_authenticated:
            unread_count = Notification.query.filter_by(
                user_id=current_user.id, is_read=False
            ).count()
        return {
            "agent_name":        AGENT_NAME,
            "supported_languages": SUPPORTED_LANGUAGES,
            "quick_actions":     QUICK_ACTIONS,
            "unread_notifications": unread_count,
            "current_year":      datetime.now().year,
        }

    # -----------------------------------------------------------------------
    # Error handlers
    # -----------------------------------------------------------------------
    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        logger.error("500 error: %s", e)
        return render_template("errors/500.html"), 500

    # -----------------------------------------------------------------------
    # Root redirect
    # -----------------------------------------------------------------------
    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard.index"))
        return render_template("landing.html")

    # -----------------------------------------------------------------------
    # Create database tables
    # -----------------------------------------------------------------------
    with app.app_context():
        import os as _os
        _os.makedirs("instance", exist_ok=True)
        db.create_all()
        logger.info("Database tables created/verified.")

    return app


if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(
        debug=os.getenv("FLASK_DEBUG", "True") == "True",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
    )
