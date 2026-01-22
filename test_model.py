"""
Unit Tests for Vehicle Rental System Models
Tests core business logic in isolation using pytest
"""
import pytest
import os
from datetime import datetime, timedelta
from app.models.individual_user import IndividualUser
from app.models.corporate_user import CorporateUser
from app.models.staff_user import StaffUser
from app.models.car import Car
from app.models.motorbike import Motorbike
from app.models.truck import Truck
from app.models.rental_period import RentalPeriod
from app.models.rental_system import RentalSystem
from app.models.exceptions import VehicleNotFound, VehicleNotAvailable, UserNotFound


# ==================== USER AUTHENTICATION TESTS ====================

class TestUserAuthentication:
    """Test user authentication and password management"""

    def test_individual_user_password_setting(self):
        """Test that passwords are hashed correctly for individual users"""
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "testpass123")

        # Password should be hashed, not stored in plain text
        assert user._password_hash is not None
        assert user._password_hash != "testpass123"

    def test_individual_user_password_verification(self):
        """Test password verification works correctly"""
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "testpass123")

        # Correct password should pass
        assert user.check_password("testpass123") == True

        # Incorrect password should fail
        assert user.check_password("wrongpass") == False
        assert user.check_password("testpass") == False

    def test_corporate_user_authentication(self):
        """Test corporate user authentication"""
        user = CorporateUser("C001", "Tech Corp", "info@tech.com",
                             "REG123", "Technology", "corppass456")

        assert user.check_password("corppass456") == True
        assert user.check_password("wrongpass") == False

    def test_staff_user_authentication(self):
        """Test staff user authentication"""
        user = StaffUser("S001", "Admin", "admin@rental.com",
                         "adminpass789", "EMP001", "Admin")

        assert user.check_password("adminpass789") == True
        assert user.check_password("wrongpass") == False

    def test_password_change(self):
        """Test that users can change their passwords"""
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "oldpass")

        # Change password
        user.set_password("newpass")

        # Old password should fail
        assert user.check_password("oldpass") == False

        # New password should work
        assert user.check_password("newpass") == True


# ==================== DISCOUNT CALCULATION TESTS ====================

class TestDiscountCalculation:
    """Test discount calculations for different user types"""

    def test_corporate_user_discount_always_15_percent(self):
        """Corporate users get 15% discount on all rentals"""
        user = CorporateUser("C001", "Tech Corp", "info@tech.com",
                             "REG123", "Technology", "password123")

        # Test with different rental durations
        base_costs = [100.0, 500.0, 1000.0]
        days = [1, 5, 10]

        for base_cost in base_costs:
            for day in days:
                final_cost = user.apply_discount(base_cost, day)
                expected = base_cost * 0.85  # 15% discount
                assert final_cost == pytest.approx(expected, rel=0.01)

    def test_individual_user_no_discount_under_7_days(self):
        """Individual users get no discount for rentals under 7 days"""
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "password123")

        base_cost = 100.0

        # Test 1-6 days - should have no discount
        for days in range(1, 7):
            final_cost = user.apply_discount(base_cost, days)
            assert final_cost == base_cost

    def test_individual_user_10_percent_discount_7_plus_days(self):
        """Individual users get 10% discount for 7+ day rentals"""
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "password123")

        base_cost = 100.0

        # Test 7+ days - should have 10% discount
        for days in [7, 8, 10, 14, 30]:
            final_cost = user.apply_discount(base_cost, days)
            expected = base_cost * 0.9  # 10% discount
            assert final_cost == pytest.approx(expected, rel=0.01)

    def test_staff_user_no_discount(self):
        """Staff users don't get discounts (they manage the system)"""
        user = StaffUser("S001", "Admin", "admin@rental.com",
                         "password123", "EMP001", "Admin")

        base_cost = 100.0

        # Staff should never get discount
        for days in [1, 7, 14]:
            final_cost = user.apply_discount(base_cost, days)
            assert final_cost == base_cost


# ==================== VEHICLE RENTAL COST TESTS ====================

