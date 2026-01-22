"""
Rental System - Main management class for the vehicle rental application
"""
from __future__ import annotations
import pickle
import os
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.models.vehicle import Vehicle
from app.models.user import User
from app.models.rental_period import RentalPeriod
from app.models.exceptions import VehicleNotFound, VehicleNotAvailable, UserNotFound


class RentalSystem:
    """
    Manages collections of vehicles and users, providing methods for
    vehicle rental operations and data persistence.
    """

    _instance = None  # Singleton pattern

    def __new__(cls, data_file: str = None):
        """Implement singleton pattern"""
        if cls._instance is None:
            cls._instance = super(RentalSystem, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, data_file: str = "data/rental_data.pkl") -> None:
        """
        Initialize the vehicle rental system.

        :param data_file: File path for data persistence.
        """
        if self._initialized:
            return

        self._vehicles: List[Vehicle] = []
        self._users: List[User] = []
        self._data_file = data_file
        self._initialized = True
        self.load_data()

    # ---------- Data Persistence ----------

    def save_data(self) -> None:
        """Save all rental data to file using pickle."""
        try:
            # Create directory if it doesn't exist
            dir_path = os.path.dirname(self._data_file)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)

            data = {
                'vehicles': self._vehicles,
                'users': self._users
            }

            # Use builtins.open explicitly to avoid any namespace issues
            import builtins
            with builtins.open(self._data_file, 'wb') as f:
                pickle.dump(data, f)
            print(f"[OK] Data saved to {self._data_file}")
        except PermissionError as e:
            print(f"[ERROR] Permission denied when saving data: {e}")
        except OSError as e:
            print(f"[ERROR] OS error when saving data: {e}")
        except Exception as e:
            print(f"[ERROR] Failed to save data: {e}")
            import traceback
            traceback.print_exc()

    def load_data(self) -> None:
        """Load rental data from file using pickle."""
        if not os.path.exists(self._data_file):
            print(f"[INFO] No existing data file found at {self._data_file}. Starting with empty data.")
            return

        try:
            import builtins
            with builtins.open(self._data_file, 'rb') as f:
                data = pickle.load(f)
            self._vehicles = data.get('vehicles', [])
            self._users = data.get('users', [])
            print(f"[OK] Data loaded from {self._data_file}")
            print(f"     Loaded {len(self._vehicles)} vehicles and {len(self._users)} users")
        except FileNotFoundError:
            print(f"[WARN] Data file not found. Starting with empty data.")
        except pickle.UnpicklingError as e:
            print(f"[ERROR] Failed to unpickle data: {e}")
            print("[INFO] Starting with empty data.")
        except Exception as e:
            print(f"[ERROR] Failed to load data: {e}")
            print("[INFO] Starting with empty data.")
            import traceback
            traceback.print_exc()

    # ---------- Helper Methods ----------

    def _find_vehicle_by_id(self, vehicle_id: str) -> Optional[Vehicle]:
        """Find a vehicle by its ID."""
        for v in self._vehicles:
            if v.get_vehicle_id() == vehicle_id:
                return v
        return None

    def _find_user_by_id(self, user_id: str) -> Optional[User]:
        """Find a user by their ID."""
        for u in self._users:
            if u.get_user_id() == user_id:
                return u
        return None

    # ---------- Authentication ----------

    def authenticate_user(self, user_id: str, password: str) -> Optional[User]:
        """
        Authenticate a user with user_id and password.

        :param user_id: User ID
        :param password: Plain text password
        :return: User object if authentication successful, None otherwise
        """
        user = self._find_user_by_id(user_id)
        if user and user.check_password(password) and user.is_active():
            return user
        return None

    # ---------- Vehicle Management ----------

    def add_vehicle(self, vehicle: Vehicle) -> bool:
        """
        Add a vehicle to the system.

        :param vehicle: The vehicle to add.
        :return: True if added successfully, False if vehicle ID already exists.
        """
        try:
            if self._find_vehicle_by_id(vehicle.get_vehicle_id()):
                print(f"[WARN] Vehicle ID {vehicle.get_vehicle_id()} already exists. Not added.")
                return False
            self._vehicles.append(vehicle)
            print(f"[OK] Vehicle {vehicle.get_vehicle_id()} added.")
            self.save_data()
            return True
        except Exception as e:
            print(f"[ERROR] Failed to add vehicle: {e}")
            import traceback
            traceback.print_exc()
            return False

    def remove_vehicle(self, vehicle_id: str) -> bool:
        """
        Remove a vehicle from the system.

        :param vehicle_id: ID of the vehicle to remove.
        :return: True if removed successfully.
        :raises VehicleNotFound: If vehicle is not found.
        """
        vehicle = self._find_vehicle_by_id(vehicle_id)
        if vehicle is None:
            raise VehicleNotFound(vehicle_id)

        if vehicle.is_currently_rented():
            print(f"[WARN] Cannot remove vehicle {vehicle_id} - currently rented.")
            return False

        self._vehicles.remove(vehicle)
        print(f"[OK] Vehicle {vehicle_id} removed.")
        self.save_data()
        return True

    def get_all_vehicles(self) -> List[Vehicle]:
        """Get all vehicles in the system."""
        return self._vehicles.copy()

    def get_available_vehicles(self) -> List[Vehicle]:
        """Get all available vehicles."""
        return [v for v in self._vehicles if not v.is_currently_rented()]

    # ---------- Vehicle Search and Filter ----------

    def search_vehicles(self, vehicle_type: str = None, make: str = None,
                        min_price: float = None, max_price: float = None) -> List[Vehicle]:
        """
        Search and filter vehicles.

        :param vehicle_type: Filter by vehicle type (car, motorbike, truck)
        :param make: Filter by make/brand
        :param min_price: Minimum daily rate
        :param max_price: Maximum daily rate
        :return: List of matching vehicles
        """
        results = self._vehicles.copy()

        if vehicle_type:
            results = [v for v in results
                       if type(v).__name__.lower() == vehicle_type.lower()]

        if make:
            results = [v for v in results
                       if make.lower() in v.get_make().lower()]

        if min_price is not None:
            results = [v for v in results
                       if v.get_daily_rate() >= min_price]

        if max_price is not None:
            results = [v for v in results
                       if v.get_daily_rate() <= max_price]

        return results

    def get_all_makes(self) -> List[str]:
        """Get list of all unique vehicle makes."""
        makes = set()
        for vehicle in self._vehicles:
            makes.add(vehicle.get_make())
        return sorted(list(makes))

    # ---------- User Management ----------

    def add_user(self, user: User) -> bool:
        """
        Add a user to the system.

        :param user: The user to add.
        :return: True if added successfully, False if user ID already exists.
        """
        try:
            if self._find_user_by_id(user.get_user_id()):
                print(f"[WARN] User ID {user.get_user_id()} already exists. Not added.")
                return False
            self._users.append(user)
            print(f"[OK] User {user.get_name()} added.")
            self.save_data()
            return True
        except Exception as e:
            print(f"[ERROR] Failed to add user: {e}")
            import traceback
            traceback.print_exc()
            return False

    def remove_user(self, user_id: str) -> bool:
        """
        Remove a user from the system.

        :param user_id: ID of the user to remove.
        :return: True if removed successfully.
        :raises UserNotFound: If user is not found.
        """
        user = self._find_user_by_id(user_id)
        if user is None:
            raise UserNotFound(user_id)

        # Check if user has active rentals
        active_rentals = self.get_user_active_rentals(user_id)
        if active_rentals:
            print(f"[WARN] Cannot remove user {user_id} - has active rentals.")
            return False

        self._users.remove(user)
        print(f"[OK] User {user_id} removed.")
        self.save_data()
        return True

    def get_all_users(self) -> List[User]:
        """Get all users in the system."""
        return self._users.copy()

    def get_users_by_role(self, role: str) -> List[User]:
        """Get all users with a specific role."""
        return [u for u in self._users if u.get_role() == role]

    # ---------- Rental Operations ----------

    def rent_vehicle(self, vehicle_id: str, user_id: str, rental_period: RentalPeriod) -> bool:
        """
        Rent a vehicle to a user for the specified period.

        :param vehicle_id: ID of the vehicle to rent.
        :param user_id: ID of the user.
        :param rental_period: The rental period.
        :return: True if rental was successful.
        :raises VehicleNotFound: If vehicle is not found.
        :raises UserNotFound: If user is not found.
        :raises VehicleNotAvailable: If vehicle is not available for the period.
        """
        print(f"[DEBUG] Attempting to rent vehicle {vehicle_id} to user {user_id} for period {rental_period}")

        vehicle = self._find_vehicle_by_id(vehicle_id)
        if vehicle is None:
            print(f"[ERROR] Vehicle {vehicle_id} not found")
            raise VehicleNotFound(vehicle_id)

        user = self._find_user_by_id(user_id)
        if user is None:
            print(f"[ERROR] User {user_id} not found")
            raise UserNotFound(user_id)

        if not vehicle.is_available(rental_period):
            print(f"[ERROR] Vehicle {vehicle_id} not available for period {rental_period}")
            raise VehicleNotAvailable(vehicle_id, str(rental_period))

        # Perform the rental
        cost = vehicle.add_rental(user, rental_period)
        vehicle.set_status("rented")
        print(f"[OK] Vehicle {vehicle_id} rented to {user.get_name()} "
              f"for {rental_period}. Cost: ${cost:.2f}")
        self.save_data()
        return True

    def return_vehicle(self, vehicle_id: str, rental_period: RentalPeriod) -> bool:
        """
        Return a rented vehicle for a specific rental period.

        :param vehicle_id: ID of the vehicle to return.
        :param rental_period: The rental period to return.
        :return: True if return was successful.
        :raises VehicleNotFound: If vehicle is not found.
        """
        vehicle = self._find_vehicle_by_id(vehicle_id)
        if vehicle is None:
            raise VehicleNotFound(vehicle_id)

        returned_rental = vehicle.return_vehicle(rental_period)
        if returned_rental is None:
            print(f"[FAIL] No matching rental found for vehicle {vehicle_id} "
                  f"and period {rental_period}")
            return False

        # Update vehicle status
        if not vehicle.is_currently_rented():
            vehicle.set_status("available")

        print(f"[OK] Vehicle {vehicle_id} returned from "
              f"{returned_rental.get_renter().get_name()}. "
              f"Period: {returned_rental.get_rental_period()}. "
              f"Final amount: ${returned_rental.get_rental_cost():.2f}")
        self.save_data()
        return True

    def get_user_active_rentals(self, user_id: str) -> List[Dict]:
        """Get all active rentals for a specific user."""
        rentals = []
        for vehicle in self._vehicles:
            for rental in vehicle.get_current_rentals():
                if rental.get_renter().get_user_id() == user_id:
                    rentals.append({
                        'vehicle': vehicle,
                        'rental': rental
                    })
        return rentals

    def get_user_rental_history(self, user_id: str) -> List[Dict]:
        """Get rental history for a specific user."""
        history = []
        for vehicle in self._vehicles:
            for rental in vehicle.get_rental_history():
                if rental.get_renter().get_user_id() == user_id:
                    history.append({
                        'vehicle': vehicle,
                        'rental': rental
                    })
        return history

    def get_vehicle_rentals(self, vehicle_id: str) -> List:
        """Get all rentals (current and history) for a specific vehicle."""
        vehicle = self._find_vehicle_by_id(vehicle_id)
        if not vehicle:
            return []
        return vehicle.get_current_rentals() + vehicle.get_rental_history()

    # ---------- Statistics and Analytics ----------

    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics."""
        total_vehicles = len(self._vehicles)
        rented_vehicles = len([v for v in self._vehicles if v.is_currently_rented()])
        available_vehicles = total_vehicles - rented_vehicles
        total_users = len(self._users)

        vehicle_types = {}
        for vehicle in self._vehicles:
            vehicle_type = type(vehicle).__name__
            vehicle_types[vehicle_type] = vehicle_types.get(vehicle_type, 0) + 1

        user_types = {}
        for user in self._users:
            user_type = user.get_role()
            user_types[user_type] = user_types.get(user_type, 0) + 1

        return {
            'total_vehicles': total_vehicles,
            'available_vehicles': available_vehicles,
            'rented_vehicles': rented_vehicles,
            'total_users': total_users,
            'vehicle_types': vehicle_types,
            'user_types': user_types
        }

    def get_most_rented_vehicles(self, top: int = 5) -> List[tuple]:
        """Get most rented vehicles."""
        vehicle_rental_counts = []
        for vehicle in self._vehicles:
            total_rentals = len(vehicle.get_rental_history()) + len(vehicle.get_current_rentals())
            vehicle_rental_counts.append((vehicle, total_rentals))

        vehicle_rental_counts.sort(key=lambda x: x[1], reverse=True)
        return vehicle_rental_counts[:top]

    def get_revenue_summary(self) -> Dict[str, float]:
        """Calculate total revenue from all rentals."""
        total_revenue = 0.0
        completed_revenue = 0.0
        active_revenue = 0.0

        for vehicle in self._vehicles:
            for rental in vehicle.get_rental_history():
                completed_revenue += rental.get_rental_cost()
            for rental in vehicle.get_current_rentals():
                active_revenue += rental.get_rental_cost()

        total_revenue = completed_revenue + active_revenue

        return {
            'total_revenue': total_revenue,
            'completed_revenue': completed_revenue,
            'active_revenue': active_revenue
        }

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

    # ---------- Display Methods (for backward compatibility) ----------

    def display_available_vehicles(self) -> None:
        """Display all vehicles that are not currently rented."""
        print("\n=== AVAILABLE VEHICLES ===")
        available_vehicles = self.get_available_vehicles()

        if not available_vehicles:
            print("(none)")
            return

        for vehicle in available_vehicles:
            print(vehicle)

    def display_all_vehicles(self) -> None:
        """Display all vehicles in the system."""
        print("\n=== ALL VEHICLES ===")
        if not self._vehicles:
            print("(none)")
            return

        for vehicle in self._vehicles:
            print(vehicle)

    def display_users(self) -> None:
        """Display all registered users."""
        print("\n=== USERS ===")
        if not self._users:
            print("(none)")
            return

        for user in self._users:
            print(user)

    def display_statistics(self) -> None:
        """Display system statistics."""
        stats = self.get_statistics()
        print("\n=== SYSTEM STATISTICS ===")
        print(f"Total Vehicles: {stats['total_vehicles']}")
        print(f"Available Vehicles: {stats['available_vehicles']}")
        print(f"Rented Vehicles: {stats['rented_vehicles']}")
        print(f"Total Users: {stats['total_users']}")

        print("\nVehicle Types:")
        for vehicle_type, count in stats['vehicle_types'].items():
            print(f"  {vehicle_type}: {count}")

        print("\nUser Types:")
        for user_type, count in stats['user_types'].items():
            print(f"  {user_type}: {count}")

    # ---------- Cleanup ----------

    def __del__(self) -> None:
        """Destructor to save data when the object is destroyed."""
        if hasattr(self, '_initialized') and self._initialized:
            try:
                self.save_data()
            except Exception as e:
                print(f"[ERROR] Failed to save data in destructor: {e}")