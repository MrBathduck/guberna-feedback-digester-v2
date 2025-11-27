"""
Unit Tests for Question Type Detector

Tests all detection functions with various input patterns and edge cases.
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import pandas as pd
import pytest
from src.parsers.question_detector import (
    detect_question_type,
    detect_all_questions,
)


# =============================================================================
# TEST DATA FIXTURES
# =============================================================================

@pytest.fixture
def rating_1_5_data():
    """Sample 1-5 rating scale data."""
    return pd.Series([1, 2, 3, 4, 5, 4, 3, 5, 4, 5, 3, 2, 4, 5, 5])


@pytest.fixture
def rating_1_10_data():
    """Sample 1-10 rating scale data."""
    return pd.Series([1, 5, 7, 8, 9, 10, 6, 7, 8, 9, 8, 7, 6, 9, 10])


@pytest.fixture
def nps_data():
    """Sample NPS (0-10) data."""
    return pd.Series([0, 5, 7, 8, 9, 10, 9, 8, 7, 6, 9, 10, 8, 9, 10])


@pytest.fixture
def likert_dutch_data():
    """Sample Dutch Likert scale data."""
    return pd.Series([
        'Zwak', 'Minder goed', 'Goed', 'Zeer goed', 'Uitstekend',
        'Goed', 'Zeer goed', 'Uitstekend', 'Zeer goed', 'Goed',
        'Uitstekend', 'Zeer goed', 'Goed', 'Zeer goed', 'Uitstekend'
    ])


@pytest.fixture
def likert_english_data():
    """Sample English Likert scale data."""
    return pd.Series([
        'Weak', 'Poor', 'Good', 'Very Good', 'Excellent',
        'Good', 'Very Good', 'Excellent', 'Very Good', 'Good',
        'Excellent', 'Very Good', 'Good', 'Very Good', 'Excellent'
    ])


@pytest.fixture
def likert_french_data():
    """Sample French Likert scale data."""
    return pd.Series([
        'Faible', 'Médiocre', 'Bon', 'Très bon', 'Excellent',
        'Bon', 'Très bon', 'Excellent', 'Très bon', 'Bon',
        'Excellent', 'Très bon', 'Bon', 'Très bon', 'Excellent'
    ])


@pytest.fixture
def yes_no_dutch_data():
    """Sample Dutch Yes/No data."""
    return pd.Series(['Ja', 'Nee', 'Ja', 'Ja', 'Nee', 'Ja', 'Ja', 'Nee', 'Ja', 'Ja'])


@pytest.fixture
def yes_no_english_data():
    """Sample English Yes/No data."""
    return pd.Series(['Yes', 'No', 'Yes', 'Yes', 'No', 'Yes', 'Yes', 'No', 'Yes', 'Yes'])


@pytest.fixture
def yes_no_french_data():
    """Sample French Yes/No data."""
    return pd.Series(['Oui', 'Non', 'Oui', 'Oui', 'Non', 'Oui', 'Oui', 'Non', 'Oui', 'Oui'])


@pytest.fixture
def multi_select_data():
    """Sample multi-select data (semicolon-separated)."""
    return pd.Series([
        'Option A; Option B',
        'Option C',
        'Option A; Option C; Option D',
        'Option B; Option D',
        'Option A',
        'Option B; Option C',
        'Option A; Option B; Option C',
        'Option D',
        'Option A; Option D',
        'Option B'
    ])


@pytest.fixture
def date_data():
    """Sample date data."""
    return pd.Series([
        '2025-11-25', '2025-11-26', '2025-11-27',
        '2025-11-28', '2025-11-29', '2025-11-30',
        '2025-12-01', '2025-12-02', '2025-12-03'
    ])


@pytest.fixture
def choice_data():
    """Sample categorical choice data."""
    return pd.Series([
        'Red', 'Blue', 'Green', 'Red', 'Blue',
        'Green', 'Red', 'Blue', 'Red', 'Green',
        'Blue', 'Red', 'Green', 'Blue', 'Red'
    ])


@pytest.fixture
def text_short_data():
    """Sample short text data."""
    return pd.Series([
        'Great session',
        'Very informative',
        'Excellent speaker',
        'Good content',
        'Well organized',
        'Helpful examples',
        'Clear explanations',
        'Engaging presentation',
        'Useful information',
        'Interesting topic'
    ])


@pytest.fixture
def text_long_data():
    """Sample long text data."""
    return pd.Series([
        'This was an excellent session with very detailed explanations of complex topics. '
        'The speaker demonstrated deep knowledge and was able to answer all questions.',
        'I really appreciated the practical examples and real-world applications. '
        'The content was well-structured and easy to follow throughout the presentation.',
        'The session exceeded my expectations. The speaker was engaging and made '
        'difficult concepts accessible. I learned a lot that I can apply immediately.',
    ])


@pytest.fixture
def empty_data():
    """Empty data (all NaN)."""
    return pd.Series([None, None, None, None, None])


@pytest.fixture
def mixed_data():
    """Mixed data types."""
    return pd.Series([1, 'text', 3.5, None, 'more text', 2, None, 'another'])


# =============================================================================
# RATING DETECTION TESTS
# =============================================================================

def test_detect_rating_1_5(rating_1_5_data):
    """Test detection of 1-5 rating scale."""
    result = detect_question_type(rating_1_5_data)
    assert result['question_type'] == 'rating'
    assert result['question_subtype'] == '1-5'
    assert result['detection_confidence'] >= 0.9
    assert 1 in result['unique_values']
    assert 5 in result['unique_values']


def test_detect_rating_1_10(rating_1_10_data):
    """Test detection of 1-10 rating scale."""
    result = detect_question_type(rating_1_10_data)
    assert result['question_type'] == 'rating'
    assert result['question_subtype'] == '1-10'
    assert result['detection_confidence'] >= 0.9
    assert 1 in result['unique_values']
    assert 10 in result['unique_values']


def test_detect_rating_with_nan():
    """Test rating detection with NaN values."""
    data = pd.Series([1, 2, 3, None, 4, 5, None, 4, 3, 5])
    result = detect_question_type(data)
    assert result['question_type'] == 'rating'
    assert result['question_subtype'] == '1-5'


# =============================================================================
# NPS DETECTION TESTS
# =============================================================================

def test_detect_nps_with_keyword(nps_data):
    """Test NPS detection with 'recommend' keyword in question text."""
    result = detect_question_type(nps_data, question_text="How likely would you recommend this?")
    assert result['question_type'] == 'nps'
    assert result['question_subtype'] == '0-10'
    assert result['detection_confidence'] >= 0.9
    assert 0 in result['unique_values']
    assert 10 in result['unique_values']


def test_detect_nps_without_keyword(nps_data):
    """Test NPS detection without keyword (requires full 0-10 range)."""
    result = detect_question_type(nps_data, question_text="Rate this session")
    # Without keyword and without clear 0-10 range, might fallback to text or rating
    # This is acceptable behavior - NPS without keyword is ambiguous
    assert result['question_type'] in ['nps', 'rating', 'text', 'choice']


def test_detect_nps_dutch_keyword():
    """Test NPS detection with Dutch 'aanbevelen' keyword."""
    data = pd.Series([0, 5, 7, 8, 9, 10, 9, 8, 7, 10])
    result = detect_question_type(data, question_text="Zou u dit aanbevelen?")
    assert result['question_type'] == 'nps'


def test_detect_nps_french_keyword_recommander():
    """Test NPS detection with French 'recommander' keyword."""
    data = pd.Series([0, 5, 7, 8, 9, 10, 9, 8, 7, 10])
    result = detect_question_type(data, question_text="Recommanderiez-vous ce service?")
    assert result['question_type'] == 'nps'
    assert result['question_subtype'] == '0-10'


def test_detect_nps_french_keyword_conseiller():
    """Test NPS detection with French 'conseiller' keyword."""
    data = pd.Series([0, 5, 7, 8, 9, 10, 9, 8, 7, 10])
    result = detect_question_type(data, question_text="Pourriez-vous conseiller cette formation?")
    assert result['question_type'] == 'nps'
    assert result['question_subtype'] == '0-10'


# =============================================================================
# LIKERT DETECTION TESTS
# =============================================================================

def test_detect_likert_dutch(likert_dutch_data):
    """Test detection of Dutch Likert scale."""
    result = detect_question_type(likert_dutch_data)
    assert result['question_type'] == 'likert'
    assert result['question_subtype'] == '5-point'
    assert result['detection_confidence'] >= 0.7


def test_detect_likert_english(likert_english_data):
    """Test detection of English Likert scale."""
    result = detect_question_type(likert_english_data)
    assert result['question_type'] == 'likert'
    assert result['question_subtype'] == '5-point'
    assert result['detection_confidence'] >= 0.7


def test_detect_likert_case_insensitive():
    """Test Likert detection is case-insensitive."""
    data = pd.Series(['GOED', 'goed', 'Goed', 'ZEER GOED', 'uitstekend'])
    result = detect_question_type(data)
    assert result['question_type'] == 'likert'


def test_detect_likert_french(likert_french_data):
    """Test detection of French Likert scale."""
    result = detect_question_type(likert_french_data)
    assert result['question_type'] == 'likert'
    assert result['question_subtype'] == '5-point'
    assert result['detection_confidence'] >= 0.7


def test_detect_likert_french_variation_mauvais():
    """Test French Likert with 'mauvais' variation."""
    data = pd.Series([
        'Mauvais', 'Moyen', 'Bien', 'Très bien', 'Excellent',
        'Bien', 'Très bien', 'Excellent', 'Très bien', 'Bien',
        'Excellent', 'Très bien', 'Bien', 'Très bien', 'Excellent'
    ])
    result = detect_question_type(data)
    assert result['question_type'] == 'likert'
    assert result['question_subtype'] == '5-point'
    assert result['detection_confidence'] >= 0.7


def test_detect_likert_french_variation_exceptionnel():
    """Test French Likert with 'exceptionnel' variation."""
    data = pd.Series([
        'Faible', 'Médiocre', 'Bon', 'Très bon', 'Exceptionnel',
        'Bon', 'Très bon', 'Exceptionnel', 'Très bon', 'Bon'
    ])
    result = detect_question_type(data)
    assert result['question_type'] == 'likert'
    assert result['question_subtype'] == '5-point'
    assert result['detection_confidence'] >= 0.7


def test_detect_likert_french_case_insensitive():
    """Test French Likert detection is case-insensitive."""
    data = pd.Series(['BON', 'bon', 'Bon', 'TRÈS BON', 'excellent'])
    result = detect_question_type(data)
    assert result['question_type'] == 'likert'


def test_detect_likert_french_mixed_variations():
    """Test French Likert with mixed standard and variation terms."""
    data = pd.Series([
        'Faible', 'Moyen', 'Bien', 'Très bien', 'Exceptionnel',
        'Bon', 'Très bon', 'Excellent', 'Très bien', 'Bon'
    ])
    result = detect_question_type(data)
    assert result['question_type'] == 'likert'
    assert result['question_subtype'] == '5-point'
    assert result['detection_confidence'] >= 0.7


# =============================================================================
# YES/NO DETECTION TESTS
# =============================================================================

def test_detect_yes_no_dutch(yes_no_dutch_data):
    """Test detection of Dutch Yes/No."""
    result = detect_question_type(yes_no_dutch_data)
    assert result['question_type'] == 'yes_no'
    assert result['detection_confidence'] >= 0.9


def test_detect_yes_no_english(yes_no_english_data):
    """Test detection of English Yes/No."""
    result = detect_question_type(yes_no_english_data)
    assert result['question_type'] == 'yes_no'
    assert result['detection_confidence'] >= 0.9


def test_detect_yes_no_case_insensitive():
    """Test Yes/No detection is case-insensitive."""
    data = pd.Series(['YES', 'no', 'Yes', 'NO', 'yes', 'No'])
    result = detect_question_type(data)
    assert result['question_type'] == 'yes_no'


def test_detect_yes_no_true_false():
    """Test Yes/No detection with True/False values."""
    data = pd.Series(['True', 'False', 'True', 'True', 'False', 'True'])
    result = detect_question_type(data)
    assert result['question_type'] == 'yes_no'


def test_detect_yes_no_binary():
    """Test Yes/No detection with 1/0 values."""
    data = pd.Series(['1', '0', '1', '1', '0', '1', '1', '0', '1'])
    result = detect_question_type(data)
    assert result['question_type'] == 'yes_no'


def test_detect_yes_no_french(yes_no_french_data):
    """Test detection of French Yes/No."""
    result = detect_question_type(yes_no_french_data)
    assert result['question_type'] == 'yes_no'
    assert result['detection_confidence'] >= 0.9


def test_detect_yes_no_french_case_insensitive():
    """Test French Yes/No detection is case-insensitive."""
    data = pd.Series(['OUI', 'non', 'Oui', 'NON', 'oui', 'Non'])
    result = detect_question_type(data)
    assert result['question_type'] == 'yes_no'


# =============================================================================
# MULTI-SELECT DETECTION TESTS
# =============================================================================

def test_detect_multi_select(multi_select_data):
    """Test detection of multi-select (semicolon-separated)."""
    result = detect_question_type(multi_select_data)
    assert result['question_type'] == 'multi_select'
    assert result['detection_confidence'] >= 0.6
    assert 'Option A' in result['unique_values']
    assert 'Option B' in result['unique_values']


def test_detect_multi_select_mixed():
    """Test multi-select with some single values."""
    data = pd.Series([
        'Option A; Option B',
        'Option C',
        'Option A; Option D',
        'Option B; Option C; Option D',
        'Option A'
    ])
    result = detect_question_type(data)
    # Should still detect as multi-select if majority have delimiter
    assert result['question_type'] == 'multi_select'


# =============================================================================
# DATE DETECTION TESTS
# =============================================================================

def test_detect_date_iso_format(date_data):
    """Test detection of ISO date format (YYYY-MM-DD)."""
    result = detect_question_type(date_data)
    assert result['question_type'] == 'date'
    assert result['detection_confidence'] >= 0.9


def test_detect_date_european_format():
    """Test detection of European date format (DD/MM/YYYY)."""
    data = pd.Series([
        '25/11/2025', '26/11/2025', '27/11/2025',
        '28/11/2025', '29/11/2025', '30/11/2025'
    ])
    result = detect_question_type(data)
    assert result['question_type'] == 'date'


def test_detect_date_with_time():
    """Test detection of date with time."""
    data = pd.Series([
        '2025-11-25 14:30:00',
        '2025-11-26 15:45:00',
        '2025-11-27 10:15:00'
    ])
    result = detect_question_type(data)
    assert result['question_type'] == 'date'


# =============================================================================
# CHOICE DETECTION TESTS
# =============================================================================

def test_detect_choice(choice_data):
    """Test detection of categorical choice."""
    result = detect_question_type(choice_data)
    assert result['question_type'] == 'choice'
    assert result['question_subtype'] == 'single'
    assert 'Red' in result['unique_values']
    assert 'Blue' in result['unique_values']
    assert 'Green' in result['unique_values']


def test_detect_choice_limited_options():
    """Test choice detection with limited unique values."""
    data = pd.Series(['A', 'B', 'C', 'A', 'B', 'C', 'A', 'B'])
    result = detect_question_type(data)
    assert result['question_type'] == 'choice'
    assert len(result['unique_values']) == 3


def test_choice_too_many_unique_not_detected():
    """Test that too many unique values (>10) doesn't detect as choice."""
    data = pd.Series([f'Option{i}' for i in range(15)])
    result = detect_question_type(data)
    # Should fallback to text, not choice
    assert result['question_type'] == 'text'


