from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models.models import db, Issue, User

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

def admin_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("auth.login"))
        return func(*args, **kwargs)
    return wrapper

@admin_bp.route("/dashboard")
@login_required
@admin_required
def dashboard():
    # Filters
    status = request.args.get("status")
    area = request.args.get("area")
    query = Issue.query
    if status:
        query = query.filter_by(status=status)
    if area:
        query = query.filter(Issue.area.ilike(f"%{area}%"))
    issues = query.order_by(Issue.created_at.desc()).all()
    return render_template("admin_dashboard.html", issues=issues, selected_status=status or "", selected_area=area or "")

@admin_bp.route("/set_status/<int:issue_id>", methods=["POST"])
@login_required
@admin_required
def set_status(issue_id):
    new_status = request.form.get("status")
    if new_status not in {"Pending", "In Progress", "Resolved"}:
        flash("Invalid status.", "danger")
        return redirect(url_for("admin.dashboard"))
    issue = Issue.query.get_or_404(issue_id)
    issue.status = new_status
    db.session.commit()
    flash("Status updated.", "success")
    return redirect(url_for("admin.dashboard"))
