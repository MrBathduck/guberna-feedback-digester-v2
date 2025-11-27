"""
Integration test for filename parsing in Upload page

Tests that filename metadata is correctly parsed and used when saving to database.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.parsers.filename_parser import parse_filename


def test_filename_parsing_for_upload():
    """
    Test that filename parser extracts metadata correctly for upload workflow.

    This tests the integration between filename_parser and the Upload page.
    """

    # Test case 1: Standard Board Effectiveness course
    filename1 = "Board Effectiveness najaar 2024 Dag 1 (1-19).xlsx"
    result1 = parse_filename(filename1)

    assert result1['course_type'] == "Board Effectiveness"
    assert result1['period'] == "najaar 2024"
    assert result1['day'] == 1
    print(f"[PASS] Test 1: {filename1}")
    print(f"       Course: {result1['course_type']}, Period: {result1['period']}, Day: {result1['day']}")

    # Test case 2: French Director Effectiveness
    filename2 = "Director Effectiveness FR 2025_2 - Jour 3(1-27).xlsx"
    result2 = parse_filename(filename2)

    assert result2['course_type'] == "Director Effectiveness"
    assert result2['period'] == "FR 2025_2"
    assert result2['day'] == 3
    print(f"[PASS] Test 2: {filename2}")
    print(f"       Course: {result2['course_type']}, Period: {result2['period']}, Day: {result2['day']}")

    # Test case 3: English date format
    filename3 = "AI for Boards - 18 September 2025(1-7).xlsx"
    result3 = parse_filename(filename3)

    assert result3['course_type'] == "AI for Boards"
    assert result3['period'] == "18 September 2025"
    assert result3['day'] is None
    print(f"[PASS] Test 3: {filename3}")
    print(f"       Course: {result3['course_type']}, Period: {result3['period']}, Day: {result3['day']}")

    # Test case 4: Template file (no structured metadata)
    filename4 = "Follow-up participants - Template.xlsx"
    result4 = parse_filename(filename4)

    assert result4['course_type'] == "Follow-up participants - Template"
    assert result4['period'] is None
    assert result4['day'] is None
    print(f"[PASS] Test 4: {filename4}")
    print(f"       Course: {result4['course_type']}, Period: {result4['period']}, Day: {result4['day']}")

    print("\n" + "=" * 80)
    print("[SUCCESS] All integration tests passed!")
    print("=" * 80)


def test_metadata_usage_in_form_insert():
    """
    Test that parsed metadata can be used in database insert operations.

    This simulates what happens in the Upload page's save_to_database() function.
    """

    # Parse filename
    filename = "Board Effectiveness voorjaar 2025 Dag 3 (1-16).xlsx"
    metadata = parse_filename(filename)

    # Simulate form insert parameters
    form_params = {
        'filename': filename,
        'event_name': metadata['course_type'],
        'event_date': None,
        'course_type': metadata['course_type'],
        'course_language': None,
        'total_responses': 16,
        'total_questions': 25,
    }

    # Verify parameters are correct
    assert form_params['event_name'] == "Board Effectiveness"
    assert form_params['course_type'] == "Board Effectiveness"
    assert form_params['filename'] == filename

    print(f"\n[PASS] Metadata usage test")
    print(f"       Form parameters ready for insert:")
    print(f"       - event_name: {form_params['event_name']}")
    print(f"       - course_type: {form_params['course_type']}")
    print(f"       - filename: {form_params['filename']}")


if __name__ == "__main__":
    print("=" * 80)
    print("INTEGRATION TEST: Filename Parsing for Upload Page")
    print("=" * 80)

    test_filename_parsing_for_upload()
    test_metadata_usage_in_form_insert()

    print("\n[SUCCESS] All integration tests completed successfully!")
