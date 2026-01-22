"""
Motorbike class for the rental system
"""
from __future__ import annotations
from app.models.vehicle import Vehicle
from app.models.rental_period import RentalPeriod
from app.models.user import User


class Motorbike(Vehicle):
    """
    Represents a motorbike in the rental system.
    Inherits from the abstract Vehicle class.
    """

    def __init__(self, vehicle_id: str, make: str, model: str, year: int,
                 daily_rate: float, engine_size: int = 250, bike_type: str = "Standard",
                 image_url: str = "default.jpg") -> None:
        """
        Initialize a motorbike.

        :param vehicle_id: Unique identifier for the motorbike.
        :param make: Manufacturer (e.g., Honda, Yamaha).
        :param model: Model (e.g., CBR, MT).
        :param year: Manufacturing year (>= 1886).
        :param daily_rate: Daily rental rate (>= 0).
        :param engine_size: Engine size in CC (default: 250).
        :param bike_type: Type of bike (default: "Standard").
        :param image_url: Vehicle image filename (default: "default.jpg").
        """
        super().__init__(vehicle_id, make, model, year, daily_rate, image_url)
        self._engine_size = engine_size
        self._bike_type = bike_type
        self._image_path = "car1.jpg"

    # ---------- Motorbike-specific Getters / Setters ----------

    def get_engine_size(self) -> int:
        """Get the engine size in CC."""
        return self._engine_size

    def set_engine_size(self, engine_size: int) -> None:
        """
        Set the engine size.

        :param engine_size: Engine size in CC (must be > 0).
        :raises ValueError: If engine_size is not positive.
        """
        if engine_size <= 0:
            raise ValueError("Engine size must be positive")
        self._engine_size = engine_size

    def get_bike_type(self) -> str:
        """Get the bike type."""
        return self._bike_type

    def set_bike_type(self, bike_type: str) -> None:
        """Set the bike type."""
        self._bike_type = bike_type

    # ---------- Implementation of abstract methods ----------

    def calculate_rental(self, rental_period: RentalPeriod, renter: User) -> float:
        """
        Calculate and return the total rental cost for the motorbike.
        Motorbikes have a 5% discount for being eco-friendly.

        :param rental_period: The rental period.
        :param renter: The renter (for discount calculations).
        :return: Total cost for the rental.
        """
        days = rental_period.calculate_duration()
        total = days * self.get_daily_rate()

        # Motorbike eco-friendly discount (5%)
        total *= 0.95

        # Apply renter-specific discount
        total = renter.apply_discount(total, days)

        return round(total, 2)

    def __str__(self) -> str:
        """String representation of the motorbike."""
        base = (f"Motorbike[{self.get_vehicle_id()}] {self.get_make()} {self.get_model()} "
                f"({self.get_year()}) - ${self.get_daily_rate():.2f}/day "
                f"| {self._engine_size}CC {self._bike_type}")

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
