"""
Individual User class for the rental system
"""
from __future__ import annotations
from app.models.user import User


class IndividualUser(User):
    """
    Represents an individual user in the rental system.
    Individual users get a 10% discount for rentals of 7 or more days.
    """

    def __init__(self, user_id: str, name: str, contact_info: str,
                 license_number: str = "", date_of_birth: str = "", password: str = "password123") -> None:
        """
        Initialize an individual user.

        :param user_id: Unique identifier for the user.
        :param name: Individual's full name.
        :param contact_info: Contact details (phone or email).
        :param license_number: Driver's license number (optional).
        :param date_of_birth: Date of birth in DD-MM-YYYY format (optional).
        :param password: User password (default: "password123").
        """
        super().__init__(user_id, name, contact_info, password)
        self._license_number = license_number
        self._date_of_birth = date_of_birth

    # ---------- Individual-specific Getters / Setters ----------

    def get_license_number(self) -> str:
        """Get the license number."""
        return self._license_number

    def set_license_number(self, license_number: str) -> None:
        """Set the license number."""
        self._license_number = license_number

    def get_date_of_birth(self) -> str:
        """Get the date of birth."""
        return self._date_of_birth

    def set_date_of_birth(self, date_of_birth: str) -> None:
        """Set the date of birth."""
        self._date_of_birth = date_of_birth

    # ---------- Implementation of abstract methods ----------

    def get_role(self) -> str:
        """
        Get the user role.

        :return: "individual"
        """
        return "individual"

    def apply_discount(self, base_cost: float, rental_days: int) -> float:
        """
        Apply discount for individual users.
        Individual users get 10% discount for rentals of 7 or more days.

        :param base_cost: The base rental cost before discount.
        :param rental_days: Number of rental days.
        :return: Final cost after applying discount.
        """
        if rental_days >= 7:
            return base_cost * 0.9  # 10% discount
        return base_cost

    def __str__(self) -> str:
        """String representation of the individual user."""
        base = super().__str__()
        if self._license_number:
            base += f" | License: {self._license_number}"
        if self._date_of_birth:
            base += f" | DOB: {self._date_of_birth}"
        return base
