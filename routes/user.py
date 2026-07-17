import os
from uuid import uuid4
from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models.models import db, Issue
from pathlib import Path

user_bp = Blueprint("user", __name__)

ALLOWED = {"png", "jpg", "jpeg", "gif"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED

@user_bp.route("/")
def home():
    # Redirect to dashboard if logged in, otherwise to login
    if current_user.is_authenticated:
        return redirect(url_for("user.dashboard"))
    return redirect(url_for("auth.login"))

@user_bp.route("/dashboard")
@login_required
def dashboard():
    issues = Issue.query.filter_by(user_id=current_user.id).order_by(Issue.created_at.desc()).all()
    return render_template("user_dashboard.html", issues=issues)

@user_bp.route("/report", methods=["GET", "POST"])
@login_required
def report_issue():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        address = request.form.get("address", "").strip()
        area = request.form.get("area", "").strip()
        file = request.files.get("photo")
        photo_path = None

        if not (title and description and address and area):
            flash("All fields are required.", "warning")
            return render_template("report_issue.html")

        if file and file.filename:
            if allowed_file(file.filename):
                filename = secure_filename(file.filename)
                ext = filename.rsplit(".", 1)[1].lower()
                unique_name = f"{uuid4().hex}.{ext}"
                upload_folder = current_app.config["UPLOAD_FOLDER"]
                Path(upload_folder).mkdir(parents=True, exist_ok=True)
                save_path = os.path.join(upload_folder, unique_name)
                file.save(save_path)
                photo_path = f"uploads/{unique_name}"
            else:
                flash("Invalid file type. Allowed: png, jpg, jpeg, gif.", "danger")
                return render_template("report_issue.html")

        issue = Issue(
            user_id=current_user.id,
            title=title,
            description=description,
            address=address,
            area=area,
            photo=photo_path,
            status="Pending"
        )
        db.session.add(issue)
        db.session.commit()
        flash("Issue reported successfully.", "success")
        return redirect(url_for("user.dashboard"))
    return render_template("report_issue.html")
