"""
Filename Parser for Microsoft Forms Exports

Extracts course metadata from standardized filename patterns.
Supports Dutch, French, and English date/period formats.
"""

import re
from pathlib import Path
from typing import Dict, Any, Optional


# Common patterns
DAY_PATTERNS = {
    'dutch': r'(?:dag|day)\s+(\d+)',      # "Dag 1", "Day 1", "dag 6"
    'french': r'(?:jour)\s+(\d+)',         # "Jour 3"
    'english': r'(?:day)\s+(\d+)'          # "Day 1"
}

PERIOD_PATTERNS = [
    r'(najaar|voorjaar)\s+(\d{4})',        # Dutch seasons: najaar 2024, voorjaar 2025
    r'(FR|NL|EN)\s+(\d{4})(?:_\d+)?',      # Language code: FR 2025_2, NL 2025
    r'(\d{1,2}\s+\w+\s+\d{4})',            # Date: 18 September 2025
]


def parse_filename(filename: str) -> Dict[str, Any]:
    """
    Extract course metadata from Microsoft Forms export filename.

    Args:
        filename: Filename or full path to Excel file

    Returns:
        Dictionary with:
            - course_type: str - Course name/type
            - period: Optional[str] - Season/year/date
            - day: Optional[int] - Day number if multi-day course
            - participant_range: Optional[str] - Response count "(1-19)"
            - is_anonymous: bool - If filename contains "anonym"
            - original_filename: str - Full original filename

    Examples:
        >>> parse_filename("Board Effectiveness najaar 2024 Dag 1 (1-19).xlsx")
        {
            'course_type': 'Board Effectiveness',
            'period': 'najaar 2024',
            'day': 1,
            'participant_range': '1-19',
            'is_anonymous': False,
            'original_filename': 'Board Effectiveness najaar 2024 Dag 1 (1-19).xlsx'
        }

        >>> parse_filename("Director Effectiveness FR 2025_2 - Jour 3(1-27).xlsx")
        {
            'course_type': 'Director Effectiveness',
            'period': 'FR 2025_2',
            'day': 3,
            'participant_range': '1-27',
            'is_anonymous': False,
            'original_filename': 'Director Effectiveness FR 2025_2 - Jour 3(1-27).xlsx'
        }
    """
    # Extract just the filename if full path provided
    filename = Path(filename).name

    # Remove file extension
    name_without_ext = filename.rsplit('.', 1)[0]

    # Check for anonymous flag
    is_anonymous = 'anonym' in name_without_ext.lower()

    # Extract participant range: (1-19) or (1-7)
    participant_range = None
    range_match = re.search(r'\((\d+-\d+)\)', name_without_ext)
    if range_match:
        participant_range = range_match.group(1)
        # Remove from filename for cleaner parsing
        name_without_ext = name_without_ext.replace(f'({participant_range})', '').strip()

    # Remove "- anonym" suffix
    name_without_ext = re.sub(r'\s*-\s*anonym\s*$', '', name_without_ext, flags=re.IGNORECASE)

    # Extract day number (must do this before removing period)
    day = None
    day_match_text = None
    for lang, pattern in DAY_PATTERNS.items():
        match = re.search(pattern, name_without_ext, re.IGNORECASE)
        if match:
            day = int(match.group(1))
            day_match_text = match.group(0)
            break

    # Extract period
    period = None
    period_match_text = None
    for pattern in PERIOD_PATTERNS:
        match = re.search(pattern, name_without_ext, re.IGNORECASE)
        if match:
            period = match.group(0)
            period_match_text = match.group(0)
            break

    # Remove period and day from filename to isolate course type
    remaining = name_without_ext
    if period_match_text:
        remaining = remaining.replace(period_match_text, '').strip()
    if day_match_text:
        remaining = remaining.replace(day_match_text, '').strip()

    # Also remove common additional text like "+ globaal", "+ Globaal"
    remaining = re.sub(r'\+\s*globaal\s*', '', remaining, flags=re.IGNORECASE).strip()

    # Clean up extra spaces, hyphens, and trailing separators
    course_type = re.sub(r'\s+', ' ', remaining).strip()
    course_type = re.sub(r'\s*[-,]\s*$', '', course_type).strip()

    return {
        'course_type': course_type,
        'period': period,
        'day': day,
        'participant_range': participant_range,
        'is_anonymous': is_anonymous,
        'original_filename': filename
    }
