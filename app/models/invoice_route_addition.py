"""
Add this code to your user_controller.py file

Invoice Generation Route - Add this to the bottom of user_controller.py before the closing lines
"""


# ========== INVOICE GENERATION (ADD TO user_controller.py) ==========

@bp.route('/invoice/<vehicle_id>/<start_date>/<end_date>')
@login_required
@user_required
def generate_invoice(vehicle_id, start_date, end_date):
    """
    Generate printable invoice/receipt for a rental.
    """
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
        vehicle_adjustment = base_cost * -0.05  # 5% discount
        vehicle_adjustment_label = "Eco-friendly Discount (5%)"
    elif type(vehicle).__name__ == 'Truck':
        vehicle_adjustment = base_cost * 0.10  # 10% premium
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