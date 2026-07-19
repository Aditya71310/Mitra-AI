"""Authentication routes — register, login, logout."""
from datetime import datetime, timezone
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, WorkerProfile

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        name  = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip() or None
        pwd   = request.form.get("password", "")
        lang  = request.form.get("language", "en")

        if not name or not phone or not pwd:
            flash("Name, phone, and password are required.", "danger")
            return render_template("auth/register.html")

        if User.query.filter_by(phone=phone).first():
            flash("A user with this phone number already exists.", "warning")
            return render_template("auth/register.html")

        user = User(name=name, phone=phone, email=email, preferred_lang=lang)
        user.set_password(pwd)
        db.session.add(user)
        db.session.flush()  # get user.id before commit

        profile = WorkerProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()

        login_user(user)
        flash(f"Welcome, {name}! Let's set up your profile.", "success")
        return redirect(url_for("profile.edit"))
    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        phone = request.form.get("phone", "").strip()
        pwd   = request.form.get("password", "")
        remember = request.form.get("remember") == "on"

        user = User.query.filter_by(phone=phone).first()
        if user and user.check_password(pwd):
            user.last_login = datetime.now(timezone.utc)
            db.session.commit()
            login_user(user, remember=remember)
            next_page = request.args.get("next")
            flash(f"Welcome back, {user.name}!", "success")
            return redirect(next_page or url_for("dashboard.index"))
        flash("Invalid phone number or password.", "danger")
    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
