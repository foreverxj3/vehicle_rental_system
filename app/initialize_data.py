#!/usr/bin/env python3
"""
Initialize rental system with demo data
Run this script to populate the system with sample users, vehicles, and rentals
"""
import sys
import os
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.models.rental_system import RentalSystem
from app.models.individual_user import IndividualUser
from app.models.corporate_user import CorporateUser
from app.models.staff_user import StaffUser
from app.models.car import Car
from app.models.motorbike import Motorbike
from app.models.truck import Truck
from app.models.rental_period import RentalPeriod


def initialize_data():
    """Initialize the rental system with demo data."""

    print("=" * 60)
    print("Vehicle Rental System - Data Initialization")
    print("=" * 60)

    # Create rental system instance
    rental_system = RentalSystem()

    # Clear existing data by creating fresh lists
    rental_system._vehicles = []
    rental_system._users = []

    print("\n1. Creating Demo Users...")
    print("-" * 60)

    # Create Staff Users
    staff1 = StaffUser("staff001", "Admin Staff", "admin@rental.com", "admin123")
    staff2 = StaffUser("staff002", "John Manager", "john@rental.com", "manager123")

    # Create Corporate Users
    corp1 = CorporateUser("C001", "Tech Solutions Ltd", "contact@techsol.com",
                          "REG123456", "Technology", "password123")
    corp2 = CorporateUser("C002", "Global Transport Inc", "info@globaltrans.com",
                          "REG789012", "Transportation", "password123")
    corp3 = CorporateUser("C003", "Retail Masters Co", "hello@retailmasters.com",
                          "REG345678", "Retail", "password123")

    # Create Individual Users
    ind1 = IndividualUser("I001", "Alice Johnson", "alice@email.com",
                          "DL123456", "15-05-1990", "password123")
    ind2 = IndividualUser("I002", "Bob Smith", "bob@email.com",
                          "DL789012", "22-08-1985", "password123")
    ind3 = IndividualUser("I003", "Carol White", "carol@email.com",
                          "DL345678", "10-12-1992", "password123")
    ind4 = IndividualUser("I004", "David Brown", "david@email.com",
                          "DL901234", "03-03-1988", "password123")

    # Add all users
    users = [staff1, staff2, corp1, corp2, corp3, ind1, ind2, ind3, ind4]
    for user in users:
        rental_system.add_user(user)
        print(f"   ✓ Added {user.get_role().upper()}: {user.get_name()} ({user.get_user_id()})")

    print(f"\nTotal Users Created: {len(users)}")

    print("\n2. Creating Demo Vehicles...")
    print("-" * 60)

    # Create Cars
    cars = [
        Car("CAR001", "Toyota", "Camry", 2023, 45.00, 4, "Petrol"),
        Car("CAR002", "Honda", "Civic", 2023, 42.00, 4, "Petrol"),
        Car("CAR003", "Tesla", "Model 3", 2024, 85.00, 4, "Electric"),
        Car("CAR004", "BMW", "3 Series", 2023, 75.00, 4, "Diesel"),
        Car("CAR005", "Mercedes", "C-Class", 2023, 80.00, 4, "Petrol"),
        Car("CAR006", "Mazda", "CX-5", 2022, 55.00, 5, "Petrol"),
    ]

    # Create Motorbikes
    motorbikes = [
        Motorbike("BIKE001", "Yamaha", "MT-07", 2023, 35.00, 689, "Sport"),
        Motorbike("BIKE002", "Honda", "CBR500R", 2023, 38.00, 471, "Sport"),
        Motorbike("BIKE003", "Harley-Davidson", "Street 750", 2022, 55.00, 749, "Cruiser"),
        Motorbike("BIKE004", "Kawasaki", "Ninja 400", 2023, 32.00, 399, "Sport"),
    ]

    # Create Trucks
    trucks = [
        Truck("TRUCK001", "Ford", "F-150", 2023, 65.00, 1000, "Pickup Truck"),
        Truck("TRUCK002", "Toyota", "Hilux", 2023, 60.00, 900, "Pickup Truck"),
        Truck("TRUCK003", "Mercedes", "Sprinter", 2022, 90.00, 1500, "Cargo Van"),
        Truck("TRUCK004", "Isuzu", "NPR", 2023, 95.00, 2000, "Box Truck"),
    ]

    # Add all vehicles
    vehicles = cars + motorbikes + trucks
    for vehicle in vehicles:
        rental_system.add_vehicle(vehicle)
        vehicle_type = vehicle.__class__.__name__
        print(f"   ✓ Added {vehicle_type}: {vehicle.get_make()} {vehicle.get_model()} "
              f"({vehicle.get_vehicle_id()}) - ${vehicle.get_daily_rate()}/day")

    print(f"\nTotal Vehicles Created: {len(vehicles)}")
    print(f"   - Cars: {len(cars)}")
    print(f"   - Motorbikes: {len(motorbikes)}")
    print(f"   - Trucks: {len(trucks)}")

    print("\n3. Creating Demo Rental Records...")
    print("-" * 60)

    # Create some rental records
    today = datetime.now()

    # Past completed rentals
    rentals_created = 0

    # Alice rented a car last month
    try:
        period1 = RentalPeriod(
            (today - timedelta(days=45)).strftime("%d-%m-%Y"),
            (today - timedelta(days=38)).strftime("%d-%m-%Y")
        )
        rental_system.rent_vehicle("CAR001", "I001", period1)
        rental_system.return_vehicle("CAR001", period1)
        rentals_created += 1
    except Exception as e:
        print(f"   Warning: {e}")

    # Bob rented a motorbike 2 weeks ago
    try:
        period2 = RentalPeriod(
            (today - timedelta(days=20)).strftime("%d-%m-%Y"),
            (today - timedelta(days=15)).strftime("%d-%m-%Y")
        )
        rental_system.rent_vehicle("BIKE001", "I002", period2)
        rental_system.return_vehicle("BIKE001", period2)
        rentals_created += 1
    except Exception as e:
        print(f"   Warning: {e}")

    # Tech Solutions rented a truck last week
    try:
        period3 = RentalPeriod(
            (today - timedelta(days=14)).strftime("%d-%m-%Y"),
            (today - timedelta(days=7)).strftime("%d-%m-%Y")
        )
        rental_system.rent_vehicle("TRUCK001", "C001", period3)
        rental_system.return_vehicle("TRUCK001", period3)
        rentals_created += 1
    except Exception as e:
        print(f"   Warning: {e}")

    # Active rentals (currently rented)

    # Carol has a car rented right now
    try:
        period4 = RentalPeriod(
            (today - timedelta(days=2)).strftime("%d-%m-%Y"),
            (today + timedelta(days=3)).strftime("%d-%m-%Y")
        )
        rental_system.rent_vehicle("CAR003", "I003", period4)
        rentals_created += 1
        print(f"   ✓ Active: Carol has Tesla Model 3 (5 days total)")
    except Exception as e:
        print(f"   Warning: {e}")

    # Global Transport has a truck rented
    try:
        period5 = RentalPeriod(
            (today - timedelta(days=1)).strftime("%d-%m-%Y"),
            (today + timedelta(days=6)).strftime("%d-%m-%Y")
        )
        rental_system.rent_vehicle("TRUCK003", "C002", period5)
        rentals_created += 1
        print(f"   ✓ Active: Global Transport has Mercedes Sprinter (7 days total)")
    except Exception as e:
        print(f"   Warning: {e}")

    # David has a motorbike
    try:
        period6 = RentalPeriod(
            today.strftime("%d-%m-%Y"),
            (today + timedelta(days=4)).strftime("%d-%m-%Y")
        )
        rental_system.rent_vehicle("BIKE002", "I004", period6)
        rentals_created += 1
        print(f"   ✓ Active: David has Honda CBR500R (5 days total)")
    except Exception as e:
        print(f"   Warning: {e}")

    print(f"\nTotal Rentals Created: {rentals_created}")
    print(f"   - Completed: {rentals_created - 3}")
    print(f"   - Active: 3")

    # Save all data
    rental_system.save_data()

    print("\n" + "=" * 60)
    print("✓ Initialization Complete!")
    print("=" * 60)
    print("\nDemo Login Credentials:")
    print("\nSTAFF ACCOUNT:")
    print("  User ID: staff001")
    print("  Password: admin123")
    print("\nCORPORATE ACCOUNT:")
    print("  User ID: C001")
    print("  Password: password123")
    print("  (15% discount on all rentals)")
    print("\nINDIVIDUAL ACCOUNT:")
    print("  User ID: I001")
    print("  Password: password123")
    print("  (10% discount on 7+ day rentals)")
    print("\nYou can now run the application:")
    print("  python run.py")
    print("=" * 60)


if __name__ == "__main__":
    try:
        initialize_data()
    except Exception as e:
        print(f"\n[ERROR] Initialization failed: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)