"""
Staff User class for the rental system
"""
from __future__ import annotations
from app.models.user import User


class StaffUser(User):
    """
    Staff user with full administrative privileges.
    Staff users can manage vehicles, users, and view all rental records.
    """

    def __init__(self, user_id: str, name: str, contact_info: str,
                 password: str = "admin123", employee_id: str = "", department: str = "") -> None:
        """
        Initialize a staff user.

        :param user_id: Unique identifier for the staff user.
        :param name: Staff member's full name.
        :param contact_info: Contact details (phone or email).
        :param password: User password (default: "admin123").
        :param employee_id: Employee ID number (optional).
        :param department: Department name (optional).
        """
        super().__init__(user_id, name, contact_info, password)
        self._employee_id = employee_id
        self._department = department

    # ---------- Staff-specific Getters / Setters ----------

    def get_employee_id(self) -> str:
        """Get the employee ID."""
        return self._employee_id

    def set_employee_id(self, employee_id: str) -> None:
        """Set the employee ID."""
        self._employee_id = employee_id

    def get_department(self) -> str:
        """Get the department."""
        return self._department

    def set_department(self, department: str) -> None:
        """Set the department."""
        self._department = department

    # ---------- Implementation of abstract methods ----------

    def get_role(self) -> str:
        """
        Get the user role.

        :return: "staff"
        """
        return "staff"

    def apply_discount(self, base_cost: float, rental_days: int) -> float:
        """
        Staff users don't participate in rentals as customers.
        Returns base cost without any discount.

        :param base_cost: The base rental cost.
        :param rental_days: Number of rental days.
        :return: Base cost without discount.
        """
        return base_cost

    def __str__(self) -> str:
        """String representation of the staff user."""
        base = super().__str__()
        if self._employee_id:
            base += f" | Employee ID: {self._employee_id}"
        if self._department:
            base += f" | Department: {self._department}"
        return base
