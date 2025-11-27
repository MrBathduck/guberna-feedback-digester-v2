"""
String Formatting Utilities

Provides functions for consistent string formatting across the application.
Includes slugify, truncate, and specialized formatters for Excel sheet names.
"""

import re
import unicodedata
from typing import Optional


def slugify(text: str, max_length: Optional[int] = None) -> str:
    """
    Convert string to URL-safe slug.

    Args:
        text: Input string
        max_length: Maximum length (optional)

    Returns:
        Slugified string

    Example:
        >>> slugify("Hello World!")
        'hello-world'
        >>> slugify("Foo & Bar", max_length=5)
        'foo-b'
        >>> slugify("Café René")
        'cafe-rene'
    """
    # Convert to lowercase
    text = text.lower()

    # Normalize unicode characters (convert accented chars to ASCII)
    text = unicodedata.normalize('NFKD', text)
    text = text.encode('ascii', 'ignore').decode('ascii')

    # Replace spaces and underscores with hyphens
    text = re.sub(r'[\s_]+', '-', text)

    # Remove all non-alphanumeric characters except hyphens
    text = re.sub(r'[^a-z0-9-]', '', text)

    # Collapse multiple hyphens to single hyphen
    text = re.sub(r'-+', '-', text)

    # Trim leading/trailing hyphens
    text = text.strip('-')

    # Apply max_length if specified
    if max_length is not None and len(text) > max_length:
        text = text[:max_length].rstrip('-')

    return text


def truncate(
    text: str,
    max_length: int,
    suffix: str = "...",
    word_boundary: bool = True
) -> str:
    """
    Truncate string to maximum length with ellipsis.

    Args:
        text: Input string
        max_length: Maximum length (including suffix)
        suffix: String to append when truncated (default: "...")
        word_boundary: Truncate at word boundary if True

    Returns:
        Truncated string

    Example:
        >>> truncate("The quick brown fox", 10)
        'The...'
        >>> truncate("The quick brown fox", 10, word_boundary=False)
        'The qui...'
        >>> truncate("Short", 10)
        'Short'
    """
    # If text is already short enough, return as-is
    if len(text) <= max_length:
        return text

    # If max_length is too short to accommodate suffix, just truncate
    if max_length <= len(suffix):
        return text[:max_length]

    # Calculate available space for text (excluding suffix)
    available_length = max_length - len(suffix)

    if word_boundary:
        # Truncate at word boundary
        truncated = text[:available_length]

        # Find the last space to break at word boundary
        last_space = truncated.rfind(' ')

        # If we found a space and it's not at the very beginning
        if last_space > 0:
            truncated = truncated[:last_space]

        return truncated + suffix
    else:
        # Simple truncation without word boundary
        return text[:available_length] + suffix


def format_excel_sheet_name(
    name: str,
    max_length: int = 31,
    make_unique: bool = False,
    existing_names: Optional[list] = None
) -> str:
    r"""
    Format string for use as Excel sheet name.

    Excel constraints:
    - Max 31 characters
    - Cannot contain: : \ / ? * [ ]

    Args:
        name: Input string
        max_length: Maximum length (default: 31)
        make_unique: Add suffix if name exists
        existing_names: List of existing sheet names

    Returns:
        Valid Excel sheet name

    Example:
        >>> format_excel_sheet_name("Report: 2024")
        'Report 2024'
        >>> format_excel_sheet_name("Very Long Question Text That Exceeds Limit")
        'Very Long Question Text That'
        >>> format_excel_sheet_name("Test", make_unique=True, existing_names=["Test"])
        'Test (2)'
    """
    # Remove invalid Excel sheet name characters
    invalid_chars = r'[:\\/?*\[\]]'
    cleaned = re.sub(invalid_chars, ' ', name)

    # Clean up whitespace
    cleaned = clean_display_name(cleaned)

    # Truncate to max_length
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip()

    # Make unique if requested
    if make_unique and existing_names is not None:
        original = cleaned
        counter = 2

        while cleaned in existing_names:
            # Calculate space needed for suffix " (N)"
            suffix = f" ({counter})"
            available = max_length - len(suffix)

            # Truncate original name to fit suffix
            if len(original) > available:
                cleaned = original[:available].rstrip() + suffix
            else:
                cleaned = original + suffix

            counter += 1

            # Safety check to prevent infinite loop
            if counter > 1000:
                raise ValueError(f"Could not generate unique sheet name for: {name}")

    return cleaned


def clean_display_name(text: str) -> str:
    """
    Clean text for display (remove extra whitespace, line breaks).

    Args:
        text: Input string

    Returns:
        Cleaned string

    Example:
        >>> clean_display_name("Hello   World\\n  Test")
        'Hello World Test'
        >>> clean_display_name("  Leading and trailing  ")
        'Leading and trailing'
    """
    # Replace line breaks and tabs with spaces
    text = re.sub(r'[\r\n\t]+', ' ', text)

    # Collapse multiple spaces to single space
    text = re.sub(r'\s+', ' ', text)

    # Trim leading/trailing whitespace
    text = text.strip()

    return text
