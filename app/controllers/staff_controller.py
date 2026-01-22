"""
Staff Controller
Handles routes for staff users with administrative privileges
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models.rental_system import RentalSystem
from app.models.individual_user import IndividualUser
from app.models.corporate_user import CorporateUser
from app.models.car import Car
from app.models.motorbike import Motorbike
from app.models.truck import Truck
from app.models.exceptions import VehicleNotFound, UserNotFound
from app.utils.decorators import login_required, staff_required
from app.utils.helpers import get_current_user

bp = Blueprint('staff', __name__, url_prefix='/staff')
rental_system = RentalSystem()


# ========== Dashboard ==========

@bp.route('/dashboard')
@login_required
@staff_required
def dashboard():
    """Staff dashboard with system overview and quick stats."""
    stats = rental_system.get_statistics()
    revenue = rental_system.get_revenue_summary()
    most_rented = rental_system.get_most_rented_vehicles(top=5)

    return render_template('staff/dashboard.html',
                           stats=stats,
                           revenue=revenue,
                           most_rented=most_rented)


# ========== User Management ==========

@bp.route('/users')
@login_required
@staff_required
def manage_users():
    """Display all users in the system."""
    users = rental_system.get_all_users()

    # Separate by role for better display
    staff_users = [u for u in users if u.get_role() == 'staff']
    corporate_users = [u for u in users if u.get_role() == 'corporate']
    individual_users = [u for u in users if u.get_role() == 'individual']

    return render_template('staff/manage_users.html',
                           staff_users=staff_users,
                           corporate_users=corporate_users,
                           individual_users=individual_users)


@bp.route('/users/add', methods=['GET', 'POST'])
@login_required
@staff_required
def add_user():
    """Add a new user to the system."""
    if request.method == 'POST':
        user_type = request.form.get('user_type')
        user_id = request.form.get('user_id', '').strip()
        name = request.form.get('name', '').strip()
        contact = request.form.get('contact', '').strip()
        password = request.form.get('password', '').strip()

        # Validate required fields
        if not all([user_type, user_id, name, contact, password]):
            flash('All required fields must be filled', 'error')
            return render_template('staff/add_user.html')

        try:
            if user_type == 'individual':
                license_num = request.form.get('license_number', '').strip()
                dob = request.form.get('date_of_birth', '').strip()
                user = IndividualUser(user_id, name, contact, license_num, dob, password)

            elif user_type == 'corporate':
                reg_num = request.form.get('company_registration', '').strip()
                business_type = request.form.get('business_type', '').strip()
                user = CorporateUser(user_id, name, contact, reg_num, business_type, password)
            else:
                flash('Invalid user type', 'error')
                return render_template('staff/add_user.html')

            if rental_system.add_user(user):
                flash(f'User {name} added successfully!', 'success')
                return redirect(url_for('staff.manage_users'))
            else:
                flash(f'User ID {user_id} already exists', 'error')

        except Exception as e:
            flash(f'Failed to add user: {str(e)}', 'error')

    return render_template('staff/add_user.html')


@bp.route('/users/remove/<user_id>', methods=['POST'])
@login_required
@staff_required
def remove_user(user_id):
    """Remove a user from the system."""
    try:
        if rental_system.remove_user(user_id):
            flash('User removed successfully', 'success')
        else:
            flash('Cannot remove user - has active rentals', 'warning')
    except UserNotFound:
        flash('User not found', 'error')
    except Exception as e:
        flash(f'Failed to remove user: {str(e)}', 'error')

    return redirect(url_for('staff.manage_users'))


# ========== Vehicle Management ==========

@bp.route('/vehicles')
@login_required
@staff_required
def manage_vehicles():
    """Display all vehicles in the system."""
    vehicles = rental_system.get_all_vehicles()

    # Separate by type
    cars = [v for v in vehicles if type(v).__name__ == 'Car']
    motorbikes = [v for v in vehicles if type(v).__name__ == 'Motorbike']
    trucks = [v for v in vehicles if type(v).__name__ == 'Truck']

    return render_template('staff/manage_vehicles.html',
                           cars=cars,
                           motorbikes=motorbikes,
                           trucks=trucks)


@bp.route('/vehicles/add', methods=['GET', 'POST'])
@login_required
@staff_required
def add_vehicle():
    """Add a new vehicle to the system."""
    if request.method == 'POST':
        vehicle_type = request.form.get('vehicle_type')
        vehicle_id = request.form.get('vehicle_id', '').strip()
        make = request.form.get('make', '').strip()
        model = request.form.get('model', '').strip()
        year = request.form.get('year', type=int)
        daily_rate = request.form.get('daily_rate', type=float)

        # Validate required fields
        if not all([vehicle_type, vehicle_id, make, model, year, daily_rate]):
            flash('All required fields must be filled', 'error')
            return render_template('staff/add_vehicle.html')

        try:
            if vehicle_type == 'car':
                doors = int(request.form.get('num_doors', 4))
                fuel = request.form.get('fuel_type', 'Petrol')
                vehicle = Car(vehicle_id, make, model, year, daily_rate, doors, fuel)

            elif vehicle_type == 'motorbike':
                engine = int(request.form.get('engine_size', 250))
                bike_type = request.form.get('bike_type', 'Standard')
                vehicle = Motorbike(vehicle_id, make, model, year, daily_rate, engine, bike_type)

            elif vehicle_type == 'truck':
                capacity = float(request.form.get('load_capacity', 1000))
                truck_type = request.form.get('truck_type', 'Box Truck')
                vehicle = Truck(vehicle_id, make, model, year, daily_rate, capacity, truck_type)
            else:
                flash('Invalid vehicle type', 'error')
                return render_template('staff/add_vehicle.html')

            if rental_system.add_vehicle(vehicle):
                flash(f'Vehicle {vehicle_id} added successfully!', 'success')
                return redirect(url_for('staff.manage_vehicles'))
            else:
                flash(f'Vehicle ID {vehicle_id} already exists', 'error')

        except Exception as e:
            flash(f'Failed to add vehicle: {str(e)}', 'error')

    return render_template('staff/add_vehicle.html')


@bp.route('/vehicles/remove/<vehicle_id>', methods=['POST'])
@login_required
@staff_required
def remove_vehicle(vehicle_id):
    """Remove a vehicle from the system."""
    try:
        if rental_system.remove_vehicle(vehicle_id):
            flash('Vehicle removed successfully', 'success')
        else:
            flash('Cannot remove vehicle - currently rented', 'warning')
    except VehicleNotFound:
        flash('Vehicle not found', 'error')
    except Exception as e:
        flash(f'Failed to remove vehicle: {str(e)}', 'error')

    return redirect(url_for('staff.manage_vehicles'))


# ========== Rental Management ==========

@bp.route('/rentals')
@login_required
@staff_required
def all_rentals():
    """View all rental records (current and history)."""
    filter_by = request.args.get('filter_by')
    filter_id = request.args.get('filter_id')

    if filter_by == 'user' and filter_id:
        active = rental_system.get_user_active_rentals(filter_id)
        history = rental_system.get_user_rental_history(filter_id)

        # Add status field to maintain consistency
        rentals = []
        for item in active:
            item['status'] = 'active'
            rentals.append(item)
        for item in history:
            item['status'] = 'completed'
            rentals.append(item)

        filter_label = f"User: {filter_id}"

    elif filter_by == 'vehicle' and filter_id:
        vehicle = rental_system._find_vehicle_by_id(filter_id)
        if vehicle:
            rentals = []
            for rental in vehicle.get_current_rentals():
                rentals.append({'vehicle': vehicle, 'rental': rental, 'status': 'active'})
            for rental in vehicle.get_rental_history():
                rentals.append({'vehicle': vehicle, 'rental': rental, 'status': 'completed'})
            filter_label = f"Vehicle: {filter_id}"
        else:
            rentals = []
            filter_label = "Vehicle not found"
    else:
        # Get all rentals
        rentals = []
        for vehicle in rental_system.get_all_vehicles():
            for rental in vehicle.get_current_rentals():
                rentals.append({'vehicle': vehicle, 'rental': rental, 'status': 'active'})
            for rental in vehicle.get_rental_history():
                rentals.append({'vehicle': vehicle, 'rental': rental, 'status': 'completed'})
        filter_label = "All Rentals"

    return render_template('staff/all_rentals.html',
                           rentals=rentals,
                           filter_label=filter_label)


# ========== Analytics ==========

@bp.route('/analytics')
@login_required
@staff_required
def analytics():
    """Analytics dashboard with charts and reports."""
    # Most/least rented vehicles
    most_rented = rental_system.get_most_rented_vehicles(top=10)

    # Revenue summary
    revenue = rental_system.get_revenue_summary()

    # Vehicle type distribution
    stats = rental_system.get_statistics()

    # User type distribution
    users_by_role = {
        'individual': len(rental_system.get_users_by_role('individual')),
        'corporate': len(rental_system.get_users_by_role('corporate')),
        'staff': len(rental_system.get_users_by_role('staff'))
    }

    return render_template('staff/analytics.html',
                           most_rented=most_rented,
                           revenue=revenue,
                           stats=stats,
                           users_by_role=users_by_role)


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