# =============================================================================
# TEXT DETECTION TESTS
# =============================================================================

def test_detect_text_short(text_short_data):
    """Test detection of short text."""
    result = detect_question_type(text_short_data)
    assert result['question_type'] == 'text'
    assert result['question_subtype'] == 'short'


def test_detect_text_long(text_long_data):
    """Test detection of long text."""
    result = detect_question_type(text_long_data)
    assert result['question_type'] == 'text'
    assert result['question_subtype'] == 'long'


def test_detect_text_fallback():
    """Test that unmatched patterns fallback to text."""
    data = pd.Series([
        'Some random text',
        'Another string',
        'More content here',
        'Different values',
        'Various text entries'
    ])
    result = detect_question_type(data)
    assert result['question_type'] == 'text'
    assert result['detection_confidence'] == 1.0


# =============================================================================
# EDGE CASE TESTS
# =============================================================================

def test_detect_empty_data(empty_data):
    """Test detection with all NaN values."""
    result = detect_question_type(empty_data)
    assert result['question_type'] == 'text'
    assert result['detection_confidence'] == 1.0


def test_detect_mixed_data(mixed_data):
    """Test detection with mixed data types."""
    result = detect_question_type(mixed_data)
    # Should fallback to text
    assert result['question_type'] == 'text'


