from flask import Blueprint, render_template, redirect, url_for, flash, request
from Domain import db, RegistrationRequest, User
from Forms.SignupForm import SignupForm
from werkzeug.security import generate_password_hash
import Routes

authBlueprint = Blueprint('auth', __name__)

@authBlueprint.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        # Check if username exists
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash("Username already exists. Please choose another one.", "danger")
            return render_template(Routes.SIGNUP, form=form)
            
        # Create Registration Request
        new_request = RegistrationRequest(
            org_name=form.org_name.data,
            admin_username=form.username.data,
            admin_password_hash=generate_password_hash(form.password.data)
        )
        db.session.add(new_request)
        db.session.commit()
        
        flash("Your account request has been submitted and is pending approval by an administrator.", "success")
        return redirect(url_for('login'))
        
    return render_template(Routes.SIGNUP, form=form)