class TestVehicleRentalCost:
    """Test rental cost calculations for different vehicle types"""

    def test_car_rental_cost_calculation(self):
        """Test car rental cost with user discount"""
        car = Car("CAR001", "Toyota", "Corolla", 2023, 50.0)
        period = RentalPeriod("01-01-2025", "05-01-2025")  # 5 days

        # Corporate user (15% discount)
        corporate = CorporateUser("C001", "Tech Corp", "info@tech.com",
                                  "REG123", "Technology", "password123")
        cost = car.calculate_rental(period, corporate)
        # 5 days * $50 * 0.85 = $212.50
        assert cost == pytest.approx(212.50, rel=0.01)

        # Individual user (no discount for 5 days)
        individual = IndividualUser("I001", "Test User", "test@email.com",
                                    "DL123", "01-01-1990", "password123")
        cost = car.calculate_rental(period, individual)
        # 5 days * $50 = $250.00
        assert cost == pytest.approx(250.00, rel=0.01)

    def test_motorbike_rental_with_eco_discount(self):
        """Test motorbike rental includes 5% eco-friendly discount"""
        bike = Motorbike("BIKE001", "Yamaha", "MT-07", 2023, 30.0)
        period = RentalPeriod("01-01-2025", "06-01-2025")  # 6 days

        # Individual user (no 7-day discount, but gets 5% bike discount)
        individual = IndividualUser("I001", "Test User", "test@email.com",
                                    "DL123", "01-01-1990", "password123")
        cost = bike.calculate_rental(period, individual)
        # 6 days * $30 * 0.95 (bike discount) = $171.00
        assert cost == pytest.approx(171.00, rel=0.01)

        # Corporate user (15% + 5% combined discounts)
        corporate = CorporateUser("C001", "Tech Corp", "info@tech.com",
                                  "REG123", "Technology", "password123")
        cost = bike.calculate_rental(period, corporate)
        # 6 days * $30 * 0.95 (bike) * 0.85 (corporate) = $145.35
        assert cost == pytest.approx(145.35, rel=0.01)

    def test_truck_rental_with_premium(self):
        """Test truck rental includes 10% maintenance premium"""
        truck = Truck("TRUCK001", "Ford", "F-150", 2023, 70.0)
        period = RentalPeriod("01-01-2025", "11-01-2025")  # 11 days

        # Individual user (10% rental discount + 10% truck premium)
        individual = IndividualUser("I001", "Test User", "test@email.com",
                                    "DL123", "01-01-1990", "password123")
        cost = truck.calculate_rental(period, individual)
        # 11 days * $70 * 1.1 (truck) * 0.9 (individual) = $762.30
        assert cost == pytest.approx(762.30, rel=0.01)


# ==================== RENTAL PERIOD TESTS ====================

class TestRentalPeriod:
    """Test rental period validation and duration calculation"""

    def test_valid_rental_period_creation(self):
        """Test creating a valid rental period"""
        period = RentalPeriod("01-01-2025", "05-01-2025")
        assert period.get_start_date() == "01-01-2025"
        assert period.get_end_date() == "05-01-2025"

    def test_rental_period_duration_calculation(self):
        """Test duration calculation includes both start and end days"""
        period = RentalPeriod("01-01-2025", "05-01-2025")
        assert period.calculate_duration() == 5  # Jan 1-5 inclusive

        # Single day rental
        period = RentalPeriod("01-01-2025", "01-01-2025")
        assert period.calculate_duration() == 1

    def test_invalid_date_format_raises_error(self):
        """Test that invalid date format raises ValueError"""
        with pytest.raises(ValueError):
            RentalPeriod("2025-01-01", "2025-01-05")  # Wrong format

        with pytest.raises(ValueError):
            RentalPeriod("01/01/2025", "05/01/2025")  # Wrong separator

    def test_end_before_start_raises_error(self):
        """Test that end date before start date raises ValueError"""
        with pytest.raises(ValueError):
            RentalPeriod("05-01-2025", "01-01-2025")

    def test_rental_period_overlap_detection(self):
        """Test overlap detection between rental periods"""
        period1 = RentalPeriod("01-01-2025", "05-01-2025")
        period2 = RentalPeriod("03-01-2025", "07-01-2025")
        period3 = RentalPeriod("06-01-2025", "10-01-2025")

        # period1 and period2 overlap
        assert period1.overlaps_with(period2) == True
        assert period2.overlaps_with(period1) == True

        # period1 and period3 don't overlap
        assert period1.overlaps_with(period3) == False
        assert period3.overlaps_with(period1) == False


# ==================== VEHICLE AVAILABILITY TESTS ====================

class TestVehicleAvailability:
    """Test vehicle availability checking and rental conflicts"""

    def test_vehicle_available_when_no_current_rentals(self):
        """Test vehicle is available when not rented"""
        car = Car("CAR001", "Toyota", "Corolla", 2023, 50.0)
        period = RentalPeriod("01-01-2025", "05-01-2025")

        assert car.is_available(period) == True

    def test_vehicle_unavailable_when_period_overlaps(self):
        """Test vehicle is unavailable when rental periods overlap"""
        car = Car("CAR001", "Toyota", "Corolla", 2023, 50.0)
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "password123")

        # Add existing rental
        period1 = RentalPeriod("01-01-2025", "05-01-2025")
        car.add_rental(user, period1)

        # Try to rent overlapping period
        period2 = RentalPeriod("03-01-2025", "07-01-2025")
        assert car.is_available(period2) == False

    def test_vehicle_available_for_non_overlapping_periods(self):
        """Test vehicle is available for periods that don't overlap"""
        car = Car("CAR001", "Toyota", "Corolla", 2023, 50.0)
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "password123")

        # Add existing rental
        period1 = RentalPeriod("01-01-2025", "05-01-2025")
        car.add_rental(user, period1)

        # Try to rent non-overlapping period
        period2 = RentalPeriod("06-01-2025", "10-01-2025")
        assert car.is_available(period2) == True

    def test_vehicle_return_makes_it_available(self):
        """Test returning a vehicle makes it available again"""
        car = Car("CAR001", "Toyota", "Corolla", 2023, 50.0)
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "password123")

        # Rent vehicle
        period = RentalPeriod("01-01-2025", "05-01-2025")
        car.add_rental(user, period)
        assert car.is_currently_rented() == True

        # Return vehicle
        car.return_vehicle(period)
        assert car.is_currently_rented() == False

        # Should be available again
        period2 = RentalPeriod("01-01-2025", "05-01-2025")
        assert car.is_available(period2) == True


