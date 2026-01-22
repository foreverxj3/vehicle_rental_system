"""
Integration Tests for Vehicle Rental System
Tests end-to-end workflows and component interactions using pytest
"""
import pytest
import os
from datetime import datetime, timedelta
from app.models.rental_system import RentalSystem
from app.models.individual_user import IndividualUser
from app.models.corporate_user import CorporateUser
from app.models.staff_user import StaffUser
from app.models.car import Car
from app.models.motorbike import Motorbike
from app.models.truck import Truck
from app.models.rental_period import RentalPeriod
from app.models.exceptions import VehicleNotFound, VehicleNotAvailable, UserNotFound


# ==================== FIXTURES ====================

@pytest.fixture(scope="function")
def rental_system():
    """Create a fresh rental system for each test"""
    # Use a test-specific data file
    test_data_file = "data/test_rental_data.pkl"

    # Remove test data file if it exists
    if os.path.exists(test_data_file):
        os.remove(test_data_file)

    # Reset singleton
    RentalSystem._instance = None

    # Create new system with test data file
    system = RentalSystem(data_file=test_data_file)

    yield system

    # Cleanup after test
    if os.path.exists(test_data_file):
        os.remove(test_data_file)

    # Reset singleton again
    RentalSystem._instance = None


@pytest.fixture
def sample_users(rental_system):
    """Create sample users in the system"""
    users = {
        'individual': IndividualUser("I001", "Alice Zhang", "alice@email.com",
                                     "DL123456", "15-03-1990", "password123"),
        'corporate': CorporateUser("C001", "TechCorp Ltd", "info@techcorp.com",
                                   "REG123456", "Technology", "password123"),
        'staff': StaffUser("staff001", "Admin Staff", "admin@rental.com",
                           "admin123", "EMP001", "Administration")
    }

    for user in users.values():
        rental_system.add_user(user)

    return users


@pytest.fixture
def sample_vehicles(rental_system):
    """Create sample vehicles in the system"""
    vehicles = {
        'car': Car("CAR001", "Toyota", "Corolla", 2023, 50.0),
        'motorbike': Motorbike("BIKE001", "Yamaha", "MT-07", 2023, 30.0),
        'truck': Truck("TRUCK001", "Ford", "F-150", 2023, 70.0)
    }

    for vehicle in vehicles.values():
        rental_system.add_vehicle(vehicle)

    return vehicles


# ==================== END-TO-END USER WORKFLOWS ====================

