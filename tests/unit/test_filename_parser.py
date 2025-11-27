"""
Unit tests for filename parser

Tests extraction of course metadata from Microsoft Forms export filenames.
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.parsers.filename_parser import parse_filename


def test_basic_dutch_pattern():
    """Test basic Dutch pattern with season and day"""
    result = parse_filename("Board Effectiveness najaar 2024 Dag 1 (1-19).xlsx")

    assert result['course_type'] == "Board Effectiveness"
    assert result['period'] == "najaar 2024"
    assert result['day'] == 1
    assert result['participant_range'] == "1-19"
    assert result['is_anonymous'] is False
    assert result['original_filename'] == "Board Effectiveness najaar 2024 Dag 1 (1-19).xlsx"


def test_french_pattern():
    """Test French pattern with language code and jour"""
    result = parse_filename("Director Effectiveness FR 2025_2 - Jour 3(1-27).xlsx")

    assert result['course_type'] == "Director Effectiveness"
    assert result['period'] == "FR 2025_2"
    assert result['day'] == 3
    assert result['participant_range'] == "1-27"
    assert result['is_anonymous'] is False


def test_english_date_pattern():
    """Test English date pattern with full date"""
    result = parse_filename("AI for Boards - 18 September 2025(1-7).xlsx")

    assert result['course_type'] == "AI for Boards"
    assert result['period'] == "18 September 2025"
    assert result['day'] is None
    assert result['participant_range'] == "1-7"
    assert result['is_anonymous'] is False


def test_anonymous_suffix():
    """Test detection of anonymous suffix"""
    result = parse_filename("Board Effectiveness najaar 2024 Dag 1  (1-19) - anonym.xlsx")

    assert result['course_type'] == "Board Effectiveness"
    assert result['period'] == "najaar 2024"
    assert result['day'] == 1
    assert result['participant_range'] == "1-19"
    assert result['is_anonymous'] is True


def test_lowercase_dag():
    """Test lowercase 'dag' detection"""
    result = parse_filename("Board Effectiveness najaar 2024 dag 6 + globaal  (1-2).xlsx")

    assert result['course_type'] == "Board Effectiveness"
    assert result['period'] == "najaar 2024"
    assert result['day'] == 6
    assert result['participant_range'] == "1-2"


def test_globaal_suffix():
    """Test removal of '+ globaal' suffix"""
    result = parse_filename("Board Effectiveness voorjaar 2025 - Dag 6 + Globaal (1-12).xlsx")

    assert result['course_type'] == "Board Effectiveness"
    assert result['period'] == "voorjaar 2025"
    assert result['day'] == 6
    assert result['participant_range'] == "1-12"


def test_capitalized_season():
    """Test capitalized Najaar/Voorjaar"""
    result = parse_filename("Board Effectiveness Najaar 2025 Dag 1(1-22).xlsx")

    assert result['course_type'] == "Board Effectiveness"
    assert result['period'] == "Najaar 2025"
    assert result['day'] == 1


def test_nl_language_code():
    """Test NL language code pattern"""
    result = parse_filename("Module Board Simulation NL 2025 Voorjaar (1-4).xlsx")

    # Note: "Voorjaar" remains in course_type because NL 2025 matches first as period
    assert result['course_type'] == "Module Board Simulation Voorjaar"
    assert result['period'] == "NL 2025"
    assert result['day'] is None
    assert result['participant_range'] == "1-4"


def test_no_day_no_period():
    """Test filename without day or clear period"""
    result = parse_filename("Follow-up participants - Template.xlsx")

    # Template suffix remains part of course_type (no participant range to strip)
    assert result['course_type'] == "Follow-up participants - Template"
    assert result['period'] is None
    assert result['day'] is None
    assert result['participant_range'] is None
    assert result['is_anonymous'] is False


def test_year_only_period():
    """Test filename with just year in name"""
    result = parse_filename("Follow-up participants - Sustainable governance redefined 2025.xlsx")

    # Year stays in course_type because it doesn't match a standard period pattern
    assert result['course_type'] == "Follow-up participants - Sustainable governance redefined 2025"
    # No standard period pattern matches, so period should be None
    assert result['period'] is None
    assert result['day'] is None


def test_extra_spaces():
    """Test handling of extra spaces"""
    result = parse_filename("Board Effectiveness voorjaar 2025 Dag 1  (1-16).xlsx")

    assert result['course_type'] == "Board Effectiveness"
    assert result['period'] == "voorjaar 2025"
    assert result['day'] == 1
    assert result['participant_range'] == "1-16"


def test_hyphen_separator():
    """Test hyphen separator in filename"""
    result = parse_filename("Board Effectiveness Najaar 2025 - Dag 3(1-13).xlsx")

    assert result['course_type'] == "Board Effectiveness"
    assert result['period'] == "Najaar 2025"
    assert result['day'] == 3


def test_full_path():
    """Test parsing when full path is provided"""
    full_path = r"c:\Users\Test\Documents\Board Effectiveness najaar 2024 Dag 1 (1-19).xlsx"
    result = parse_filename(full_path)

    assert result['course_type'] == "Board Effectiveness"
    assert result['period'] == "najaar 2024"
    assert result['day'] == 1
    assert result['original_filename'] == "Board Effectiveness najaar 2024 Dag 1 (1-19).xlsx"


def test_french_anonymous():
    """Test French pattern with anonymous suffix"""
    result = parse_filename("Director Effectiveness FR 2025_2 - Jour 3(1-27)- anonym.xlsx")

    assert result['course_type'] == "Director Effectiveness"
    assert result['period'] == "FR 2025_2"
    assert result['day'] == 3
    assert result['participant_range'] == "1-27"
    assert result['is_anonymous'] is True


def test_all_fixture_files():
    """Test parsing all fixture files to ensure no crashes"""
    fixtures = [
        "AI for Boards - 18 September 2025(1-7) - anonym.xlsx",
        "AI for Boards - 18 September 2025(1-7).xlsx",
        "Board Effectiveness najaar 2024 Dag 1  (1-19) - anonym.xlsx",
        "Board Effectiveness najaar 2024 Dag 1  (1-19).xlsx",
        "Board Effectiveness najaar 2024 Dag 2(1-26).xlsx",
        "Board Effectiveness najaar 2024 Dag 3(1-20).xlsx",
        "Board Effectiveness najaar 2024 Dag 4(1-21).xlsx",
        "Board Effectiveness najaar 2024 Dag 5(1-17).xlsx",
        "Board Effectiveness najaar 2024 dag 6 + globaal  (1-2).xlsx",
        "Board Effectiveness Najaar 2025 - Dag 3(1-13).xlsx",
        "Board Effectiveness Najaar 2025 Dag 1(1-22).xlsx",
        "Board Effectiveness Najaar 2025 Dag 2(1-25).xlsx",
        "Board Effectiveness Najaar 2025 Dag 4(1-12).xlsx",
        "Board Effectiveness Najaar 2025 Dag 5(1-17).xlsx",
        "Board Effectiveness voorjaar 2025 - Dag 3 (1-16).xlsx",
        "Board Effectiveness voorjaar 2025 - Dag 6 + Globaal (1-12).xlsx",
        "Board Effectiveness voorjaar 2025 Dag 1  (1-16).xlsx",
        "Board Effectiveness voorjaar 2025 Dag 2(1-15).xlsx",
        "Board Effectiveness voorjaar 2025 Dag 4(1-14).xlsx",
        "Board Effectiveness voorjaar 2025 Dag 5(1-7).xlsx",
        "Director Effectiveness FR 2025_2 - Jour 3(1-27)- anonym.xlsx",
        "Director Effectiveness FR 2025_2 - Jour 3(1-27).xlsx",
        "Director Effectiveness Najaar 2025 Dag 1(1-15) - anonym.xlsx",
        "Director Effectiveness Najaar 2025 Dag 1(1-15).xlsx",
        "Follow-up participants - Sustainable governance redefined 2025.xlsx",
        "Follow-up participants - Template.xlsx",
        "Module Board Simulation NL 2025 Voorjaar (1-4) - anonym.xlsx",
        "Module Board Simulation NL 2025 Voorjaar (1-4).xlsx",
    ]

    for filename in fixtures:
        result = parse_filename(filename)
        # Verify all required fields exist
        assert 'course_type' in result
        assert 'period' in result
        assert 'day' in result
        assert 'participant_range' in result
        assert 'is_anonymous' in result
        assert 'original_filename' in result
        # Verify course_type is never empty
        assert result['course_type'] != ""
        assert result['course_type'] is not None


if __name__ == "__main__":
    # Run basic tests
    print("Running filename parser tests...")

    test_basic_dutch_pattern()
    print("[PASS] Basic Dutch pattern")

    test_french_pattern()
    print("[PASS] French pattern")

    test_english_date_pattern()
    print("[PASS] English date pattern")

    test_anonymous_suffix()
    print("[PASS] Anonymous suffix")

    test_lowercase_dag()
    print("[PASS] Lowercase dag")

    test_globaal_suffix()
    print("[PASS] Globaal suffix")

    test_capitalized_season()
    print("[PASS] Capitalized season")

    test_nl_language_code()
    print("[PASS] NL language code")

    test_no_day_no_period()
    print("[PASS] No day/period")

    test_year_only_period()
    print("[PASS] Year only period")

    test_extra_spaces()
    print("[PASS] Extra spaces")

    test_hyphen_separator()
    print("[PASS] Hyphen separator")

    test_full_path()
    print("[PASS] Full path")

    test_french_anonymous()
    print("[PASS] French anonymous")

    test_all_fixture_files()
    print("[PASS] All fixture files")

    print("\n[SUCCESS] All tests passed!")
