"""
Application Entry Point
Run this file to start the Flask development server
"""
import os
import sys

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models.rental_system import RentalSystem
from app.models.individual_user import IndividualUser
from app.models.corporate_user import CorporateUser
from app.models.staff_user import StaffUser
from app.models.car import Car
from app.models.motorbike import Motorbike
from app.models.truck import Truck


def initialize_demo_data():
    """
    Initialize the system with demo data if no data exists.
    Creates demo users and vehicles for testing.
    """
    rental_system = RentalSystem()
    
    # Check if data already exists
    if len(rental_system.get_all_users()) > 0:
        print("[INFO] Demo data already exists. Skipping initialization.")
        return
    
    print("[INFO] Initializing demo data...")
    
    # Create demo users
    demo_users = [
        # Staff users
        StaffUser("staff001", "Admin Staff", "admin@rental.com", "admin123", "EMP001", "Administration"),
        
        # Individual users
        IndividualUser("I001", "Alice Zhang", "alice@email.com", "DL123456", "15-03-1990", "password123"),
        IndividualUser("I002", "Bob Lee", "bob@email.com", "DL789012", "22-07-1985", "password123"),
        IndividualUser("I003", "Chris Wang", "chris@sample.nz", "DL345678", "10-11-1992", "password123"),
        
        # Corporate users
        CorporateUser("C001", "TechCorp Ltd", "info@techcorp.com", "REG123456", "Technology", "password123"),
        CorporateUser("C002", "Logistics Plus", "contact@logistics.nz", "REG789012", "Logistics", "password123"),
    ]
    
    for user in demo_users:
        rental_system.add_user(user)
    
    # Create demo vehicles
    demo_vehicles = [
        # Cars
        Car("C001", "Toyota", "Corolla", 2020, 55.0, 4, "Petrol", "toyota_corolla.jpg"),
        Car("C002", "Honda", "Civic", 2019, 60.0, 4, "Hybrid", "honda_civic.jpg"),
        Car("C003", "Tesla", "Model 3", 2022, 120.0, 4, "Electric", "tesla_model3.jpg"),
        Car("C004", "BMW", "3 Series", 2021, 95.0, 4, "Petrol", "bmw_3series.jpg"),
        Car("C005", "Mercedes", "C-Class", 2020, 100.0, 4, "Diesel", "mercedes_c.jpg"),
        
        # Motorbikes
        Motorbike("M001", "Honda", "CBR600", 2021, 35.0, 600, "Sport", "honda_cbr.jpg"),
        Motorbike("M002", "Yamaha", "MT-07", 2020, 30.0, 689, "Naked", "yamaha_mt07.jpg"),
        Motorbike("M003", "Kawasaki", "Ninja 400", 2022, 32.0, 400, "Sport", "kawasaki_ninja.jpg"),
        
        # Trucks
        Truck("T001", "Ford", "Transit", 2019, 80.0, 1200.0, "Van", "ford_transit.jpg"),
        Truck("T002", "Mercedes", "Sprinter", 2021, 95.0, 1500.0, "Box Truck", "mercedes_sprinter.jpg"),
        Truck("T003", "Isuzu", "N-Series", 2020, 85.0, 2000.0, "Flatbed", "isuzu_n.jpg"),
    ]
    
    for vehicle in demo_vehicles:
        rental_system.add_vehicle(vehicle)
    
    print("[SUCCESS] Demo data initialized successfully!")
    print("\n=== Demo Login Credentials ===")
    print("Staff: staff001 / admin123")
    print("Corporate: C001 / password123")
    print("Individual: I001 / password123")
    print("===============================\n")


def main():
    """Main function to run the application."""
    # Initialize demo data if needed
    initialize_demo_data()
    
    # Create Flask app
    app = create_app()
    
    # Run the development server
    print("\n" + "="*50)
    print("🚗 Vehicle Rental System - Web Application")
    print("="*50)
    print("Server starting on http://127.0.0.1:5000")
    print("Press CTRL+C to quit")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)


if __name__ == '__main__':
    main()
