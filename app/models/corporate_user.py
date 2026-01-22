"""
Corporate User class for the rental system
"""
from __future__ import annotations
from app.models.user import User


class CorporateUser(User):
    """
    Represents a corporate user in the rental system.
    Corporate users receive a fixed 15% discount on all rentals.
    """

    def __init__(self, user_id: str, name: str, contact_info: str,
                 company_registration: str = "", business_type: str = "", password: str = "password123") -> None:
        """
        Initialize a corporate user.

        :param user_id: Unique identifier for the user.
        :param name: Company name.
        :param contact_info: Contact details (phone or email).
        :param company_registration: Company registration number (optional).
        :param business_type: Type of business (optional).
        :param password: User password (default: "password123").
        """
        super().__init__(user_id, name, contact_info, password)
        self._company_registration = company_registration
        self._business_type = business_type

    # ---------- Corporate-specific Getters / Setters ----------

    def get_company_registration(self) -> str:
        """Get the company registration number."""
        return self._company_registration

    def set_company_registration(self, company_registration: str) -> None:
        """Set the company registration number."""
        self._company_registration = company_registration

    def get_business_type(self) -> str:
        """Get the business type."""
        return self._business_type

    def set_business_type(self, business_type: str) -> None:
        """Set the business type."""
        self._business_type = business_type

    # ---------- Implementation of abstract methods ----------

    def get_role(self) -> str:
        """
        Get the user role.

        :return: "corporate"
        """
        return "corporate"

    def apply_discount(self, base_cost: float, rental_days: int) -> float:
        """
        Apply discount for corporate users.
        Corporate users get a fixed 15% discount on all rentals.

        :param base_cost: The base rental cost before discount.
        :param rental_days: Number of rental days (not used for corporate discount).
        :return: Final cost after applying 15% discount.
        """
        return base_cost * 0.85  # 15% discount

    def __str__(self) -> str:
        """String representation of the corporate user."""
        base = super().__str__()
        if self._company_registration:
            base += f" | Reg: {self._company_registration}"
        if self._business_type:
            base += f" | Type: {self._business_type}"
        return base
