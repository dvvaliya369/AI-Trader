"""
Path utility functions for cross-platform compatibility.

This module provides utilities to ensure file and directory paths
are compatible across different operating systems, particularly
addressing Windows file system restrictions.
"""


def sanitize_datetime_for_path(datetime_str: str) -> str:
    """
    Sanitize datetime string to be safe for use in file/directory paths.
    
    Windows file systems (NTFS) do not allow certain characters in file/directory names:
    - Colon (:) - except for drive letters
    - Other restricted characters: < > " | ? * 
    
    This function converts datetime strings to a Windows-compatible format while
    maintaining readability and chronological sorting.
    
    Args:
        datetime_str: Datetime string in format "YYYY-MM-DD" or "YYYY-MM-DD HH:MM:SS"
        
    Returns:
        Sanitized datetime string safe for use in paths:
        - "YYYY-MM-DD" -> "YYYY-MM-DD" (unchanged)
        - "YYYY-MM-DD HH:MM:SS" -> "YYYY-MM-DD_HH-MM-SS"
        
    Examples:
        >>> sanitize_datetime_for_path("2025-10-01")
        "2025-10-01"
        >>> sanitize_datetime_for_path("2025-10-01 15:00:00")
        "2025-10-01_15-00-00"
        >>> sanitize_datetime_for_path("2025-10-01 09:30:45")
        "2025-10-01_09-30-45"
    """
    if not datetime_str:
        return datetime_str
    
    # Check if the string contains time component (has space)
    if ' ' in datetime_str:
        # Split date and time parts
        date_part, time_part = datetime_str.split(' ', 1)
        
        # Replace colons in time with hyphens
        time_part_sanitized = time_part.replace(':', '-')
        
        # Join with underscore for better readability
        return f"{date_part}_{time_part_sanitized}"
    
    # If no time component, return as-is (daily format is already safe)
    return datetime_str


def desanitize_datetime_from_path(sanitized_str: str) -> str:
    """
    Convert sanitized datetime string back to original format.
    
    This is useful for parsing directory names back to datetime objects
    or for display purposes.
    
    Args:
        sanitized_str: Sanitized datetime string from sanitize_datetime_for_path()
        
    Returns:
        Original datetime string format:
        - "YYYY-MM-DD" -> "YYYY-MM-DD" (unchanged)
        - "YYYY-MM-DD_HH-MM-SS" -> "YYYY-MM-DD HH:MM:SS"
        
    Examples:
        >>> desanitize_datetime_from_path("2025-10-01")
        "2025-10-01"
        >>> desanitize_datetime_from_path("2025-10-01_15-00-00")
        "2025-10-01 15:00:00"
    """
    if not sanitized_str:
        return sanitized_str
    
    # Check if the string contains sanitized time component (has underscore)
    if '_' in sanitized_str:
        # Split date and time parts
        date_part, time_part = sanitized_str.split('_', 1)
        
        # Replace hyphens in time back to colons
        time_part_original = time_part.replace('-', ':')
        
        # Join with space
        return f"{date_part} {time_part_original}"
    
    # If no time component, return as-is
    return sanitized_str