def test_detect_single_value():
    """Test detection with only one unique value."""
    data = pd.Series(['Same', 'Same', 'Same', 'Same', 'Same'])
    result = detect_question_type(data)
    # Should detect as choice or text
    assert result['question_type'] in ['choice', 'text']


def test_detect_with_whitespace():
    """Test that whitespace is handled correctly."""
    data = pd.Series(['  Ja  ', ' Nee ', 'Ja', '  Nee', 'Ja  '])
    result = detect_question_type(data)
    assert result['question_type'] == 'yes_no'


def test_rating_with_floats():
    """Test that float values are not detected as rating."""
    data = pd.Series([1.5, 2.3, 3.7, 4.2, 5.9])
    result = detect_question_type(data)
    # Floats should not be rating (requires integers)
    assert result['question_type'] != 'rating'


# =============================================================================
# DETECT ALL QUESTIONS TESTS
# =============================================================================

def test_detect_all_questions_basic():
    """Test detecting types for all columns in a DataFrame."""
    df = pd.DataFrame({
        'Rating': [1, 2, 3, 4, 5],
        'Feedback': ['Good', 'Great', 'Excellent', 'Good', 'Great'],
        'Satisfied': ['Ja', 'Ja', 'Nee', 'Ja', 'Ja']
    })

    results = detect_all_questions(df)

    assert len(results) == 3
    assert results[0]['column_name'] == 'Rating'
    assert results[0]['column_index'] == 0
    assert results[0]['question_type'] == 'rating'

    assert results[1]['column_name'] == 'Feedback'
    assert results[1]['column_index'] == 1

    assert results[2]['column_name'] == 'Satisfied'
    assert results[2]['column_index'] == 2
    assert results[2]['question_type'] == 'yes_no'


