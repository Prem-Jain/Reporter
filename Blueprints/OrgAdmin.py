from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from Domain import db, User
from functools import wraps
from werkzeug.security import generate_password_hash
import Routes

orgAdminBlueprint = Blueprint('org_admin', __name__)

def org_admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in [User.ROLE_ORG_ADMIN, User.ROLE_SUPER_ADMIN]:
            flash("Access denied. Admin privileges required.", "danger")
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

@orgAdminBlueprint.route('/manage_users')
@login_required
@org_admin_required
def manage_users():
    users = User.query.filter_by(org_id=current_user.org_id).all()
    return render_template(Routes.ORG_ADMIN_MANAGE_USERS, users=users)

@orgAdminBlueprint.route('/add_user', methods=['POST'])
@login_required
@org_admin_required
def add_user():
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role', User.ROLE_USER)
    
    if User.query.filter_by(username=username).first():
        flash("Username already exists.", "danger")
        return redirect(url_for('org_admin.manage_users'))
    
    new_user = User(username=username, org_id=current_user.org_id, role=role)
    new_user.set_password(password)
    db.session.add(new_user)
    db.session.commit()
    
    flash(f"User '{username}' created successfully.", "success")
    return redirect(url_for('org_admin.manage_users'))

@orgAdminBlueprint.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required
@org_admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.org_id != current_user.org_id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('org_admin.manage_users'))
    
    if user.id == current_user.id:
        flash("You cannot delete yourself.", "warning")
        return redirect(url_for('org_admin.manage_users'))
        
    db.session.delete(user)
    db.session.commit()
    flash("User deleted successfully.", "success")
    return redirect(url_for('org_admin.manage_users'))
@orgAdminBlueprint.route('/toggle_user_status/<int:user_id>', methods=['POST'])
@login_required
@org_admin_required
def toggle_user_status(user_id):
    user = User.query.get_or_404(user_id)
    if user.org_id != current_user.org_id:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('org_admin.manage_users'))
    
    if user.id == current_user.id:
        flash("You cannot deactivate yourself.", "warning")
        return redirect(url_for('org_admin.manage_users'))
        
    user.is_active = not user.is_active
    db.session.commit()
    status = "activated" if user.is_active else "deactivated"
    flash(f"User '{user.username}' has been {status}.", "success")
    return redirect(url_for('org_admin.manage_users'))
