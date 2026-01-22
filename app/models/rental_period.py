from __future__ import annotations

from datetime import datetime
from typing import Optional


class RentalPeriod:
    """
    Represents a rental period with a start date and an end date.

    Notes on business rules:
    - Date format is strictly DD-MM-YYYY (e.g., '01-12-2025').
    - The period is treated as a CLOSED interval [start, end]. That means:
      * Duration includes both start and end days.
      * Two periods are considered overlapping even if one ends exactly
        when the other starts (endpoint touching counts as overlap).
    """

    __DATE_FMT = "%d-%m-%Y"

    def __init__(self, start_date: str, end_date: str) -> None:
        """
        Initialize a RentalPeriod.

        :param start_date: Start date string in DD-MM-YYYY.
        :param end_date: End date string in DD-MM-YYYY.
        :raises ValueError: If the date strings are invalid or start > end.
        """
        self.__start_dt = self.__parse_date(start_date)
        self.__end_dt = self.__parse_date(end_date)
        if self.__start_dt > self.__end_dt:
            raise ValueError("start_date must be on or before end_date")

    # ---------- Private helpers ----------

    @classmethod
    def __parse_date(cls, s: str) -> datetime:
        try:
            return datetime.strptime(s, cls.__DATE_FMT)
        except ValueError as e:
            raise ValueError(
                f"Invalid date '{s}'. Expected format DD-MM-YYYY."
            ) from e

    def __fmt(self, dt: datetime) -> str:
        return dt.strftime(self.__DATE_FMT)

    # ---------- Getters / Setters ----------

    def get_start_date(self) -> str:
        """Get start date in DD-MM-YYYY."""
        return self.__fmt(self.__start_dt)

    def set_start_date(self, start_date: str) -> None:
        """Set start date (DD-MM-YYYY). Must remain <= end date."""
        new_dt = self.__parse_date(start_date)
        if new_dt > self.__end_dt:
            raise ValueError("start_date must be on or before end_date")
        self.__start_dt = new_dt

    def get_end_date(self) -> str:
        """Get end date in DD-MM-YYYY."""
        return self.__fmt(self.__end_dt)

    def set_end_date(self, end_date: str) -> None:
        """Set end date (DD-MM-YYYY). Must remain >= start date."""
        new_dt = self.__parse_date(end_date)
        if new_dt < self.__start_dt:
            raise ValueError("end_date must be on or after start_date")
        self.__end_dt = new_dt

    # ---------- Public API ----------

    def calculate_duration(self) -> int:
        """
        Calculate the duration in days, including both start and end days.

        :return: Number of days (>= 1).
        """
        return (self.__end_dt - self.__start_dt).days + 1

    def get_duration(self) -> int:
        """
        Get the duration in days (alias for calculate_duration).
        This method is provided for consistency with other getter methods
        and for use in templates.

        :return: Number of days (>= 1).
        """
        return self.calculate_duration()

    def overlaps_with(self, other: "RentalPeriod") -> bool:
        """
        Check whether two closed intervals overlap.

        Business rule: Two periods overlap if they share ANY common day,
        including if one period ends exactly when another starts.

        Algorithm: Uses De Morgan's law - two intervals overlap if they are NOT disjoint.
        Two intervals are disjoint if one completely ends before the other starts.

        :param other: Another RentalPeriod.
        :return: True if overlapping, False otherwise.
        """
        # Two intervals [a,b] and [c,d] are disjoint if b < c or d < a
        # Therefore they overlap if NOT (b < c or d < a)
        # Which simplifies to: b >= c AND d >= a
        return not (self.__end_dt < other.__start_dt or other.__end_dt < self.__start_dt)

    # ---------- Convenience (internal use) ----------

    def _start_dt(self) -> datetime:
        """Internal: start datetime object (not part of public spec)."""
        return self.__start_dt

    def _end_dt(self) -> datetime:
        """Internal: end datetime object (not part of public spec)."""
        return self.__end_dt

    # ---------- Dunder ----------

    def __str__(self) -> str:
        return f"{self.get_start_date()} to {self.get_end_date()}"