"""
Helper utility functions for the application
"""
from datetime import datetime
from flask import session
from app.models.rental_system import RentalSystem


def get_current_user():
    """
    Get the current logged-in user object.
    
    :return: User object or None
    """
    if 'user_id' not in session:
        return None
    
    rental_system = RentalSystem()
    return rental_system._find_user_by_id(session['user_id'])


def format_currency(amount: float) -> str:
    """
    Format amount as currency string.
    
    :param amount: Amount to format
    :return: Formatted string (e.g., "$123.45")
    """
    return f"${amount:.2f}"


def format_date(date_str: str) -> str:
    """
    Format date string for display.
    
    :param date_str: Date in DD-MM-YYYY format
    :return: Formatted date string
    """
    try:
        date_obj = datetime.strptime(date_str, "%d-%m-%Y")
        return date_obj.strftime("%B %d, %Y")  # e.g., "January 15, 2025"
    except:
        return date_str


def allowed_file(filename: str, allowed_extensions: set) -> bool:
    """
    Check if uploaded file has allowed extension.
    
    :param filename: Name of the file
    :param allowed_extensions: Set of allowed extensions
    :return: True if allowed, False otherwise
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions


def get_vehicle_type_display(vehicle):
    """
    Get display name for vehicle type.
    
    :param vehicle: Vehicle object
    :return: Display name
    """
    type_map = {
        'Car': '🚗 Car',
        'Motorbike': '🏍️ Motorbike',
        'Truck': '🚚 Truck'
    }
    return type_map.get(type(vehicle).__name__, type(vehicle).__name__)


def calculate_days_between(start_date: str, end_date: str) -> int:
    """
    Calculate number of days between two dates.
    
    :param start_date: Start date in DD-MM-YYYY format
    :param end_date: End date in DD-MM-YYYY format
    :return: Number of days
    """
    try:
        start = datetime.strptime(start_date, "%d-%m-%Y")
        end = datetime.strptime(end_date, "%d-%m-%Y")
        return (end - start).days + 1
    except:
        return 0


def is_date_in_past(date_str: str) -> bool:
    """
    Check if a date is in the past.
    
    :param date_str: Date in DD-MM-YYYY format
    :return: True if date is in the past
    """
    try:
        date_obj = datetime.strptime(date_str, "%d-%m-%Y")
        return date_obj < datetime.now()
    except:
        return False
