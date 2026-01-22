"""
Authentication Controller
Handles user login and logout
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models.rental_system import RentalSystem

bp = Blueprint('auth', __name__)
rental_system = RentalSystem()


@bp.route('/')
@bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Login page and authentication handler.
    Supports both GET (display form) and POST (process login).
    """
    # If already logged in, redirect to appropriate dashboard
    if 'user_id' in session:
        if session.get('role') == 'staff':
            return redirect(url_for('staff.dashboard'))
        else:
            return redirect(url_for('user.dashboard'))
    
    if request.method == 'POST':
        user_id = request.form.get('user_id', '').strip()
        password = request.form.get('password', '')
        
        # Validate input
        if not user_id or not password:
            flash('Please enter both User ID and Password', 'error')
            return render_template('login.html')
        
        # Authenticate user
        user = rental_system.authenticate_user(user_id, password)
        
        if user:
            # Set session variables
            session['user_id'] = user.get_user_id()
            session['role'] = user.get_role()
            session['name'] = user.get_name()
            session.permanent = True  # Use permanent session
            
            flash(f'Welcome back, {user.get_name()}!', 'success')
            
            # Redirect based on role
            if user.get_role() == 'staff':
                return redirect(url_for('staff.dashboard'))
            else:
                return redirect(url_for('user.dashboard'))
        else:
            flash('Invalid User ID or Password', 'error')
            return render_template('login.html')
    
    # GET request - display login form
    return render_template('login.html')


@bp.route('/logout')
def logout():
    """
    Logout handler.
    Clears session and redirects to login page.
    """
    user_name = session.get('name', 'User')
    session.clear()
    flash(f'Goodbye, {user_name}! You have been logged out successfully.', 'success')
    return redirect(url_for('auth.login'))


@bp.route('/demo-accounts')
def demo_accounts():
    """
    Display demo account information.
    Useful for testing and demonstration purposes.
    """
    demo_info = {
        'staff': [
            {'user_id': 'staff001', 'name': 'Admin Staff', 'password': 'admin123'}
        ],
        'corporate': [
            {'user_id': 'C001', 'name': 'TechCorp Ltd', 'password': 'password123'}
        ],
        'individual': [
            {'user_id': 'I001', 'name': 'Alice Zhang', 'password': 'password123'},
            {'user_id': 'I002', 'name': 'Bob Lee', 'password': 'password123'}
        ]
    }
    return render_template('demo_accounts.html', demo_info=demo_info)
