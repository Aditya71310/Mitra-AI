"""
Database models for AI Job Mentor Agent
"""
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


# ---------------------------------------------------------------------------
# User & Profile
# ---------------------------------------------------------------------------
class User(UserMixin, db.Model):
    __tablename__ = "users"

    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(120), nullable=False)
    phone           = db.Column(db.String(15), unique=True, nullable=False)
    email           = db.Column(db.String(120), unique=True, nullable=True)
    password_hash   = db.Column(db.String(256), nullable=False)
    preferred_lang  = db.Column(db.String(5), default="en")
    theme           = db.Column(db.String(10), default="light")
    created_at      = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    last_login      = db.Column(db.DateTime)

    # Relationships
    profile         = db.relationship("WorkerProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    chat_sessions   = db.relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")
    saved_jobs      = db.relationship("SavedJob", back_populates="user", cascade="all, delete-orphan")
    applications    = db.relationship("JobApplication", back_populates="user", cascade="all, delete-orphan")
    course_progress = db.relationship("CourseProgress", back_populates="user", cascade="all, delete-orphan")
    notifications   = db.relationship("Notification", back_populates="user", cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def profile_completion(self):
        """Calculate profile completion percentage."""
        if not self.profile:
            return 0
        p = self.profile
        fields = [
            p.worker_type, p.location, p.state, p.education,
            p.work_experience, p.skills, p.interests,
            p.preferred_job_type, p.monthly_income_range
        ]
        filled = sum(1 for f in fields if f)
        return int((filled / len(fields)) * 100)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "preferred_lang": self.preferred_lang,
            "theme": self.theme,
            "profile_completion": self.profile_completion,
        }


class WorkerProfile(db.Model):
    __tablename__ = "worker_profiles"

    id                   = db.Column(db.Integer, primary_key=True)
    user_id              = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    worker_type          = db.Column(db.String(50))
    location             = db.Column(db.String(120))        # City / Village
    state                = db.Column(db.String(60))
    district             = db.Column(db.String(60))
    education            = db.Column(db.String(80))         # e.g. "10th Pass", "Graduate"
    work_experience      = db.Column(db.Text)               # Free-text summary
    skills               = db.Column(db.Text)               # Comma-separated
    certifications       = db.Column(db.Text)               # Comma-separated
    interests            = db.Column(db.Text)               # Comma-separated
    preferred_job_type   = db.Column(db.String(50))         # full-time, part-time, gig
    monthly_income_range = db.Column(db.String(30))         # e.g. "5000-10000"
    languages_known      = db.Column(db.String(200))        # Comma-separated
    has_smartphone       = db.Column(db.Boolean, default=True)
    has_vehicle          = db.Column(db.Boolean, default=False)
    family_size          = db.Column(db.Integer)
    eshram_registered    = db.Column(db.Boolean, default=False)
    updated_at           = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                                     onupdate=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="profile")

    def to_context_string(self):
        """Build a structured string for the AI prompt context."""
        parts = [
            f"Worker Type: {self.worker_type or 'Not specified'}",
            f"Location: {self.location or 'Not specified'}, {self.state or ''}",
            f"Education: {self.education or 'Not specified'}",
            f"Work Experience: {self.work_experience or 'Not specified'}",
            f"Skills: {self.skills or 'Not specified'}",
            f"Certifications: {self.certifications or 'None'}",
            f"Interests: {self.interests or 'Not specified'}",
            f"Preferred Job Type: {self.preferred_job_type or 'Any'}",
            f"Monthly Income Range: ₹{self.monthly_income_range or 'Not specified'}",
            f"Languages Known: {self.languages_known or 'Not specified'}",
            f"Has Smartphone: {'Yes' if self.has_smartphone else 'No'}",
            f"Has Vehicle: {'Yes' if self.has_vehicle else 'No'}",
            f"eShram Registered: {'Yes' if self.eshram_registered else 'No'}",
        ]
        return "\n".join(parts)


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------
class ChatSession(db.Model):
    __tablename__ = "chat_sessions"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title      = db.Column(db.String(200), default="New Chat")
    language   = db.Column(db.String(5), default="en")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    user     = db.relationship("User", back_populates="chat_sessions")
    messages = db.relationship("ChatMessage", back_populates="session",
                               cascade="all, delete-orphan", order_by="ChatMessage.timestamp")


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id        = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("chat_sessions.id"), nullable=False)
    role      = db.Column(db.String(10), nullable=False)   # "user" or "assistant"
    content   = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    session = db.relationship("ChatSession", back_populates="messages")

    def to_dict(self):
        return {
            "role":      self.role,
            "content":   self.content,
            "timestamp": self.timestamp.strftime("%H:%M"),
        }


# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------
class SavedJob(db.Model):
    __tablename__ = "saved_jobs"

    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title       = db.Column(db.String(200), nullable=False)
    company     = db.Column(db.String(200))
    location    = db.Column(db.String(120))
    salary      = db.Column(db.String(80))
    job_type    = db.Column(db.String(40))   # full-time, gig, contract
    description = db.Column(db.Text)
    source_url  = db.Column(db.String(500))
    saved_at    = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="saved_jobs")


class JobApplication(db.Model):
    __tablename__ = "job_applications"

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    job_title    = db.Column(db.String(200), nullable=False)
    company      = db.Column(db.String(200))
    applied_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    status       = db.Column(db.String(40), default="applied")  # applied, interview, offered, rejected
    notes        = db.Column(db.Text)

    user = db.relationship("User", back_populates="applications")


# ---------------------------------------------------------------------------
# Learning
# ---------------------------------------------------------------------------
class CourseProgress(db.Model):
    __tablename__ = "course_progress"

    id            = db.Column(db.Integer, primary_key=True)
    user_id       = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    course_name   = db.Column(db.String(200), nullable=False)
    provider      = db.Column(db.String(100))
    skill_category= db.Column(db.String(80))
    progress_pct  = db.Column(db.Integer, default=0)        # 0–100
    completed     = db.Column(db.Boolean, default=False)
    enrolled_at   = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at  = db.Column(db.DateTime)
    certificate_url = db.Column(db.String(500))

    user = db.relationship("User", back_populates="course_progress")


# ---------------------------------------------------------------------------
# Notifications
# ---------------------------------------------------------------------------
class Notification(db.Model):
    __tablename__ = "notifications"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    type       = db.Column(db.String(40))    # new_job, scheme_update, course, reminder
    title      = db.Column(db.String(200), nullable=False)
    message    = db.Column(db.Text, nullable=False)
    is_read    = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="notifications")