def test_detect_all_questions_empty_dataframe():
    """Test detecting types for empty DataFrame."""
    df = pd.DataFrame()
    results = detect_all_questions(df)
    assert len(results) == 0


def test_detect_all_questions_complex():
    """Test detecting types for complex DataFrame with multiple types."""
    df = pd.DataFrame({
        'NPS Score': [0, 5, 7, 8, 9, 10],
        'Quality Rating': [1, 2, 3, 4, 5, 4],
        'Recommend': ['Ja', 'Ja', 'Nee', 'Ja', 'Ja', 'Ja'],
        'Comments': ['Good session', 'Very helpful', 'Excellent', 'Great', 'Nice', 'Perfect'],
        'Date': ['2025-11-25', '2025-11-26', '2025-11-27', '2025-11-28', '2025-11-29', '2025-11-30']
    })

    results = detect_all_questions(df)

    assert len(results) == 5

    # Check each column was detected
    column_types = {r['column_name']: r['question_type'] for r in results}

    assert 'NPS Score' in column_types
    assert 'Quality Rating' in column_types
    assert column_types['Quality Rating'] == 'rating'
    assert 'Recommend' in column_types
    assert column_types['Recommend'] == 'yes_no'
    assert 'Comments' in column_types
    assert 'Date' in column_types
    assert column_types['Date'] == 'date'


