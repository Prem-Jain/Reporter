from flask import Flask, redirect, url_for, flash, render_template, session, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from Domain import User, db, Category
from flask_session import Session
from Forms import LoginForm
from Blueprints import agent, category, report, sale, admin, auth, org_admin
from config import Config
import Routes

login_manager = LoginManager()
sess = Session()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    sess.init_app(app)

    # Register blueprints
    app.register_blueprint(agent, url_prefix="/agent")
    app.register_blueprint(category, url_prefix="/category")
    app.register_blueprint(report, url_prefix="/report")
    app.register_blueprint(sale, url_prefix="/sale")
    app.register_blueprint(admin, url_prefix="/admin")
    app.register_blueprint(auth, url_prefix="/auth")
    app.register_blueprint(org_admin, url_prefix="/org")

    # Routes
    @app.route('/home')
    @login_required
    def home():
        if current_user.role == User.ROLE_SUPER_ADMIN:
            return redirect(url_for('admin.dashboard'))
            
        from Services.BalanceService import BalanceService
        # Isolation: Only categories belonging to this org
        categories = Category.query.filter_by(org_id=current_user.org_id).all()
        # Fetch balances for each category
        balances = {b.category_id: b for b in BalanceService.get_all_balances(current_user.org_id)}
        return render_template(Routes.HOME, categories=categories, balances=balances)

    @app.before_request
    def check_user_status():
        if current_user.is_authenticated:
            # Re-fetch user to get latest status and org status
            user = User.query.get(current_user.id)
            if not user or not user.is_active:
                logout_user()
                flash("Your account has been deactivated.", "danger")
                return redirect(url_for('login'))
            
            if user.role != User.ROLE_SUPER_ADMIN:
                if not user.organization or not user.organization.is_active:
                    logout_user()
                    flash("Your organization has been deactivated. Please contact support.", "danger")
                    return redirect(url_for('login'))

    @app.route("/", methods=['GET', 'POST'])
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            if current_user.role == User.ROLE_SUPER_ADMIN:
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('home'))
        form = LoginForm()
        next_page = request.args.get('next')
        if form.validate_on_submit():
            user = User.query.filter_by(username=form.username.data).first()
            if user and user.check_password(form.password.data):
                if not user.is_active:
                    flash('Your account is deactivated.', 'danger')
                    return render_template(Routes.LOGIN, form=form)
                
                if user.role != User.ROLE_SUPER_ADMIN:
                    if not user.organization or not user.organization.is_active:
                        flash('Your organization is deactivated.', 'danger')
                        return render_template(Routes.LOGIN, form=form)

                login_user(user)
                if user.role == User.ROLE_SUPER_ADMIN:
                    return redirect(url_for('admin.dashboard'))
                return redirect(next_page) if next_page else redirect(url_for('home'))
            else:
                flash('Invalid credentials', 'danger')
        return render_template(Routes.LOGIN, form=form)

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()   
        session.clear() # Clear everything
        return redirect(url_for('login'))

    return app

# Initialize the app instance
app = create_app()

@app.cli.command("create-admin")
def create_admin():
    import click
    username = click.prompt("Enter Super Admin Username", type=str)
    password = click.prompt("Enter Super Admin Password", type=str, hide_input=True)
    
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        if user:
            print("User already exists.")
            return
        
        from werkzeug.security import generate_password_hash
        admin = User(username=username, role=User.ROLE_SUPER_ADMIN)
        admin.password_hash = generate_password_hash(password)
        db.session.add(admin)
        db.session.commit()
        print(f"Super Admin '{username}' created successfully.")

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

if __name__ == '__main__':
    with app.app_context():
        print("CREATING DATABASE AND TABLES...")
        try:
            db.create_all()
        except Exception as err:
            print("Error creating tables:", err)
        app.run(host='0.0.0.0', port=5000, debug=True)
