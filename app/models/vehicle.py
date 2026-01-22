"""
Vehicle base class and rental record class
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Optional
from app.models.rental_period import RentalPeriod
from app.models.user import User


class RentalRecord:
    """
    Represents a single rental record for a vehicle.
    """

    def __init__(self, renter: User, rental_period: RentalPeriod, rental_cost: float) -> None:
        """
        Initialize a vehicle rental record.

        :param renter: The renter of the vehicle.
        :param rental_period: The rental period.
        :param rental_cost: The cost of the rental.
        """
        self._renter = renter
        self._rental_period = rental_period
        self._rental_cost = rental_cost

    def get_renter(self) -> User:
        return self._renter

    def get_rental_period(self) -> RentalPeriod:
        return self._rental_period

    def get_rental_cost(self) -> float:
        return self._rental_cost

    def __str__(self) -> str:
        return f"Rental by {self._renter.get_name()} for {self._rental_period} - ${self._rental_cost:.2f}"


class Vehicle(ABC):
    """
    Abstract base class representing a generic vehicle in the rental system.
    """

    def __init__(self, vehicle_id: str, make: str, model: str, year: int, 
                 daily_rate: float, image_url: str = "default.jpg") -> None:
        """
        Initialize a vehicle.

        :param vehicle_id: Unique identifier for the vehicle.
        :param make: Manufacturer (e.g., Toyota, Honda).
        :param model: Model (e.g., Camry, Civic).
        :param year: Manufacturing year (>= 1886).
        :param daily_rate: Daily rental rate (>= 0).
        :param image_url: Filename of vehicle image (default: "default.jpg").
        """
        self._vehicle_id = vehicle_id
        self._make = make
        self._model = model
        self._year = 1886  # temp, will be set via setter validation
        self._daily_rate = 0.0  # temp, will be set via setter validation
        self.set_year(year)
        self.set_daily_rate(daily_rate)

        # Support multiple rentals - list of active and past rentals
        self._rental_history: List[RentalRecord] = []
        self._current_rentals: List[RentalRecord] = []
        
        # Extended attributes
        self._image_url = image_url
        self._status = "available"  # available/rented/maintenance
        self._image_path = "car1.jpg"

    # ---------- Extended Getters / Setters ----------

    def get_image_url(self) -> str:
        """Get the vehicle image URL."""
        return self._image_url

    def set_image_url(self, image_url: str) -> None:
        """Set the vehicle image URL."""
        self._image_url = image_url

    def get_status(self) -> str:
        """Get the vehicle status."""
        return self._status

    def set_status(self, status: str) -> None:
        """
        Set the vehicle status.
        
        :param status: Must be one of: available, rented, maintenance
        :raises ValueError: If status is invalid
        """
        if status not in ["available", "rented", "maintenance"]:
            raise ValueError("Invalid status. Must be: available, rented, or maintenance")
        self._status = status

    # ---------- Getters / Setters ----------

    def get_vehicle_id(self) -> str:
        """Get the vehicle ID."""
        return self._vehicle_id

    def set_vehicle_id(self, vehicle_id: str) -> None:
        """Set the vehicle ID."""
        self._vehicle_id = vehicle_id

    def get_make(self) -> str:
        """Get the vehicle make."""
        return self._make

    def set_make(self, make: str) -> None:
        """Set the vehicle make."""
        self._make = make

    def get_model(self) -> str:
        """Get the vehicle model."""
        return self._model

    def set_model(self, model: str) -> None:
        """Set the vehicle model."""
        self._model = model

    def get_year(self) -> int:
        """Get the vehicle year."""
        return self._year

    def set_year(self, year: int) -> None:
        """
        Set the vehicle year.

        :param year: Year (must be >= 1886).
        :raises ValueError: If year is less than 1886.
        """
        if year < 1886:
            raise ValueError("year must be >= 1886")
        self._year = year

    def get_daily_rate(self) -> float:
        """Get the daily rental rate."""
        return self._daily_rate

    def set_daily_rate(self, daily_rate: float) -> None:
        """
        Set the daily rental rate.

        :param daily_rate: Daily rate (must be >= 0).
        :raises ValueError: If daily_rate is negative.
        """
        if daily_rate < 0:
            raise ValueError("daily_rate must be >= 0")
        self._daily_rate = float(daily_rate)

    def get_rental_history(self) -> List[RentalRecord]:
        """Get the complete rental history."""
        return self._rental_history.copy()

    def get_current_rentals(self) -> List[RentalRecord]:
        """Get currently active rentals."""
        return self._current_rentals.copy()

    # ---------- Business logic ----------

    @abstractmethod
    def calculate_rental(self, rental_period: RentalPeriod, renter: User) -> float:
        """
        Calculate the total rental cost for the given period and renter.
        This method should be implemented by subclasses to handle vehicle-specific
        pricing and renter-specific discounts.

        :param rental_period: The rental period.
        :param renter: The renter (for discount calculations).
        :return: Total cost for the rental.
        """
        pass

    def is_available(self, rental_period: RentalPeriod) -> bool:
        """
        Check whether the vehicle is available for the given period.
        The vehicle is available if no current rental overlaps with the requested period.

        :param rental_period: The requested rental period.
        :return: True if available, False otherwise.
        """
        for current_rental in self._current_rentals:
            if current_rental.get_rental_period().overlaps_with(rental_period):
                return False
        return True

    def add_rental(self, renter: User, rental_period: RentalPeriod) -> float:
        """
        Add a new rental for this vehicle.

        :param renter: The renter.
        :param rental_period: The rental period.
        :return: The rental cost.
        :raises ValueError: If the vehicle is not available for the period.
        """
        if not self.is_available(rental_period):
            raise ValueError(f"Vehicle {self._vehicle_id} is not available for the requested period.")

        cost = self.calculate_rental(rental_period, renter)
        rental = RentalRecord(renter, rental_period, cost)
        self._current_rentals.append(rental)
        return cost

    def return_vehicle(self, rental_period: RentalPeriod) -> Optional[RentalRecord]:
        """
        Return the vehicle for a specific rental period.

        :param rental_period: The rental period to return.
        :return: The returned rental record, or None if not found.
        """
        for i, rental in enumerate(self._current_rentals):
            if (rental.get_rental_period().get_start_date() == rental_period.get_start_date() and
                    rental.get_rental_period().get_end_date() == rental_period.get_end_date()):
                returned_rental = self._current_rentals.pop(i)
                self._rental_history.append(returned_rental)
                return returned_rental
        return None

    def is_currently_rented(self) -> bool:
        """Check if the vehicle has any current rentals."""
        return len(self._current_rentals) > 0

    # ---------- Abstract methods ----------

    @abstractmethod
    def __str__(self) -> str:
        """String representation of the vehicle. Must be implemented by subclasses."""
        pass