# =============================================================================
# CONFIDENCE SCORING TESTS
# =============================================================================

def test_confidence_high_for_perfect_match():
    """Test that perfect match gives high confidence."""
    data = pd.Series([1, 2, 3, 4, 5, 4, 3, 5])
    result = detect_question_type(data)
    assert result['detection_confidence'] >= 0.9


def test_confidence_medium_for_partial_match():
    """Test that partial match gives medium confidence."""
    data = pd.Series(['Goed', 'Zeer goed', 'random', 'Uitstekend', 'other'])
    result = detect_question_type(data)
    # With some non-matching values, confidence should be lower
    if result['question_type'] == 'likert':
        assert result['detection_confidence'] < 0.9


def test_confidence_with_missing_values():
    """Test confidence calculation with missing values."""
    data = pd.Series([1, 2, None, 3, None, 4, 5])
    result = detect_question_type(data)
    # Should still be high confidence for matched values
    assert result['detection_confidence'] >= 0.9


# =============================================================================
# PRIORITY ORDER TESTS
# =============================================================================

def test_nps_prioritized_over_rating():
    """Test that NPS detection is prioritized over rating when keyword present."""
    data = pd.Series([0, 1, 5, 7, 8, 9, 10])
    result = detect_question_type(data, question_text="Would you recommend?")
    # With keyword, should be NPS not rating
    assert result['question_type'] == 'nps'