class TestCompleteRentalWorkflow:
    """Test complete rental workflow from login to return"""

    def test_individual_user_complete_rental_cycle(self, rental_system, sample_users, sample_vehicles):
        """Test: Individual user login → search → rent → return"""

        # Step 1: User Authentication
        user = rental_system.authenticate_user("I001", "password123")
        assert user is not None
        assert user.get_role() == "individual"

        # Step 2: Browse available vehicles
        available_vehicles = rental_system.search_vehicles()
        assert len(available_vehicles) == 3

        # Step 3: Check vehicle availability
        car = sample_vehicles['car']
        period = RentalPeriod("01-01-2025", "03-01-2025")  # 3 days
        assert car.is_available(period) == True

        # Step 4: Rent the vehicle
        rental_system.rent_vehicle("CAR001", "I001", period)

        # Verify rental is active
        active_rentals = rental_system.get_user_active_rentals("I001")
        assert len(active_rentals) == 1
        assert active_rentals[0]['vehicle'].get_vehicle_id() == "CAR001"

        # Verify vehicle is now unavailable
        assert car.is_available(period) == False

        # Step 5: Return the vehicle
        rental_system.return_vehicle("CAR001", period)

        # Verify rental is now in history
        active_rentals = rental_system.get_user_active_rentals("I001")
        assert len(active_rentals) == 0

        history = rental_system.get_user_rental_history("I001")
        assert len(history) == 1

        # Verify vehicle is available again
        assert car.is_available(period) == True

    def test_corporate_user_rental_with_discount(self, rental_system, sample_users, sample_vehicles):
        """Test: Corporate user rental applies 15% discount correctly"""

        # Authenticate corporate user
        user = rental_system.authenticate_user("C001", "password123")
        assert user.get_role() == "corporate"

        # Rent vehicle
        period = RentalPeriod("01-01-2025", "05-01-2025")  # 5 days
        rental_system.rent_vehicle("CAR001", "C001", period)

        # Get rental details
        active_rentals = rental_system.get_user_active_rentals("C001")
        rental_cost = active_rentals[0]['rental'].get_rental_cost()

        # Verify 15% discount was applied
        # 5 days * $50 * 0.85 = $212.50
        assert rental_cost == pytest.approx(212.50, rel=0.01)

    def test_individual_user_long_rental_with_discount(self, rental_system, sample_users, sample_vehicles):
        """Test: Individual user gets 10% discount for 7+ day rentals"""

        # Authenticate individual user
        user = rental_system.authenticate_user("I001", "password123")

        # Rent for 7 days (should get 10% discount)
        period = RentalPeriod("01-01-2025", "07-01-2025")  # 7 days
        rental_system.rent_vehicle("CAR001", "I001", period)

        # Get rental details
        active_rentals = rental_system.get_user_active_rentals("I001")
        rental_cost = active_rentals[0]['rental'].get_rental_cost()

        # Verify 10% discount was applied
        # 7 days * $50 * 0.9 = $315.00
        assert rental_cost == pytest.approx(315.00, rel=0.01)

    def test_multiple_concurrent_rentals_same_user(self, rental_system, sample_users, sample_vehicles):
        """Test: User can rent multiple vehicles simultaneously"""

        user = rental_system.authenticate_user("I001", "password123")

        # Rent car
        period1 = RentalPeriod("01-01-2025", "05-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period1)

        # Rent motorbike
        period2 = RentalPeriod("02-01-2025", "04-01-2025")
        rental_system.rent_vehicle("BIKE001", "I001", period2)

        # Verify user has 2 active rentals
        active_rentals = rental_system.get_user_active_rentals("I001")
        assert len(active_rentals) == 2

        vehicle_ids = [r['vehicle'].get_vehicle_id() for r in active_rentals]
        assert "CAR001" in vehicle_ids
        assert "BIKE001" in vehicle_ids


# ==================== RENTAL CONFLICT TESTS ====================

class TestRentalConflicts:
    """Test handling of rental conflicts and overlapping periods"""

    def test_cannot_rent_already_rented_vehicle(self, rental_system, sample_users, sample_vehicles):
        """Test: Cannot rent a vehicle that's already rented for overlapping period"""

        # User 1 rents the car
        period1 = RentalPeriod("01-01-2025", "05-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period1)

        # User 2 tries to rent same car for overlapping period
        period2 = RentalPeriod("03-01-2025", "07-01-2025")

        with pytest.raises(VehicleNotAvailable):
            rental_system.rent_vehicle("CAR001", "C001", period2)

    def test_can_rent_after_previous_rental_ends(self, rental_system, sample_users, sample_vehicles):
        """Test: Can rent vehicle after previous rental period ends"""

        # User 1 rents and returns
        period1 = RentalPeriod("01-01-2025", "05-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period1)
        rental_system.return_vehicle("CAR001", period1)

        # User 2 can now rent for later period
        period2 = RentalPeriod("06-01-2025", "10-01-2025")
        rental_system.rent_vehicle("CAR001", "C001", period2)

        # Verify second user has active rental
        active_rentals = rental_system.get_user_active_rentals("C001")
        assert len(active_rentals) == 1
        assert active_rentals[0]['vehicle'].get_vehicle_id() == "CAR001"

    def test_back_to_back_rentals_same_vehicle(self, rental_system, sample_users, sample_vehicles):
        """Test: Back-to-back rentals (one ends where another starts)"""

        # User 1 rents Jan 1-5
        period1 = RentalPeriod("01-01-2025", "05-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period1)

        # User 2 tries to rent Jan 5-10 (starts when first ends)
        period2 = RentalPeriod("05-01-2025", "10-01-2025")

        # Should raise error because periods overlap (closed intervals)
        with pytest.raises(VehicleNotAvailable):
            rental_system.rent_vehicle("CAR001", "C001", period2)


# ==================== STAFF MANAGEMENT TESTS ====================

class TestStaffManagementWorkflow:
    """Test staff management capabilities"""

    def test_staff_can_add_new_users(self, rental_system, sample_users):
        """Test: Staff can add new users to the system"""

        # Authenticate as staff
        staff = rental_system.authenticate_user("staff001", "admin123")
        assert staff.get_role() == "staff"

        # Staff adds new individual user
        new_user = IndividualUser("I002", "Bob Lee", "bob@email.com",
                                  "DL789012", "22-07-1985", "password123")
        assert rental_system.add_user(new_user) == True

        # Verify user was added
        found_user = rental_system._find_user_by_id("I002")
        assert found_user is not None
        assert found_user.get_name() == "Bob Lee"

    def test_staff_can_add_new_vehicles(self, rental_system, sample_users, sample_vehicles):
        """Test: Staff can add new vehicles to the fleet"""

        # Authenticate as staff
        staff = rental_system.authenticate_user("staff001", "admin123")

        # Staff adds new vehicle
        new_car = Car("CAR002", "Honda", "Civic", 2023, 55.0)
        assert rental_system.add_vehicle(new_car) == True

        # Verify vehicle was added
        found_vehicle = rental_system._find_vehicle_by_id("CAR002")
        assert found_vehicle is not None
        assert found_vehicle.get_make() == "Honda"

    def test_staff_can_remove_available_vehicle(self, rental_system, sample_users, sample_vehicles):
        """Test: Staff can remove vehicles that are not currently rented"""

        # Staff removes available vehicle
        assert rental_system.remove_vehicle("BIKE001") == True

        # Verify vehicle was removed
        found_vehicle = rental_system._find_vehicle_by_id("BIKE001")
        assert found_vehicle is None

        all_vehicles = rental_system.get_all_vehicles()
        assert len(all_vehicles) == 2  # 3 original - 1 removed

    def test_staff_cannot_remove_rented_vehicle(self, rental_system, sample_users, sample_vehicles):
        """Test: Staff cannot remove vehicles that are currently rented"""

        # Rent the vehicle
        period = RentalPeriod("01-01-2025", "05-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period)

        # Try to remove rented vehicle
        result = rental_system.remove_vehicle("CAR001")
        assert result == False

        # Verify vehicle still exists
        found_vehicle = rental_system._find_vehicle_by_id("CAR001")
        assert found_vehicle is not None

    def test_staff_can_view_all_rental_histories(self, rental_system, sample_users, sample_vehicles):
        """Test: Staff can view rental histories for all users"""

        # Create some rental history
        period1 = RentalPeriod("01-01-2025", "03-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period1)
        rental_system.return_vehicle("CAR001", period1)

        period2 = RentalPeriod("04-01-2025", "06-01-2025")
        rental_system.rent_vehicle("BIKE001", "C001", period2)
        rental_system.return_vehicle("BIKE001", period2)

        # Staff views rental history for specific user
        user_history = rental_system.get_user_rental_history("I001")
        assert len(user_history) == 1
        assert user_history[0]['vehicle'].get_vehicle_id() == "CAR001"

        # Staff views rental history for specific vehicle
        vehicle_history = rental_system.get_vehicle_rentals("BIKE001")
        assert len(vehicle_history) > 0

    def test_staff_can_remove_users(self, rental_system, sample_users):
        """Test: Staff can remove users without active rentals"""

        # Create new user to remove
        user_to_remove = IndividualUser("I999", "Temp User", "temp@email.com",
                                        "DL999", "01-01-2000", "password123")
        rental_system.add_user(user_to_remove)

        # Staff removes user
        result = rental_system.remove_user("I999")
        assert result == True

        # Verify user was removed
        found_user = rental_system._find_user_by_id("I999")
        assert found_user is None


# ==================== ANALYTICS AND REPORTING TESTS ====================

class TestAnalyticsWorkflow:
    """Test analytics and reporting functionality"""

    def test_system_statistics_calculation(self, rental_system, sample_users, sample_vehicles):
        """Test: System calculates statistics correctly"""

        stats = rental_system.get_statistics()

        # Verify vehicle statistics
        assert stats['total_vehicles'] == 3
        assert stats['available_vehicles'] == 3
        assert stats['rented_vehicles'] == 0

        # Rent one vehicle
        period = RentalPeriod("01-01-2025", "05-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period)

        stats = rental_system.get_statistics()
        assert stats['available_vehicles'] == 2
        assert stats['rented_vehicles'] == 1

    def test_revenue_calculation(self, rental_system, sample_users, sample_vehicles):
        """Test: System calculates revenue correctly"""

        # Create rental history
        period1 = RentalPeriod("01-01-2025", "05-01-2025")  # 5 days
        rental_system.rent_vehicle("CAR001", "I001", period1)
        rental_system.return_vehicle("CAR001", period1)
        # Cost: 5 * $50 = $250

        period2 = RentalPeriod("06-01-2025", "12-01-2025")  # 7 days
        rental_system.rent_vehicle("CAR001", "C001", period2)
        rental_system.return_vehicle("CAR001", period2)
        # Cost: 7 * $50 * 0.85 = $297.50

        revenue = rental_system.get_revenue_summary()

        # Total revenue = $250 + $297.50 = $547.50
        assert revenue['total_revenue'] == pytest.approx(547.50, rel=0.01)
        assert revenue['completed_revenue'] == pytest.approx(547.50, rel=0.01)

    def test_most_rented_vehicles_tracking(self, rental_system, sample_users, sample_vehicles):
        """Test: System tracks most rented vehicles"""

        # Create multiple rentals
        period1 = RentalPeriod("01-01-2025", "03-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period1)
        rental_system.return_vehicle("CAR001", period1)

        period2 = RentalPeriod("04-01-2025", "06-01-2025")
        rental_system.rent_vehicle("CAR001", "C001", period2)
        rental_system.return_vehicle("CAR001", period2)

        period3 = RentalPeriod("07-01-2025", "09-01-2025")
        rental_system.rent_vehicle("BIKE001", "I001", period3)
        rental_system.return_vehicle("BIKE001", period3)

        # Get most rented vehicles
        most_rented = rental_system.get_most_rented_vehicles(top=3)

        # CAR001 should be first (2 rentals)
        assert most_rented[0][1] == 2  # rental count
        assert most_rented[0][0].get_vehicle_id() == "CAR001"

        # BIKE001 should be second (1 rental)
        assert most_rented[1][1] == 1


# ==================== ERROR HANDLING TESTS ====================

class TestErrorHandling:
    """Test system error handling and edge cases"""

    def test_rent_nonexistent_vehicle_raises_error(self, rental_system, sample_users):
        """Test: Renting non-existent vehicle raises VehicleNotFound"""

        period = RentalPeriod("01-01-2025", "05-01-2025")

        with pytest.raises(VehicleNotFound):
            rental_system.rent_vehicle("NONEXISTENT", "I001", period)

    def test_rent_by_nonexistent_user_raises_error(self, rental_system, sample_vehicles):
        """Test: Renting by non-existent user raises UserNotFound"""

        period = RentalPeriod("01-01-2025", "05-01-2025")

        with pytest.raises(UserNotFound):
            rental_system.rent_vehicle("CAR001", "NONEXISTENT", period)

    def test_return_nonexistent_rental_handles_gracefully(self, rental_system, sample_users, sample_vehicles):
        """Test: Returning non-existent rental is handled gracefully"""

        period = RentalPeriod("01-01-2025", "05-01-2025")

        # This should not crash, just return None or similar
        try:
            rental_system.return_vehicle("CAR001", period)
            # If it doesn't raise an error, that's acceptable
        except Exception as e:
            # If it raises an error, it should be a specific one
            assert isinstance(e, (ValueError, KeyError))


# ==================== DATA PERSISTENCE TEST ====================

class TestDataPersistence:
    """Test data persistence with pickle"""

    def test_save_and_load_data(self, rental_system, sample_users, sample_vehicles):
        """Test: System can save and load data correctly"""

        # Add rental to system
        period = RentalPeriod("01-01-2025", "05-01-2025")
        rental_system.rent_vehicle("CAR001", "I001", period)

        # Save data
        rental_system.save_data()

        # Reset singleton and create new system with same test file
        test_file = rental_system._data_file
        RentalSystem._instance = None

        # Create new system and load data
        new_system = RentalSystem(data_file=test_file)

        # Verify data was loaded
        assert len(new_system.get_all_users()) == len(sample_users)
        assert len(new_system.get_all_vehicles()) == len(sample_vehicles)

        # Verify active rental was restored
        active_rentals = new_system.get_user_active_rentals("I001")
        assert len(active_rentals) > 0


# ==================== RUN TESTS ====================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])