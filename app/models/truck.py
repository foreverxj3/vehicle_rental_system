"""
Truck class for the rental system
"""
from __future__ import annotations
from app.models.vehicle import Vehicle
from app.models.rental_period import RentalPeriod
from app.models.user import User


class Truck(Vehicle):
    """
    Represents a truck in the rental system.
    Inherits from the abstract Vehicle class.
    """

    def __init__(self, vehicle_id: str, make: str, model: str, year: int,
                 daily_rate: float, load_capacity: float = 1000.0, truck_type: str = "Box Truck",
                 image_url: str = "default.jpg") -> None:
        """
        Initialize a truck.

        :param vehicle_id: Unique identifier for the truck.
        :param make: Manufacturer (e.g., Ford, Mercedes).
        :param model: Model (e.g., Transit, Sprinter).
        :param year: Manufacturing year (>= 1886).
        :param daily_rate: Daily rental rate (>= 0).
        :param load_capacity: Load capacity in kg (default: 1000.0).
        :param truck_type: Type of truck (default: "Box Truck").
        :param image_url: Vehicle image filename (default: "default.jpg").
        """
        super().__init__(vehicle_id, make, model, year, daily_rate, image_url)
        self._load_capacity = load_capacity
        self._truck_type = truck_type
        self._image_path = "car1.jpg"

    # ---------- Truck-specific Getters / Setters ----------

    def get_load_capacity(self) -> float:
        """Get the load capacity in kg."""
        return self._load_capacity

    def set_load_capacity(self, load_capacity: float) -> None:
        """
        Set the load capacity.

        :param load_capacity: Load capacity in kg (must be > 0).
        :raises ValueError: If load_capacity is not positive.
        """
        if load_capacity <= 0:
            raise ValueError("Load capacity must be positive")
        self._load_capacity = load_capacity

    def get_truck_type(self) -> str:
        """Get the truck type."""
        return self._truck_type

    def set_truck_type(self, truck_type: str) -> None:
        """Set the truck type."""
        self._truck_type = truck_type

    # ---------- Implementation of abstract methods ----------

    def calculate_rental(self, rental_period: RentalPeriod, renter: User) -> float:
        """
        Calculate and return the total rental cost for the truck.
        Trucks have a premium of 10% due to higher maintenance costs.

        :param rental_period: The rental period.
        :param renter: The renter (for discount calculations).
        :return: Total cost for the rental.
        """
        days = rental_period.calculate_duration()
        total = days * self.get_daily_rate()

        # Truck premium for higher maintenance (10% increase)
        total *= 1.1

        # Apply renter-specific discount
        total = renter.apply_discount(total, days)

        return round(total, 2)

    def __str__(self) -> str:
        """String representation of the truck."""
        base = (f"Truck[{self.get_vehicle_id()}] {self.get_make()} {self.get_model()} "
                f"({self.get_year()}) - ${self.get_daily_rate():.2f}/day "
                f"| {self._load_capacity}kg capacity, {self._truck_type}")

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