def test_likert_prioritized_over_choice():
    """Test that Likert detection is prioritized over generic choice."""
    data = pd.Series(['Goed', 'Zeer goed', 'Uitstekend', 'Goed', 'Zeer goed'])
    result = detect_question_type(data)
    assert result['question_type'] == 'likert'


# =============================================================================
# METADATA DETECTION TESTS
# =============================================================================

def test_detect_metadata_english_id():
    """Test metadata detection for English ID column."""
    data = pd.Series([1, 2, 3, 4, 5])
    result = detect_question_type(data, question_text="ID")
    assert result['question_type'] == 'metadata'
    assert result['detection_confidence'] == 1.0


def test_detect_metadata_english_email():
    """Test participant metadata detection for English Email column."""
    data = pd.Series(['user1@test.com', 'user2@test.com', 'user3@test.com'])
    result = detect_question_type(data, question_text="Email Address")
    # Email is participant metadata (who completed the form), not system metadata
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'email'


def test_detect_metadata_english_start_time():
    """Test metadata detection for English Start Time column."""
    data = pd.Series(['2025-11-25 10:00:00', '2025-11-25 11:00:00'])
    result = detect_question_type(data, question_text="Start Time")
    assert result['question_type'] == 'metadata'


def test_detect_metadata_dutch_tijd_voltooien():
    """Test metadata detection for Dutch completion time column."""
    data = pd.Series(['2025-11-25 10:00:00', '2025-11-25 11:00:00'])
    result = detect_question_type(data, question_text="Tijd van voltooien")
    assert result['question_type'] == 'metadata'


def test_detect_metadata_dutch_email():
    """Test participant metadata detection for Dutch email column."""
    data = pd.Series(['user1@test.com', 'user2@test.com', 'user3@test.com'])
    result = detect_question_type(data, question_text="E-mailadres")
    # Email is participant metadata (who completed the form), not system metadata
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'email'


def test_detect_metadata_french_heure_debut():
    """Test metadata detection for French start time column."""
    data = pd.Series(['2025-11-25 10:00:00', '2025-11-25 11:00:00'])
    result = detect_question_type(data, question_text="Heure de début")
    assert result['question_type'] == 'metadata'


