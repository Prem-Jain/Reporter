from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from Domain import db, Organization, RegistrationRequest, User
from functools import wraps
import Routes

adminBlueprint = Blueprint('admin', __name__)

def super_admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != User.ROLE_SUPER_ADMIN:
            flash("Access denied. Super Admin privileges required.", "danger")
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

@adminBlueprint.route('/dashboard')
@login_required
@super_admin_required
def dashboard():
    pending_requests = RegistrationRequest.query.filter_by(status='PENDING').all()
    organizations = Organization.query.all()
    return render_template(Routes.ADMIN_DASHBOARD, requests=pending_requests, organizations=organizations)

@adminBlueprint.route('/approve/<int:request_id>', methods=['POST'])
@login_required
@super_admin_required
def approve_request(request_id):
    req = RegistrationRequest.query.get_or_404(request_id)
    if req.status != 'PENDING':
        flash("Request already processed.", "warning")
        return redirect(url_for('admin.dashboard'))
    
    # Create Organization
    new_org = Organization(name=req.org_name)
    db.session.add(new_org)
    db.session.flush() # Get ID
    
    # Create Admin User
    new_user = User(username=req.admin_username, org_id=new_org.id, role=User.ROLE_ORG_ADMIN)
    new_user.password_hash = req.admin_password_hash
    db.session.add(new_user)
    
    req.status = 'APPROVED'
    db.session.commit()
    
    flash(f"Organization '{req.org_name}' approved and Admin user created.", "success")
    return redirect(url_for('admin.dashboard'))

@adminBlueprint.route('/reject/<int:request_id>', methods=['POST'])
@login_required
@super_admin_required
def reject_request(request_id):
    req = RegistrationRequest.query.get_or_404(request_id)
    req.status = 'REJECTED'
    db.session.commit()
    flash("Registration request rejected.", "info")
    return redirect(url_for('admin.dashboard'))

@adminBlueprint.route('/toggle_org_status/<int:org_id>', methods=['POST'])
@login_required
@super_admin_required
def toggle_org_status(org_id):
    org = Organization.query.get_or_404(org_id)
    org.is_active = not org.is_active
    db.session.commit()
    status = "activated" if org.is_active else "deactivated"
    flash(f"Organization '{org.name}' has been {status}.", "success")
    return redirect(url_for('admin.dashboard'))

@adminBlueprint.route('/org_users/<int:org_id>')
@login_required
@super_admin_required
def view_org_users(org_id):
    org = Organization.query.get_or_404(org_id)
    users = User.query.filter_by(org_id=org_id).all()
    return render_template(Routes.ADMIN_ORG_USERS, org=org, users=users)
