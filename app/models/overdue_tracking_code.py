"""
Overdue Tracking Functionality

Add these methods to your rental_system.py file to implement overdue tracking
"""

from datetime import datetime


# ========== ADD THESE METHODS TO RentalSystem CLASS ==========

def get_overdue_rentals(self):
    """
    Get all overdue rentals (rentals past their end date).

    :return: List of dicts with overdue rental information
    """
    today = datetime.now()
    overdue_rentals = []

    for vehicle in self._vehicles:
        for rental in vehicle.get_current_rentals():
            # Parse end date
            end_date_str = rental.get_rental_period().get_end_date()
            try:
                end_date = datetime.strptime(end_date_str, "%d-%m-%Y")

                # Check if overdue
                if end_date.date() < today.date():
                    days_overdue = (today.date() - end_date.date()).days

                    # Calculate penalty (e.g., 150% of daily rate per day overdue)
                    daily_rate = vehicle.get_daily_rate()
                    penalty = daily_rate * 1.5 * days_overdue

                    overdue_rentals.append({
                        'vehicle': vehicle,
                        'rental': rental,
                        'renter': rental.get_renter(),
                        'end_date': end_date_str,
                        'days_overdue': days_overdue,
                        'daily_rate': daily_rate,
                        'penalty': penalty,
                        'total_owed': rental.get_rental_cost() + penalty
                    })
            except ValueError:
                continue

    return overdue_rentals


def get_user_overdue_rentals(self, user_id: str):
    """
    Get overdue rentals for a specific user.

    :param user_id: User ID to check
    :return: List of overdue rentals for this user
    """
    all_overdue = self.get_overdue_rentals()
    return [rental for rental in all_overdue
            if rental['renter'].get_user_id() == user_id]


def check_rental_status(self, vehicle_id: str, rental_period):
    """
    Check if a specific rental is overdue.

    :param vehicle_id: Vehicle ID
    :param rental_period: RentalPeriod object
    :return: Dict with status information
    """
    today = datetime.now()
    end_date_str = rental_period.get_end_date()

    try:
        end_date = datetime.strptime(end_date_str, "%d-%m-%Y")

        if end_date.date() < today.date():
            days_overdue = (today.date() - end_date.date()).days
            vehicle = self._find_vehicle_by_id(vehicle_id)

            if vehicle:
                penalty = vehicle.get_daily_rate() * 1.5 * days_overdue
                return {
                    'status': 'overdue',
                    'days_overdue': days_overdue,
                    'penalty': penalty
                }
        elif end_date.date() == today.date():
            return {'status': 'due_today', 'days_overdue': 0, 'penalty': 0}
        else:
            return {'status': 'active', 'days_overdue': 0, 'penalty': 0}

    except ValueError:
        return {'status': 'error', 'days_overdue': 0, 'penalty': 0}


def get_overdue_statistics(self):
    """
    Get statistics about overdue rentals.

    :return: Dict with overdue statistics
    """
    overdue_rentals = self.get_overdue_rentals()

    total_overdue = len(overdue_rentals)
    total_penalties = sum(rental['penalty'] for rental in overdue_rentals)

    # Group by user
    users_with_overdue = {}
    for rental in overdue_rentals:
        user_id = rental['renter'].get_user_id()
        if user_id not in users_with_overdue:
            users_with_overdue[user_id] = {
                'count': 0,
                'total_penalty': 0,
                'user_name': rental['renter'].get_name()
            }
        users_with_overdue[user_id]['count'] += 1
        users_with_overdue[user_id]['total_penalty'] += rental['penalty']

    return {
        'total_overdue': total_overdue,
        'total_penalties': total_penalties,
        'users_with_overdue': users_with_overdue,
        'most_overdue': max(overdue_rentals, key=lambda x: x['days_overdue']) if overdue_rentals else None
    }


# ========== ADD THIS ROUTE TO staff_controller.py ==========

@bp.route('/overdue')
@login_required
@staff_required
def overdue_rentals():
    """View all overdue rentals and penalties."""
    overdue_list = rental_system.get_overdue_rentals()
    stats = rental_system.get_overdue_statistics()

    return render_template('staff/overdue_rentals.html',
                           overdue_rentals=overdue_list,
                           stats=stats)


# ========== HELPER FUNCTION FOR TEMPLATES ==========

def is_rental_overdue(end_date_str):
    """
    Check if a rental is overdue based on end date string.
    Can be used in templates via Jinja2 filter.

    :param end_date_str: End date in DD-MM-YYYY format
    :return: Boolean
    """
    try:
        end_date = datetime.strptime(end_date_str, "%d-%m-%Y")
        return end_date.date() < datetime.now().date()
    except ValueError:
        return False


def get_days_overdue(end_date_str):
    """
    Calculate days overdue.

    :param end_date_str: End date in DD-MM-YYYY format
    :return: Number of days overdue (0 if not overdue)
    """
    try:
        end_date = datetime.strptime(end_date_str, "%d-%m-%Y")
        today = datetime.now().date()
        if end_date.date() < today:
            return (today - end_date.date()).days
        return 0
    except ValueError:
        return 0


# ========== REGISTER FILTERS IN __init__.py ==========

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

    # ADD THESE NEW FILTERS:
    @app.template_filter('is_overdue')
    def is_overdue_filter(end_date_str):
        return is_rental_overdue(end_date_str)

    @app.template_filter('days_overdue')
    def days_overdue_filter(end_date_str):
        return get_days_overdue(end_date_str)