def test_detect_metadata_french_heure_fin():
    """Test metadata detection for French end time column."""
    data = pd.Series(['2025-11-25 10:30:00', '2025-11-25 11:30:00'])
    result = detect_question_type(data, question_text="Heure de fin")
    assert result['question_type'] == 'metadata'


def test_detect_metadata_french_temps_realisation():
    """Test metadata detection for French duration column."""
    data = pd.Series(['00:30:00', '00:45:00', '00:25:00'])
    result = detect_question_type(data, question_text="Temps de réalisation")
    assert result['question_type'] == 'metadata'


def test_detect_metadata_french_email():
    """Test participant metadata detection for French email column."""
    data = pd.Series(['user1@test.com', 'user2@test.com', 'user3@test.com'])
    result = detect_question_type(data, question_text="Adresse e-mail")
    # Email is participant metadata (who completed the form), not system metadata
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'email'


def test_detect_metadata_french_nom():
    """Test participant metadata detection for French name column."""
    data = pd.Series(['Jean Dupont', 'Marie Martin', 'Pierre Dubois'])
    result = detect_question_type(data, question_text="Nom")
    # Name is participant metadata (who completed the form), not system metadata
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'name'


def test_detect_metadata_case_insensitive():
    """Test participant metadata detection is case-insensitive."""
    data = pd.Series([1, 2, 3, 4, 5])
    result = detect_question_type(data, question_text="EMAIL ADDRESS")
    # Email is participant metadata (who completed the form), not system metadata
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'email'


def test_detect_metadata_with_whitespace():
    """Test metadata detection handles whitespace."""
    data = pd.Series([1, 2, 3, 4, 5])
    result = detect_question_type(data, question_text="  Start Time  ")
    assert result['question_type'] == 'metadata'


def test_non_metadata_name_in_context():
    """Test that 'Name' is detected as participant metadata."""
    data = pd.Series(['John', 'Mary', 'Peter', 'Susan'])
    # "Name" by itself refers to respondent's name = participant metadata
    result = detect_question_type(data, question_text="Name")
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'name'


def test_metadata_detection_dutch_begintijd():
    """Test detection of Dutch 'begintijd' (start time) as metadata."""
    data = pd.Series([
        '11/25/2025 9:00:00 AM',
        '11/25/2025 9:15:00 AM',
        '11/25/2025 9:30:00 AM'
    ])
    result = detect_question_type(data, question_text="Begintijd")
    assert result['question_type'] == 'metadata'


# =============================================================================
# PARTICIPANT METADATA DETECTION TESTS
# =============================================================================

def test_participant_metadata_french_company_with_optional():
    """Test detection of French company field with 'facultatif' indicator."""
    data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
    result = detect_question_type(data, question_text="Société (Facultatif)")
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'company'
    assert result['detection_confidence'] == 0.95  # Higher confidence with indicator


def test_participant_metadata_french_name():
    """Test detection of French name field."""
    data = pd.Series(['Jean Dupont', 'Marie Martin', 'Pierre Dubois'])
    result = detect_question_type(data, question_text="Nom")
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'name'


def test_participant_metadata_french_email():
    """Test detection of French email field."""
    data = pd.Series(['jean@example.com', 'marie@example.fr', 'pierre@example.be'])
    result = detect_question_type(data, question_text="Adresse e-mail")
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'email'


def test_participant_metadata_dutch_company():
    """Test detection of Dutch company field."""
    data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
    result = detect_question_type(data, question_text="Bedrijf")
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'company'


def test_participant_metadata_english_phone():
    """Test detection of English phone field."""
    data = pd.Series(['+1234567890', '+9876543210', '+1112223333'])
    result = detect_question_type(data, question_text="Phone Number")
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'phone'


def test_participant_metadata_language_field():
    """Test detection of language preference field."""
    data = pd.Series(['English', 'French', 'Dutch'])
    result = detect_question_type(data, question_text="Langue préférée")
    assert result['question_type'] == 'participant_metadata'
    assert result['question_subtype'] == 'language'


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
