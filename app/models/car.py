"""
Car class for the rental system
"""
from __future__ import annotations
from app.models.vehicle import Vehicle
from app.models.rental_period import RentalPeriod
from app.models.user import User


class Car(Vehicle):
    """
    Represents a car in the rental system.
    Inherits from the abstract Vehicle class.
    """

    def __init__(self, vehicle_id: str, make: str, model: str, year: int,
                 daily_rate: float, num_doors: int = 4, fuel_type: str = "Petrol",
                 image_url: str = "default.jpg") -> None:
        """
        Initialize a car.

        :param vehicle_id: Unique identifier for the car.
        :param make: Manufacturer (e.g., Toyota, Honda).
        :param model: Model (e.g., Camry, Civic).
        :param year: Manufacturing year (>= 1886).
        :param daily_rate: Daily rental rate (>= 0).
        :param num_doors: Number of doors (default: 4).
        :param fuel_type: Type of fuel (default: "Petrol").
        :param image_url: Vehicle image filename (default: "default.jpg").
        """
        super().__init__(vehicle_id, make, model, year, daily_rate, image_url)
        self._num_doors = num_doors
        self._fuel_type = fuel_type
        self._image_path = "car1.jpg"

    # ---------- Car-specific Getters / Setters ----------

    def get_num_doors(self) -> int:
        """Get the number of doors."""
        return self._num_doors

    def set_num_doors(self, num_doors: int) -> None:
        """
        Set the number of doors.

        :param num_doors: Number of doors (must be > 0).
        :raises ValueError: If num_doors is not positive.
        """
        if num_doors <= 0:
            raise ValueError("Number of doors must be positive")
        self._num_doors = num_doors

    def get_fuel_type(self) -> str:
        """Get the fuel type."""
        return self._fuel_type

    def set_fuel_type(self, fuel_type: str) -> None:
        """Set the fuel type."""
        self._fuel_type = fuel_type

    # ---------- Implementation of abstract methods ----------

    def calculate_rental(self, rental_period: RentalPeriod, renter: User) -> float:
        """
        Calculate and return the total rental cost for the car.

        :param rental_period: The rental period.
        :param renter: The renter (for discount calculations).
        :return: Total cost for the rental.
        """
        days = rental_period.calculate_duration()
        total = days * self.get_daily_rate()

        # Apply renter-specific discount
        total = renter.apply_discount(total, days)

        return round(total, 2)

    def __str__(self) -> str:
        """String representation of the car."""
        base = (f"Car[{self.get_vehicle_id()}] {self.get_make()} {self.get_model()} "
                f"({self.get_year()}) - ${self.get_daily_rate():.2f}/day "
                f"| {self._num_doors} doors, {self._fuel_type}")

        current_rentals = self.get_current_rentals()
        if current_rentals:
            rental_info = " | RENTED: "
            rental_details = []
            for rental in current_rentals:
                rental_details.append(f"{rental.get_renter().get_name()} "
                                      f"({rental.get_rental_period()})")
            rental_info += ", ".join(rental_details)
            return base + rental_info
        return base + " | AVAILABLE"
