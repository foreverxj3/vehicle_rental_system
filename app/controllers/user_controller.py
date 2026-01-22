"""
User Controller
Handles routes for individual and corporate users
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from datetime import datetime
from app.models.rental_system import RentalSystem
from app.models.rental_period import RentalPeriod
from app.models.exceptions import VehicleNotFound, VehicleNotAvailable, UserNotFound
from app.utils.decorators import login_required, user_required
from app.utils.helpers import get_current_user

bp = Blueprint('user', __name__, url_prefix='/user')
rental_system = RentalSystem()


def convert_date_format(date_str):
    """
    Convert date from YYYY-MM-DD (HTML date input format) to DD-MM-YYYY (RentalPeriod format)

    :param date_str: Date string in YYYY-MM-DD format
    :return: Date string in DD-MM-YYYY format
    """
    try:
        # Parse YYYY-MM-DD format
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        # Return in DD-MM-YYYY format
        return date_obj.strftime('%d-%m-%Y')
    except ValueError:
        # If already in DD-MM-YYYY format, return as is
        return date_str


@bp.route('/dashboard')
@login_required
@user_required
def dashboard():
    """
    User dashboard showing active rentals and quick stats.
    """
    user = get_current_user()
    if not user:
        flash('Session expired. Please login again.', 'warning')
        return redirect(url_for('auth.login'))

    # Get user's active rentals
    active_rentals = rental_system.get_user_active_rentals(session['user_id'])

    # Get rental history count
    rental_history = rental_system.get_user_rental_history(session['user_id'])

    return render_template('user/dashboard.html',
                           user=user,
                           active_rentals=active_rentals,
                           history_count=len(rental_history))


@bp.route('/vehicles')
@login_required
@user_required
def vehicles():
    """
    Vehicle listing page with search and filter capabilities.
    """
    # Get filter parameters from query string
    vehicle_type = request.args.get('type')
    make = request.args.get('make')
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)

    # Search vehicles
    vehicles_list = rental_system.search_vehicles(
        vehicle_type=vehicle_type,
        make=make,
        min_price=min_price,
        max_price=max_price
    )

    # Get all unique makes for filter dropdown
    all_makes = rental_system.get_all_makes()

    return render_template('user/vehicles.html',
                           vehicles=vehicles_list,
                           all_makes=all_makes,
                           filters={
                               'type': vehicle_type,
                               'make': make,
                               'min_price': min_price,
                               'max_price': max_price
                           })


@bp.route('/vehicle/<vehicle_id>')
@login_required
@user_required
def vehicle_detail(vehicle_id):
    """
    Vehicle detail page showing specifications and rental form.
    """
    vehicle = rental_system._find_vehicle_by_id(vehicle_id)

    if not vehicle:
        flash('Vehicle not found', 'error')
        return redirect(url_for('user.vehicles'))

    # Get rental history for availability calendar
    rental_history = rental_system.get_vehicle_rentals(vehicle_id)

    user = get_current_user()

    return render_template('user/vehicle_detail.html',
                           vehicle=vehicle,
                           rental_history=rental_history,
                           user=user)


@bp.route('/rent/<vehicle_id>', methods=['POST'])
@login_required
@user_required
def rent_vehicle(vehicle_id):
    """
    Process vehicle rental request.
    """
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')

    if not start_date or not end_date:
        flash('Please select both start and end dates', 'error')
        return redirect(url_for('user.vehicle_detail', vehicle_id=vehicle_id))

    try:
        # Convert date format from YYYY-MM-DD to DD-MM-YYYY
        start_date_converted = convert_date_format(start_date)
        end_date_converted = convert_date_format(end_date)

        # Create rental period
        period = RentalPeriod(start_date_converted, end_date_converted)

        # Attempt to rent the vehicle
        rental_system.rent_vehicle(vehicle_id, session['user_id'], period)

        flash('Vehicle rented successfully!', 'success')
        return redirect(url_for('user.dashboard'))

    except ValueError as e:
        flash(f'Rental failed: {str(e)}', 'error')
        return redirect(url_for('user.vehicle_detail', vehicle_id=vehicle_id))
    except VehicleNotFound:
        flash('Vehicle not found', 'error')
        return redirect(url_for('user.vehicles'))
    except VehicleNotAvailable:
        flash('Vehicle is not available for the selected dates', 'error')
        return redirect(url_for('user.vehicle_detail', vehicle_id=vehicle_id))
    except Exception as e:
        flash(f'An error occurred: {str(e)}', 'error')
        return redirect(url_for('user.vehicle_detail', vehicle_id=vehicle_id))


@bp.route('/return/<vehicle_id>', methods=['POST'])
@login_required
@user_required
def return_vehicle(vehicle_id):
    """
    Process vehicle return.
    """
    start_date = request.form.get('start_date')
    end_date = request.form.get('end_date')

    if not start_date or not end_date:
        flash('Invalid rental period', 'error')
        return redirect(url_for('user.dashboard'))

    try:
        # The dates from dashboard are already in DD-MM-YYYY format
        # No conversion needed as they come from the rental object
        period = RentalPeriod(start_date, end_date)

        # Verify this rental belongs to the current user
        vehicle = rental_system._find_vehicle_by_id(vehicle_id)
        if not vehicle:
            flash('Vehicle not found', 'error')
            return redirect(url_for('user.dashboard'))

        # Find the rental
        found = False
        for rental in vehicle.get_current_rentals():
            if (rental.get_renter().get_user_id() == session['user_id'] and
                    rental.get_rental_period().get_start_date() == start_date and
                    rental.get_rental_period().get_end_date() == end_date):
                found = True
                break

        if not found:
            flash('Rental not found or does not belong to you', 'error')
            return redirect(url_for('user.dashboard'))

        # Return the vehicle
        rental_system.return_vehicle(vehicle_id, period)
        flash('Vehicle returned successfully!', 'success')

    except Exception as e:
        flash(f'Return failed: {str(e)}', 'error')

    return redirect(url_for('user.dashboard'))


@bp.route('/rental-history')
@login_required
@user_required
def rental_history():
    """
    Display user's complete rental history.
    """
    history = rental_system.get_user_rental_history(session['user_id'])
    active_rentals = rental_system.get_user_active_rentals(session['user_id'])

    return render_template('user/rental_history.html',
                           history=history,
                           active_rentals=active_rentals)


@bp.route('/invoice/<vehicle_id>/<start_date>/<end_date>')
@login_required
@user_required
def generate_invoice(vehicle_id, start_date, end_date):
    """Generate printable invoice/receipt for a rental."""
    user = get_current_user()
    if not user:
        flash('Session expired. Please login again.', 'warning')
        return redirect(url_for('auth.login'))

    # Get vehicle
    vehicle = rental_system._find_vehicle_by_id(vehicle_id)
    if not vehicle:
        flash('Vehicle not found', 'error')
        return redirect(url_for('user.dashboard'))

    # Find the rental
    rental_found = None
    period = None

    # Check in active rentals
    for rental in vehicle.get_current_rentals():
        if (rental.get_renter().get_user_id() == session['user_id'] and
                rental.get_rental_period().get_start_date() == start_date and
                rental.get_rental_period().get_end_date() == end_date):
            rental_found = rental
            period = rental.get_rental_period()
            break

    # Check in rental history if not found in active
    if not rental_found:
        for rental in vehicle.get_rental_history():
            if (rental.get_renter().get_user_id() == session['user_id'] and
                    rental.get_rental_period().get_start_date() == start_date and
                    rental.get_rental_period().get_end_date() == end_date):
                rental_found = rental
                period = rental.get_rental_period()
                break

    if not rental_found:
        flash('Rental not found', 'error')
        return redirect(url_for('user.dashboard'))

    # Calculate invoice details
    days = period.get_duration()
    base_cost = days * vehicle.get_daily_rate()

    # Calculate discount
    discount_percentage = 0
    discount_amount = 0

    if user.get_role() == 'corporate':
        discount_percentage = 15
        discount_amount = base_cost * 0.15
    elif user.get_role() == 'individual' and days >= 7:
        discount_percentage = 10
        discount_amount = base_cost * 0.10

    # Vehicle-specific adjustments
    vehicle_adjustment = 0
    vehicle_adjustment_label = ""

    if type(vehicle).__name__ == 'Motorbike':
        vehicle_adjustment = base_cost * -0.05
        vehicle_adjustment_label = "Eco-friendly Discount (5%)"
    elif type(vehicle).__name__ == 'Truck':
        vehicle_adjustment = base_cost * 0.10
        vehicle_adjustment_label = "Maintenance Premium (10%)"

    total_cost = rental_found.get_rental_cost()

    # Generate invoice number
    from datetime import datetime
    invoice_number = f"INV-{vehicle_id}-{user.get_user_id()}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return render_template('user/invoice.html',
                           invoice_number=invoice_number,
                           user=user,
                           vehicle=vehicle,
                           rental=rental_found,
                           period=period,
                           days=days,
                           base_cost=base_cost,
                           discount_percentage=discount_percentage,
                           discount_amount=discount_amount,
                           vehicle_adjustment=vehicle_adjustment,
                           vehicle_adjustment_label=vehicle_adjustment_label,
                           total_cost=total_cost)