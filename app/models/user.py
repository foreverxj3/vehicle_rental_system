"""
User base class with authentication support
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from werkzeug.security import generate_password_hash, check_password_hash


class User(ABC):
    """
    Abstract base class representing a user in the rental system.
    Supports authentication and role-based access.
    """

    def __init__(self, user_id: str, name: str, contact_info: str, password: str = None) -> None:
        """
        Initialize a user.

        :param user_id: Unique identifier for the user.
        :param name: User's full name or company name.
        :param contact_info: Contact details (phone or email).
        :param password: Plain text password (will be hashed).
        """
        self._user_id = user_id
        self._name = name
        self._contact_info = contact_info
        self._password_hash = None
        if password:
            self.set_password(password)
        self._is_active = True

    # ---------- Password Management ----------

    def set_password(self, password: str) -> None:
        """Set password hash from plain text password."""
        self._password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verify password against stored hash."""
        if not self._password_hash:
            return False
        return check_password_hash(self._password_hash, password)

    # ---------- Getters / Setters ----------

    def get_user_id(self) -> str:
        """Get the user ID."""
        return self._user_id

    def set_user_id(self, user_id: str) -> None:
        """Set the user ID."""
        self._user_id = user_id

    def get_name(self) -> str:
        """Get the user name."""
        return self._name

    def set_name(self, name: str) -> None:
        """Set the user name."""
        self._name = name

    def get_contact_info(self) -> str:
        """Get the contact information."""
        return self._contact_info

    def set_contact_info(self, contact_info: str) -> None:
        """Set the contact information."""
        self._contact_info = contact_info

    def get_contact(self) -> str:
        """Alias for get_contact_info() for template compatibility."""
        return self.get_contact_info()

    def is_active(self) -> bool:
        """Check if the user account is active."""
        return self._is_active

    def activate(self) -> None:
        """Activate the user account."""
        self._is_active = True

    def deactivate(self) -> None:
        """Deactivate the user account."""
        self._is_active = False

    # ---------- Abstract methods ----------

    @abstractmethod
    def get_role(self) -> str:
        """
        Get the user role (e.g., 'individual', 'corporate', 'staff').

        :return: String describing the user role.
        """
        pass

    @abstractmethod
    def apply_discount(self, base_cost: float, rental_days: int) -> float:
        """
        Apply appropriate discount based on the user type and rental duration.

        :param base_cost: The base rental cost before discount.
        :param rental_days: Number of rental days.
        :return: Final cost after applying discount.
        """
        pass

    # ---------- Dunder ----------

    def __str__(self) -> str:
        """String representation of the user."""
        return f"{self.get_role().title()}[{self._user_id}] {self._name} ({self._contact_info})"


# For backward compatibility with Assignment 2 code
class Renter(User):
    """
    Alias for User class to maintain backward compatibility.
    """

    def get_renter_id(self) -> str:
        """Alias for get_user_id()"""
        return self.get_user_id()

    def set_renter_id(self, renter_id: str) -> None:
        """Alias for set_user_id()"""
        self.set_user_id(renter_id)

    def get_renter_type(self) -> str:
        """Alias for get_role() with capitalized format"""
        return self.get_role().title()