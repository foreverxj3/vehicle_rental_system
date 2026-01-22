"""
Custom exceptions for the Vehicle Rental System.
"""


class VehicleNotFound(Exception):
    """Raised when a vehicle with the specified ID is not found."""

    def __init__(self, vehicle_id: str) -> None:
        self.vehicle_id = vehicle_id
        super().__init__(f"Vehicle with ID '{vehicle_id}' not found.")


class VehicleNotAvailable(Exception):
    """Raised when a vehicle is not available for the requested rental period."""

    def __init__(self, vehicle_id: str, rental_period: str) -> None:
        self.vehicle_id = vehicle_id
        self.rental_period = rental_period
        super().__init__(f"Vehicle '{vehicle_id}' is not available for period {rental_period}.")


class UserNotFound(Exception):
    """Raised when a user with the specified ID is not found."""

    def __init__(self, user_id: str) -> None:
        self.user_id = user_id
        super().__init__(f"User with ID '{user_id}' not found.")


class InvalidRentalPeriod(Exception):
    """Raised when an invalid rental period is provided."""

    def __init__(self, message: str) -> None:
        super().__init__(f"Invalid rental period: {message}")