# ==================== RENTAL SYSTEM TESTS ====================

class TestRentalSystem:
    """Test rental system operations"""

    @pytest.fixture(autouse=True)
    def setup_method(self):
        """Setup clean system for each test"""
        # Remove test data file if it exists
        test_file = "data/test_model_data.pkl"
        if os.path.exists(test_file):
            os.remove(test_file)

        # Reset singleton
        RentalSystem._instance = None

        # Create clean system
        self.system = RentalSystem(data_file=test_file)

        yield

        # Cleanup
        if os.path.exists(test_file):
            os.remove(test_file)
        RentalSystem._instance = None

    def test_add_and_find_user(self):
        """Test adding users to system and retrieving them"""
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "password123")

        # Add user
        assert self.system.add_user(user) == True

        # Find user
        found_user = self.system._find_user_by_id("I001")
        assert found_user is not None
        assert found_user.get_user_id() == "I001"

    def test_add_duplicate_user_fails(self):
        """Test that adding duplicate user ID fails"""
        user1 = IndividualUser("I001", "User 1", "user1@email.com",
                               "DL123", "01-01-1990", "password123")
        user2 = IndividualUser("I001", "User 2", "user2@email.com",
                               "DL456", "01-01-1995", "password456")

        assert self.system.add_user(user1) == True
        assert self.system.add_user(user2) == False

    def test_add_and_find_vehicle(self):
        """Test adding vehicles to system and retrieving them"""
        vehicle = Car("CAR001", "Toyota", "Corolla", 2023, 50.0)

        # Add vehicle
        assert self.system.add_vehicle(vehicle) == True

        # Find vehicle
        found_vehicle = self.system._find_vehicle_by_id("CAR001")
        assert found_vehicle is not None
        assert found_vehicle.get_vehicle_id() == "CAR001"

    def test_user_authentication_in_system(self):
        """Test user authentication through rental system"""
        user = IndividualUser("I001", "Test User", "test@email.com",
                              "DL123", "01-01-1990", "correctpass")
        self.system.add_user(user)

        # Correct credentials
        authenticated = self.system.authenticate_user("I001", "correctpass")
        assert authenticated is not None
        assert authenticated.get_user_id() == "I001"

        # Incorrect password
        authenticated = self.system.authenticate_user("I001", "wrongpass")
        assert authenticated is None

        # Non-existent user
        authenticated = self.system.authenticate_user("I999", "anypass")
        assert authenticated is None

    def test_search_vehicles_by_type(self):
        """Test searching vehicles by type"""
        self.system.add_vehicle(Car("CAR001", "Toyota", "Corolla", 2023, 50.0))
        self.system.add_vehicle(Car("CAR002", "Honda", "Civic", 2023, 55.0))
        self.system.add_vehicle(Motorbike("BIKE001", "Yamaha", "MT-07", 2023, 30.0))

        # Search for cars
        cars = self.system.search_vehicles(vehicle_type="car")
        assert len(cars) == 2

        # Search for motorbikes
        bikes = self.system.search_vehicles(vehicle_type="motorbike")
        assert len(bikes) == 1

    def test_search_vehicles_by_price_range(self):
        """Test searching vehicles by price range"""
        self.system.add_vehicle(Car("CAR001", "Toyota", "Corolla", 2023, 50.0))
        self.system.add_vehicle(Car("CAR002", "Honda", "Civic", 2023, 75.0))
        self.system.add_vehicle(Car("CAR003", "BMW", "3 Series", 2023, 100.0))

        # Search 40-60 range
        vehicles = self.system.search_vehicles(min_price=40.0, max_price=60.0)
        assert len(vehicles) == 1
        assert vehicles[0].get_vehicle_id() == "CAR001"

        # Search 70-80 range
        vehicles = self.system.search_vehicles(min_price=70.0, max_price=80.0)
        assert len(vehicles) == 1
        assert vehicles[0].get_vehicle_id() == "CAR002"


# ==================== RUN TESTS ====================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])