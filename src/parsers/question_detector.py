"""
Question Type Detector for Microsoft Forms Data

Automatically detects question types based on response patterns in the data.
Supports 9+ question types including Rating, Likert, Yes/No, NPS, Text, etc.

Detection Rules:
1. Rating (1-5, 1-10): Numeric values only, range 1-5 or 1-10
2. Yes/No: Binary values (Ja/Nee, Yes/No, True/False, 1/0)
3. Likert: Predefined categories (5 levels: Zwak, Minder goed, Goed, Zeer goed, Uitstekend)
4. NPS: 0-10 values + "recommend" in question text (case-insensitive)
5. Multi-Select/Ranking: Semicolon-separated values (e.g., "Option1; Option2")
6. Date: Date format (YYYY-MM-DD or standard date parsing)
7. Choice (Single): Categorical values with limited options (<10 unique values)
8. Text (short): String values, typically <100 chars average
9. Text (long): String values, typically >100 chars average
10. Fallback: Default to "text" type if nothing else matches
"""

import pandas as pd
import re
from typing import Dict, Any, List, Optional
from datetime import datetime


# =============================================================================
# CONSTANTS
# =============================================================================

# Likert scale patterns (Dutch, English, and French)
LIKERT_PATTERNS = {
    'dutch': ['zwak', 'minder goed', 'goed', 'zeer goed', 'uitstekend'],
    'english': ['weak', 'poor', 'good', 'very good', 'excellent'],
    'french': ['faible', 'médiocre', 'bon', 'très bon', 'excellent']
}

# French Likert variations for detection
FRENCH_LIKERT_VARIATIONS = {
    'faible': ['faible', 'mauvais'],
    'médiocre': ['médiocre', 'moyen'],
    'bon': ['bon', 'bien'],
    'très bon': ['très bon', 'très bien'],
    'excellent': ['excellent', 'exceptionnel']
}

# Likert scale subtypes (based on number of unique values)
LIKERT_SUBTYPES = {
    2: '2-point', 3: '3-point', 4: '4-point', 5: '5-point',
    6: '6-point', 7: '7-point', 8: '8-point', 9: '9-point', 10: '10-point'
}

# Yes/No patterns (multiple languages and formats)
YES_NO_PATTERNS = {
    'yes': ['ja', 'yes', 'true', '1', 'waar', 'oui', 'si'],
    'no': ['nee', 'no', 'false', '0', 'onwaar', 'non']
}

# NPS keyword patterns (for question text)
NPS_KEYWORDS = [
    'recommend', 'aanbevelen', 'aanraden',  # English, Dutch
    'recommander', 'conseiller', 'recommanderiez'  # French
]

# Multi-select delimiter
MULTI_SELECT_DELIMITER = ';'

# Thresholds
SHORT_TEXT_THRESHOLD = 100  # Average chars for short vs long text
CHOICE_UNIQUE_THRESHOLD = 10  # Max unique values for categorical choice
MIN_CONFIDENCE_THRESHOLD = 0.5  # Minimum confidence to accept detection

# Microsoft Forms metadata columns (multi-language)
METADATA_COLUMNS = [
    # English
    'id', 'start time', 'completion time', 'email', 'email address', 'name',
    # Dutch
    'tijd van voltooien', 'tijd van laatste wijziging', 'begintijd', 'e-mailadres', 'naam',
    # French
    'heure de début', 'heure de fin', 'temps de réalisation', 'adresse e-mail', 'nom'
]


