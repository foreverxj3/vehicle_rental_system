"""
Controllers module for the Vehicle Rental System
"""
from app.controllers import auth_controller
from app.controllers import user_controller
from app.controllers import staff_controller

__all__ = [
    'auth_controller',
    'user_controller',
    'staff_controller'
]
