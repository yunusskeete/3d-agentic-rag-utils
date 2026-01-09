"""
Module for datetime utilities.

This module provides utility functions for:
- Getting and serialising the current datetime.

Functions:
- serialize_datetime: Converts a datetime object to an isoformat string
- get_current_datetime: Returns the current datetime as a datetime object or as an isoformat string.
"""

from datetime import datetime, timezone
from typing import Optional, Union


def get_current_datetime(string: bool = False) -> Union[datetime, str]:
    """
    Returns the current datetime as a datetime object or as an isoformat string based on the 'string' parameter.

    Parameters:
        string (bool): A flag to determine the return type. If True, returns the datetime as an isoformat string. Default is False.

    Returns:
        Union[datetime, str]: The current datetime. If 'string' is True, returns the datetime as an isoformat string.
    """
    _datetime: datetime = datetime.now(timezone.utc)

    return _datetime.isoformat() if string else _datetime


def serialize_datetime(dt: Optional[datetime]) -> Optional[str]:
    """
    Convert a datetime object to its ISO 8601 string representation.

    This function takes a datetime object and converts it to a string in ISO 8601 format.
    If the datetime object is None, the function returns None.

    Args:
        dt (Optional[datetime]): The datetime object to be converted.
                                          Can be None.

    Returns:
        Optional[str]: The ISO 8601 string representation of the datetime object,
                       or None if the input is None.

    Example:
        >>> from datetime import datetime
        >>> dt = datetime(2024, 6, 20, 13, 6, 17, 555000)
        >>> serialize_datetime(dt)
        '2024-06-20T13:06:17.555000'
        >>> serialize_datetime(None)
        None
    """
    return dt.isoformat() if dt else None
