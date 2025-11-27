"""
Speaker Name Parser for Microsoft Forms Question Text

Extracts speaker names from question text using multiple patterns:
1. Parentheses: "Session Title (Speaker Name & Speaker Name)"
2. Keywords: "Session Title by/door/par Speaker Name"

Handles multiple speakers with various delimiters (& , en, and).
Excludes form annotations like (optional), (required), etc.
"""

import re
from typing import Dict, Any, List

# Supported speaker keywords (English, Dutch, French)
SPEAKER_KEYWORDS = ['by', 'door', 'par']

# Form annotations to exclude (not treated as speakers)
FORM_ANNOTATIONS = [
    'optional', 'required',          # English
    'optioneel', 'verplicht',        # Dutch
    'optionnel', 'facultatif',       # French
    'obligatoire', 'requis'          # French
]


def parse_speaker_names(question_text: str) -> Dict[str, Any]:
    """
    Extract speaker names from question text.

    Parses question text to separate session titles from speaker names.
    Supports multiple patterns:
    1. Parentheses: "Session Title (Speaker Name & Speaker Name)"
    2. Keywords: "Session Title by/door/par Speaker Name"

    Multiple speakers can be separated by: &, comma, "en", or "and".
    Form annotations (optional, required, etc.) are excluded.

    Args:
        question_text: Original question text (may contain speakers)

    Returns:
        Dictionary with:
            - session_title: str - The session title without speaker names
            - speakers: List[str] - List of extracted speaker names
            - has_speakers: bool - True if any speakers were found
            - original_text: str - Unchanged input for reference

    Examples:
        >>> parse_speaker_names("Sustainability Reporting (Francis Boels & Sofie Boddez)")
        {
            'session_title': 'Sustainability Reporting',
            'speakers': ['Francis Boels', 'Sofie Boddez'],
            'has_speakers': True,
            'original_text': 'Sustainability Reporting (Francis Boels & Sofie Boddez)'
        }

        >>> parse_speaker_names("Board Dynamics by John Doe")
        {
            'session_title': 'Board Dynamics',
            'speakers': ['John Doe'],
            'has_speakers': True,
            'original_text': 'Board Dynamics by John Doe'
        }

        >>> parse_speaker_names("Question Text (optional)")
        {
            'session_title': 'Question Text (optional)',
            'speakers': [],
            'has_speakers': False,
            'original_text': 'Question Text (optional)'
        }
    """
    # Handle None and empty string inputs
    if question_text is None or question_text == "":
        return {
            'session_title': '',
            'speakers': [],
            'has_speakers': False,
            'original_text': question_text or ''
        }

    # Convert to string if not already (defensive programming)
    question_text = str(question_text).strip()

    # Try Pattern 1: Parentheses (but exclude form annotations)
    pattern_paren = r'^(.+?)\s*\(([^)]*)\)$'
    match = re.match(pattern_paren, question_text)

    if match:
        session_title = match.group(1).strip()
        speaker_content = match.group(2).strip()

        # Handle empty parentheses
        if not speaker_content:
            return {
                'session_title': session_title,
                'speakers': [],
                'has_speakers': False,
                'original_text': question_text
            }

        # Check if it's a form annotation (case-insensitive)
        if speaker_content.lower() in FORM_ANNOTATIONS:
            # It's an annotation, not a speaker - keep full text
            return {
                'session_title': question_text,
                'speakers': [],
                'has_speakers': False,
                'original_text': question_text
            }

        # Valid speakers - split and return
        speakers = _split_speakers(speaker_content)
        return {
            'session_title': session_title,
            'speakers': speakers,
            'has_speakers': len(speakers) > 0,
            'original_text': question_text
        }

    # Try Pattern 2: Keywords (by/door/par)
    for keyword in SPEAKER_KEYWORDS:
        # Match pattern: "Session Title <keyword> Speaker Name"
        # Case-insensitive matching for the keyword
        pattern_keyword = rf'^(.+?)\s+{keyword}\s+(.+)$'
        match = re.match(pattern_keyword, question_text, re.IGNORECASE)

        if match:
            session_title = match.group(1).strip()
            speaker_content = match.group(2).strip()
            speakers = _split_speakers(speaker_content)

            return {
                'session_title': session_title,
                'speakers': speakers,
                'has_speakers': len(speakers) > 0,
                'original_text': question_text
            }

    # No pattern matched - entire text is session title
    return {
        'session_title': question_text,
        'speakers': [],
        'has_speakers': False,
        'original_text': question_text
    }


def _split_speakers(speaker_content: str) -> List[str]:
    """
    Split speaker content by multiple delimiters.

    Handles the following delimiters (case-insensitive):
    - " & " (ampersand with spaces)
    - ", " (comma with space)
    - " en " (Dutch "and")
    - " and " (English "and")

    Args:
        speaker_content: Content inside parentheses

    Returns:
        List of speaker names with whitespace stripped

    Examples:
        >>> _split_speakers("Francis Boels & Sofie Boddez")
        ['Francis Boels', 'Sofie Boddez']

        >>> _split_speakers("John Doe, Jane Smith en Bob Johnson")
        ['John Doe', 'Jane Smith', 'Bob Johnson']
    """
    # Use regex to split by multiple delimiters (case-insensitive)
    # Pattern matches: " & " OR ", " OR " en " OR " and "
    # The (?:...) creates a non-capturing group
    # re.IGNORECASE makes it case-insensitive
    delimiter_pattern = r'\s+&\s+|\s*,\s*|\s+en\s+|\s+and\s+'

    # Split and strip each speaker name
    speakers = re.split(delimiter_pattern, speaker_content, flags=re.IGNORECASE)

    # Strip whitespace from each speaker name and filter out empty strings
    speakers = [speaker.strip() for speaker in speakers if speaker.strip()]

    return speakers
