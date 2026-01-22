"""
Flask Application Factory
Initializes and configures the Flask application
"""
from flask import Flask, render_template
from config import Config


def create_app(config_class=Config):
    """
    Application factory function.
    Creates and configures the Flask application.
    
    :param config_class: Configuration class to use
    :return: Configured Flask application
    """
    app = Flask(__name__, 
                template_folder='views/templates',
                static_folder='views/static')
    
    # Load configuration
    app.config.from_object(config_class)
    
    # Initialize configuration
    config_class.init_app(app)
    
    # Register blueprints
    from app.controllers import auth_controller, user_controller, staff_controller
    
    app.register_blueprint(auth_controller.bp)
    app.register_blueprint(user_controller.bp)
    app.register_blueprint(staff_controller.bp)
    
    # Register template filters
    register_template_filters(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    return app


def register_template_filters(app):
    """Register custom Jinja2 template filters."""
    from app.utils.helpers import format_currency, format_date, get_vehicle_type_display
    
    @app.template_filter('currency')
    def currency_filter(amount):
        return format_currency(amount)
    
    @app.template_filter('nice_date')
    def date_filter(date_str):
        return format_date(date_str)
    
    @app.template_filter('vehicle_type')
    def vehicle_type_filter(vehicle):
        return get_vehicle_type_display(vehicle)


def register_error_handlers(app):
    """Register error handlers for common HTTP errors."""
    
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403