# Participant metadata patterns (respondent information)
# These columns describe WHO completed the form, not feedback questions
PARTICIPANT_METADATA_PATTERNS = {
    # Specific patterns (check these first - more specific)
    'first_and_lastname': r'(?:nom\s+et\s+prénom|prénom\s+et\s+nom|firstname\s+and\s+lastname|voornaam\s+en\s+achternaam)',
    'firstname': r'(?:(?:^|[^\w])(?:prénom|firstname|voornaam)(?![s\w]))',
    'lastname': r'(?:(?:^|[^\w])(?:nom(?!\s+et)|lastname|achternaam)(?![s\w]))',
    'id': r'(?:^id$|participant\s*id|respondent\s*id|deelnemer\s*id)',
    'start_time': r'(?:start(?:\s+time)?|begin(?:tijd)?|début|heure\s+de\s+début|begintijd)',
    'completion_time': r'(?:completion(?:\s+time)?|finish|fin|voltooien|tijd\s+van\s+voltooien|heure\s+de\s+fin)',
    'last_edit_time': r'(?:last\s+edit|edit(?:\s+time)?|modification|wijziging|dernière\s+modification|tijd\s+van\s+laatste\s+wijziging)',

    # Generic patterns (check after specific ones)
    'name': r'(?:prénom|nom|name|voornaam|achternaam|firstname|lastname)',
    'email': r'(?:e-?mail|courriel|mail)',
    'company': r'(?:société|company|bedrijf|firma|organisation|entreprise)',
    'phone': r'(?:téléphone|phone|gsm|mobile|telefoon)',
    'language': r'(?:langue|language|taal)',

    # Indicators that suggest participant field (not definitive alone)
    'indicators': r'(?:facultatif|optional|optioneel|niet\s+verplicht)'
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def _is_metadata_column(column_name: str) -> bool:
    """
    Check if column is Microsoft Forms metadata.

    Args:
        column_name: Column header text

    Returns:
        True if column is metadata, False otherwise
    """
    column_lower = column_name.lower().strip()
    return column_lower in METADATA_COLUMNS or column_lower == 'id'


def _is_participant_metadata_column(column_name: str) -> Dict[str, Any]:
    """
    Check if column is participant metadata (respondent information).

    Participant metadata describes WHO completed the form (name, email, company),
    not feedback questions. These columns appear once per response row.

    Args:
        column_name: Column header text

    Returns:
        Dictionary with:
            - is_participant_metadata: bool - True if participant metadata
            - subtype: str - Specific type (name, email, company, phone, language)
            - confidence: float - Detection confidence (0.0-1.0)
    """
    import re

    column_lower = column_name.lower().strip()

    # Check each pattern type
    for subtype, pattern in PARTICIPANT_METADATA_PATTERNS.items():
        if subtype == 'indicators':
            continue  # Don't match on indicators alone

        if re.search(pattern, column_lower, re.IGNORECASE):
            # Higher confidence if contains indicator words
            has_indicator = bool(re.search(
                PARTICIPANT_METADATA_PATTERNS['indicators'],
                column_lower,
                re.IGNORECASE
            ))
            confidence = 0.95 if has_indicator else 0.85

            return {
                'is_participant_metadata': True,
                'subtype': subtype,
                'confidence': confidence
            }

    return {
        'is_participant_metadata': False,
        'subtype': None,
        'confidence': 0.0
    }


def _clean_value(value: Any) -> Optional[str]:
    """
    Clean and normalize a single value for comparison.

    Args:
        value: Raw value from DataFrame

    Returns:
        Cleaned string value, or None if empty/NaN
    """
    if pd.isna(value):
        return None

    # Convert to string and strip whitespace
    cleaned = str(value).strip()

    # Return None for empty strings
    if not cleaned:
        return None

    return cleaned


def _is_numeric(value: Any) -> bool:
    """Check if value is numeric (int or float)."""
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def _contains_delimiter(value: str) -> bool:
    """Check if value contains multi-select delimiter."""
    return MULTI_SELECT_DELIMITER in value


def _is_date(value: str) -> bool:
    """
    Check if value is a date string.

    Tries multiple common date formats.
    """
    date_formats = [
        '%Y-%m-%d',           # 2025-11-25
        '%d/%m/%Y',           # 25/11/2025
        '%m/%d/%Y',           # 11/25/2025
        '%d-%m-%Y',           # 25-11-2025
        '%Y/%m/%d',           # 2025/11/25
        '%d.%m.%Y',           # 25.11.2025
        '%Y-%m-%d %H:%M:%S',  # 2025-11-25 14:30:00
        '%d/%m/%Y %H:%M:%S',  # 25/11/2025 14:30:00
    ]

    for fmt in date_formats:
        try:
            datetime.strptime(value, fmt)
            return True
        except (ValueError, TypeError):
            continue

    return False


def _calculate_confidence(matched: int, total: int) -> float:
    """
    Calculate confidence score based on match ratio.

    Args:
        matched: Number of values that matched the pattern
        total: Total number of non-null values

    Returns:
        Confidence score between 0.0 and 1.0
    """
    if total == 0:
        return 0.0

    ratio = matched / total
    return round(ratio, 2)


# =============================================================================
# TYPE DETECTION FUNCTIONS
# =============================================================================

def _detect_rating(column_data: pd.Series) -> Optional[Dict[str, Any]]:
    """
    Detect if column contains Rating data (1-5 or 1-10 scale).

    Returns detection result or None if not a rating.
    """
    # Drop NaN values
    non_null = column_data.dropna()
    if len(non_null) == 0:
        return None

    # Check if all values are numeric
    numeric_count = sum(_is_numeric(val) for val in non_null)
    if numeric_count < len(non_null) * 0.9:  # 90% must be numeric
        return None

    # Convert to numeric
    try:
        numeric_values = pd.to_numeric(non_null, errors='coerce').dropna()
    except Exception:
        return None

    if len(numeric_values) == 0:
        return None

    # Check value ranges
    min_val = numeric_values.min()
    max_val = numeric_values.max()
    unique_vals = sorted(numeric_values.unique())

    # Check for 1-5 scale
    if min_val >= 1 and max_val <= 5:
        # Verify values are integers
        all_integers = all(val == int(val) for val in numeric_values)
        if all_integers:
            confidence = _calculate_confidence(len(numeric_values), len(non_null))
            return {
                'question_type': 'rating',
                'question_subtype': '1-5',
                'detection_confidence': confidence,
                'unique_values': [int(v) for v in unique_vals]
            }

    # Check for 1-10 scale
    if min_val >= 1 and max_val <= 10:
        # Verify values are integers
        all_integers = all(val == int(val) for val in numeric_values)
        if all_integers:
            confidence = _calculate_confidence(len(numeric_values), len(non_null))
            return {
                'question_type': 'rating',
                'question_subtype': '1-10',
                'detection_confidence': confidence,
                'unique_values': [int(v) for v in unique_vals]
            }

    return None


def _detect_nps(column_data: pd.Series, question_text: str = "") -> Optional[Dict[str, Any]]:
    """
    Detect if column contains NPS data (0-10 scale + "recommend" keyword).

    Returns detection result or None if not NPS.
    """
    # Drop NaN values
    non_null = column_data.dropna()
    if len(non_null) == 0:
        return None

    # Check if all values are numeric
    numeric_count = sum(_is_numeric(val) for val in non_null)
    if numeric_count < len(non_null) * 0.9:  # 90% must be numeric
        return None

    # Convert to numeric
    try:
        numeric_values = pd.to_numeric(non_null, errors='coerce').dropna()
    except Exception:
        return None

    if len(numeric_values) == 0:
        return None

    # Check value range and determine NPS subtype
    min_val = numeric_values.min()
    max_val = numeric_values.max()
    unique_vals = sorted(numeric_values.unique())

    # Determine NPS scale (0-5 or 0-10)
    if min_val >= 0 and max_val <= 5:
        nps_subtype = '0-5'
    elif min_val >= 0 and max_val <= 10:
        nps_subtype = '0-10'
    else:
        return None  # Not a valid NPS scale

    # Verify values are integers
    all_integers = all(val == int(val) for val in numeric_values)
    if not all_integers:
        return None

    # Check for NPS keywords in question text
    question_lower = question_text.lower()
    has_nps_keyword = any(keyword in question_lower for keyword in NPS_KEYWORDS)

    # If we have NPS keyword = high confidence NPS
    if has_nps_keyword:
        confidence = _calculate_confidence(len(numeric_values), len(non_null))
        return {
            'question_type': 'nps',
            'question_subtype': nps_subtype,
            'detection_confidence': confidence,
            'unique_values': [int(v) for v in unique_vals]
        }

    # Without keyword, only treat as NPS if we have full range
    if nps_subtype == '0-10' and 0 in unique_vals and 10 in unique_vals and len(unique_vals) >= 8:
        confidence = _calculate_confidence(len(numeric_values), len(non_null)) * 0.8
        return {
            'question_type': 'nps',
            'question_subtype': '0-10',
            'detection_confidence': confidence,
            'unique_values': [int(v) for v in unique_vals]
        }
    elif nps_subtype == '0-5' and 0 in unique_vals and 5 in unique_vals and len(unique_vals) >= 4:
        confidence = _calculate_confidence(len(numeric_values), len(non_null)) * 0.8
        return {
            'question_type': 'nps',
            'question_subtype': '0-5',
            'detection_confidence': confidence,
            'unique_values': [int(v) for v in unique_vals]
        }

    return None


def _detect_likert(column_data: pd.Series) -> Optional[Dict[str, Any]]:
    """
    Detect if column contains Likert scale data.

    Supports Dutch, English, and French patterns with variations.

    Returns detection result or None if not Likert.
    """
    # Drop NaN values
    non_null = column_data.dropna()
    if len(non_null) == 0:
        return None

    # Clean values
    cleaned_values = [_clean_value(val) for val in non_null]
    cleaned_values = [v for v in cleaned_values if v is not None]

    if not cleaned_values:
        return None

    # Normalize to lowercase for comparison
    normalized = [v.lower() for v in cleaned_values]
    unique_normalized = set(normalized)

    # Check for Dutch Likert pattern
    dutch_matches = sum(
        1 for val in normalized
        if val in LIKERT_PATTERNS['dutch']
    )

    # Check for English Likert pattern
    english_matches = sum(
        1 for val in normalized
        if val in LIKERT_PATTERNS['english']
    )

    # Check for French Likert pattern (with variations)
    french_matches = 0
    for val in normalized:
        # Check exact matches from standard pattern
        if val in LIKERT_PATTERNS['french']:
            french_matches += 1
            continue
        # Check variations
        for standard_term, variations in FRENCH_LIKERT_VARIATIONS.items():
            if val in variations:
                french_matches += 1
                break

    total_values = len(normalized)
    dutch_confidence = _calculate_confidence(dutch_matches, total_values)
    english_confidence = _calculate_confidence(english_matches, total_values)
    french_confidence = _calculate_confidence(french_matches, total_values)

    # Use whichever pattern has best match
    max_confidence = max(dutch_confidence, english_confidence, french_confidence)

    if max_confidence >= 0.7:
        unique_vals = sorted(list(unique_normalized))
        unique_count = len(unique_vals)

        # Determine subtype based on number of unique values
        if 2 <= unique_count <= 10:
            subtype = LIKERT_SUBTYPES[unique_count]
        else:
            subtype = '5-point'  # Default fallback for unusual counts

        return {
            'question_type': 'likert',
            'question_subtype': subtype,
            'detection_confidence': max_confidence,
            'unique_values': unique_vals
        }

    return None


def _detect_yes_no(column_data: pd.Series) -> Optional[Dict[str, Any]]:
    """
    Detect if column contains Yes/No binary data.

    Returns detection result or None if not Yes/No.
    """
    # Drop NaN values
    non_null = column_data.dropna()
    if len(non_null) == 0:
        return None

    # Clean values
    cleaned_values = [_clean_value(val) for val in non_null]
    cleaned_values = [v for v in cleaned_values if v is not None]

    if not cleaned_values:
        return None

    # Normalize to lowercase for comparison
    normalized = [v.lower() for v in cleaned_values]
    unique_normalized = set(normalized)

    # Count matches for yes/no patterns
    yes_matches = sum(1 for val in normalized if val in YES_NO_PATTERNS['yes'])
    no_matches = sum(1 for val in normalized if val in YES_NO_PATTERNS['no'])
    total_matches = yes_matches + no_matches

    total_values = len(normalized)
    confidence = _calculate_confidence(total_matches, total_values)

    # Need high confidence for binary (90%+)
    if confidence >= 0.9 and len(unique_normalized) <= 3:  # Allow for 2-3 unique values
        unique_vals = sorted(list(unique_normalized))
        return {
            'question_type': 'yes_no',
            'question_subtype': None,
            'detection_confidence': confidence,
            'unique_values': unique_vals
        }

    return None


def _detect_multi_select(column_data: pd.Series) -> Optional[Dict[str, Any]]:
    """
    Detect if column contains multi-select data (semicolon-separated).

    Returns detection result or None if not multi-select.
    """
    # Drop NaN values
    non_null = column_data.dropna()
    if len(non_null) == 0:
        return None

    # Clean values
    cleaned_values = [_clean_value(val) for val in non_null]
    cleaned_values = [v for v in cleaned_values if v is not None]

    if not cleaned_values:
        return None

    # Count values containing delimiter
    delimiter_count = sum(1 for val in cleaned_values if _contains_delimiter(val))

    total_values = len(cleaned_values)
    confidence = _calculate_confidence(delimiter_count, total_values)

    # If majority contain delimiter, it's multi-select
    if confidence >= 0.6:  # 60% threshold for multi-select
        # Extract all unique options
        all_options = set()
        for val in cleaned_values:
            if _contains_delimiter(val):
                options = [opt.strip() for opt in val.split(MULTI_SELECT_DELIMITER)]
                all_options.update(options)

        return {
            'question_type': 'multi_select',
            'question_subtype': None,
            'detection_confidence': confidence,
            'unique_values': sorted(list(all_options))
        }

    return None


def _detect_date(column_data: pd.Series) -> Optional[Dict[str, Any]]:
    """
    Detect if column contains date data.

    Returns detection result or None if not date.
    """
    # Drop NaN values
    non_null = column_data.dropna()
    if len(non_null) == 0:
        return None

    # Check if already datetime type
    if pd.api.types.is_datetime64_any_dtype(column_data):
        return {
            'question_type': 'date',
            'question_subtype': None,
            'detection_confidence': 1.0,
            'unique_values': []
        }

    # Clean values
    cleaned_values = [_clean_value(val) for val in non_null]
    cleaned_values = [v for v in cleaned_values if v is not None]

    if not cleaned_values:
        return None

    # Count date-like values
    date_count = sum(1 for val in cleaned_values if _is_date(val))

    total_values = len(cleaned_values)
    confidence = _calculate_confidence(date_count, total_values)

    # High threshold for date detection
    if confidence >= 0.9:
        return {
            'question_type': 'date',
            'question_subtype': None,
            'detection_confidence': confidence,
            'unique_values': []
        }

    return None


def _detect_choice(column_data: pd.Series) -> Optional[Dict[str, Any]]:
    """
    Detect if column contains single-choice categorical data.

    Returns detection result or None if not single choice.
    """
    # Drop NaN values
    non_null = column_data.dropna()
    if len(non_null) == 0:
        return None

    # Clean values
    cleaned_values = [_clean_value(val) for val in non_null]
    cleaned_values = [v for v in cleaned_values if v is not None]

    if not cleaned_values:
        return None

    # Check for categorical pattern:
    # - Limited unique values (< 10)
    # - Non-numeric strings
    # - No delimiters
    # - Repetition of values (important to distinguish from text)

    unique_values = list(set(cleaned_values))
    total_values = len(cleaned_values)

    # Too many unique values = likely not categorical
    if len(unique_values) > CHOICE_UNIQUE_THRESHOLD:
        return None

    # Too few total values to determine pattern
    if total_values < 5:
        return None

    # Calculate repetition ratio - choice questions should have repeated values
    repetition_ratio = total_values / len(unique_values)

    # If almost all values are unique, it's likely text, not choice
    # Require at least 1.5x repetition (e.g., 10 values with 6-7 unique = choice)
    if repetition_ratio < 1.5:
        return None

    # Check if values contain delimiters (would be multi-select)
    has_delimiters = any(_contains_delimiter(val) for val in cleaned_values)
    if has_delimiters:
        return None

    # Check if mostly numeric (would be rating)
    numeric_count = sum(_is_numeric(val) for val in cleaned_values)
    if numeric_count / total_values > 0.5:
        return None

    # Categorical choice detected
    confidence = 0.85  # Medium-high confidence

    return {
        'question_type': 'choice',
        'question_subtype': 'single',
        'detection_confidence': confidence,
        'unique_values': sorted(unique_values)
    }


def _detect_text(column_data: pd.Series) -> Dict[str, Any]:
    """
    Detect text type (short vs long based on average length).

    This is the fallback detector - always returns a result.
    """
    # Drop NaN values
    non_null = column_data.dropna()
    if len(non_null) == 0:
        return {
            'question_type': 'text',
            'question_subtype': None,
            'detection_confidence': 1.0,
            'unique_values': []
        }

    # Clean values
    cleaned_values = [_clean_value(val) for val in non_null]
    cleaned_values = [v for v in cleaned_values if v is not None]

    if not cleaned_values:
        return {
            'question_type': 'text',
            'question_subtype': None,
            'detection_confidence': 1.0,
            'unique_values': []
        }

    # Calculate average length
    avg_length = sum(len(val) for val in cleaned_values) / len(cleaned_values)

    # Determine short vs long
    if avg_length < SHORT_TEXT_THRESHOLD:
        subtype = 'short'
    else:
        subtype = 'long'

    return {
        'question_type': 'text',
        'question_subtype': subtype,
        'detection_confidence': 1.0,
        'unique_values': []
    }


# =============================================================================
# MAIN DETECTION FUNCTION
# =============================================================================

def detect_question_type(
    column_data: pd.Series,
    question_text: str = ""
) -> Dict[str, Any]:
    """
    Detect question type from column data values.

    Tries multiple detection strategies in priority order:
    0. Metadata (Microsoft Forms metadata columns)
    1. NPS (0-10 scale with "recommend" keyword)
    2. Likert (5-point scale categories)
    3. Yes/No (binary values)
    4. Rating (1-5 or 1-10 numeric)
    5. Multi-Select (semicolon-separated)
    6. Date (date formats)
    7. Choice (categorical with <10 options)
    8. Text (fallback - short vs long)

    Args:
        column_data: pandas Series with response values
        question_text: Original question text (optional, helps with NPS detection)

    Returns:
        Dictionary with:
            - question_type: str (one of: metadata, nps, likert, yes_no, rating,
                            multi_select, ranking, date, choice, text_short, text_long, text)
            - question_subtype: Optional[str] (e.g., "1-5", "1-10", "5-point")
            - detection_confidence: float (0.0-1.0)
            - unique_values: List (for categorical types)

    Example:
        >>> data = pd.Series([1, 2, 3, 4, 5, 4, 3, 5])
        >>> result = detect_question_type(data)
        >>> print(result['question_type'])  # 'rating'
        >>> print(result['question_subtype'])  # '1-5'
    """
    # Check for participant metadata first (WHO completed the form)
    participant_check = _is_participant_metadata_column(question_text)
    if participant_check['is_participant_metadata']:
        return {
            'question_type': 'participant_metadata',
            'question_subtype': participant_check['subtype'],
            'detection_confidence': participant_check['confidence'],
            'unique_values': []
        }

    # Check for form metadata (system columns like ID, timestamps)
    if _is_metadata_column(question_text):
        return {
            'question_type': 'metadata',
            'question_subtype': None,
            'detection_confidence': 1.0,
            'unique_values': []
        }

    # Try detection strategies in priority order
    detectors = [
        ('nps', lambda: _detect_nps(column_data, question_text)),
        ('likert', lambda: _detect_likert(column_data)),
        ('yes_no', lambda: _detect_yes_no(column_data)),
        ('rating', lambda: _detect_rating(column_data)),
        ('multi_select', lambda: _detect_multi_select(column_data)),
        ('date', lambda: _detect_date(column_data)),
        ('choice', lambda: _detect_choice(column_data)),
    ]

    # Try each detector
    for detector_name, detector_func in detectors:
        try:
            result = detector_func()
            if result is not None and result['detection_confidence'] >= MIN_CONFIDENCE_THRESHOLD:
                return result
        except Exception:
            # If detector fails, continue to next
            continue

    # Fallback to text detection (always succeeds)
    return _detect_text(column_data)


def detect_all_questions(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Detect question types for all columns in DataFrame.

    Processes each column and returns detection results with column metadata.

    Args:
        df: pandas DataFrame with Microsoft Forms responses

    Returns:
        List of detection results (one per column), each containing:
            - column_name: str (original column header)
            - column_index: int (0-based position)
            - question_type: str
            - question_subtype: Optional[str]
            - detection_confidence: float
            - unique_values: List

    Example:
        >>> df = pd.read_excel("feedback.xlsx")
        >>> results = detect_all_questions(df)
        >>> for result in results:
        ...     print(f"{result['column_name']}: {result['question_type']}")
    """
    results = []

    for idx, column_name in enumerate(df.columns):
        # Get column data
        column_data = df[column_name]

        # Detect type (use column name as question text)
        detection_result = detect_question_type(column_data, question_text=str(column_name))

        # Add column metadata
        detection_result['column_name'] = column_name
        detection_result['column_index'] = idx

        results.append(detection_result)

    return results


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    'detect_question_type',
    'detect_all_questions',
]
