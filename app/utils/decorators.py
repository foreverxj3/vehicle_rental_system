"""
Decorators for route protection and access control
"""
from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(f):
    """
    Decorator to require login for accessing a route.
    Redirects to login page if user is not authenticated.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def role_required(*roles):
    """
    Decorator to require specific role(s) for accessing a route.
    
    Usage:
        @role_required('staff')
        @role_required('individual', 'corporate')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session:
                flash('Please login first', 'warning')
                return redirect(url_for('auth.login'))
            
            if session['role'] not in roles:
                flash('Access denied - insufficient permissions', 'error')
                return redirect(url_for('auth.login'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def staff_required(f):
    """Decorator to require staff role (shorthand for @role_required('staff'))"""
    return role_required('staff')(f)


def user_required(f):
    """Decorator to require individual or corporate role (non-staff users)"""
    return role_required('individual', 'corporate')(f)
