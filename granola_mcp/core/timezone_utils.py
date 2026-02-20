"""
Timezone utilities for GranolaMCP.

Provides functions for converting UTC timestamps to the configured local
timezone using Python's standard library zoneinfo module (Python 3.9+).
"""

import datetime
from zoneinfo import ZoneInfo
from typing import Union, Optional

# Module-level configured timezone (default: America/Chicago for backward compat)
_configured_tz_name: str = "America/Chicago"


def configure_timezone(tz_name: str) -> None:
    """
    Set the timezone used for all conversions.

    Args:
        tz_name: IANA timezone name (e.g., 'Europe/Copenhagen', 'America/Chicago')

    Raises:
        KeyError: If the timezone name is invalid
    """
    global _configured_tz_name
    # Validate the timezone name
    ZoneInfo(tz_name)
    _configured_tz_name = tz_name


def get_local_timezone() -> ZoneInfo:
    """
    Get the configured local timezone object.

    Returns:
        ZoneInfo: Configured timezone object
    """
    return ZoneInfo(_configured_tz_name)


def convert_utc_to_local(utc_timestamp: Union[datetime.datetime, str, int, float]) -> datetime.datetime:
    """
    Convert a UTC timestamp to the configured local timezone.

    Args:
        utc_timestamp: UTC timestamp as datetime object, ISO string, or Unix timestamp

    Returns:
        datetime.datetime: Timestamp converted to local timezone

    Raises:
        ValueError: If timestamp format is invalid
        TypeError: If timestamp type is not supported
    """
    local_tz = get_local_timezone()
    utc_tz = ZoneInfo("UTC")

    # Handle different input types
    if isinstance(utc_timestamp, datetime.datetime):
        # If datetime has no timezone info, assume UTC
        if utc_timestamp.tzinfo is None:
            utc_dt = utc_timestamp.replace(tzinfo=utc_tz)
        else:
            utc_dt = utc_timestamp.astimezone(utc_tz)
    elif isinstance(utc_timestamp, str):
        # Parse ISO format string
        try:
            # Handle various ISO formats
            if utc_timestamp.endswith('Z'):
                utc_timestamp = utc_timestamp[:-1] + '+00:00'
            utc_dt = datetime.datetime.fromisoformat(utc_timestamp)
            if utc_dt.tzinfo is None:
                utc_dt = utc_dt.replace(tzinfo=utc_tz)
            else:
                utc_dt = utc_dt.astimezone(utc_tz)
        except ValueError as e:
            raise ValueError(f"Invalid ISO timestamp format: {utc_timestamp}") from e
    elif isinstance(utc_timestamp, (int, float)):
        # Unix timestamp
        try:
            utc_dt = datetime.datetime.fromtimestamp(utc_timestamp, tz=utc_tz)
        except (ValueError, OSError) as e:
            raise ValueError(f"Invalid Unix timestamp: {utc_timestamp}") from e
    else:
        raise TypeError(f"Unsupported timestamp type: {type(utc_timestamp)}")

    # Convert to local timezone
    return utc_dt.astimezone(local_tz)


def format_local_timestamp(local_datetime: datetime.datetime, format_str: str = "%Y-%m-%d %H:%M:%S %Z") -> str:
    """
    Format a local datetime object as a string.

    Args:
        local_datetime: Local datetime object
        format_str: Format string (default includes timezone)

    Returns:
        str: Formatted timestamp string
    """
    return local_datetime.strftime(format_str)


def get_current_local_time() -> datetime.datetime:
    """
    Get the current time in the configured local timezone.

    Returns:
        datetime.datetime: Current local time
    """
    return datetime.datetime.now(get_local_timezone())


# Backward-compatible aliases
get_cst_timezone = get_local_timezone
convert_utc_to_cst = convert_utc_to_local
format_cst_timestamp = format_local_timestamp
get_current_cst_time = get_current_local_time
