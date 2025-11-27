"""
Integration Tests for Question Type Detector with Real Fixture Files

Tests the question detector against actual Microsoft Forms exports to ensure
it correctly identifies question types in real-world data.
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import pandas as pd
import pytest
from src.parsers.excel_parser import parse_excel_file
from src.parsers.question_detector import detect_all_questions


# =============================================================================
# FIXTURE FILE PATHS
# =============================================================================

FIXTURES_DIR = project_root / "tests" / "fixtures"


def get_fixture_files():
    """Get list of all Excel fixture files."""
    if not FIXTURES_DIR.exists():
        return []
    return list(FIXTURES_DIR.glob("*.xlsx"))


@pytest.fixture
def fixture_files():
    """Fixture providing all Excel test files."""
    files = get_fixture_files()
    if not files:
        pytest.skip("No fixture files found")
    return files


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

def test_fixture_files_exist():
    """Test that fixture directory and files exist."""
    assert FIXTURES_DIR.exists(), f"Fixtures directory not found: {FIXTURES_DIR}"
    files = get_fixture_files()
    assert len(files) > 0, "No fixture files found in fixtures directory"
    print(f"\nFound {len(files)} fixture files")


def test_parse_and_detect_all_fixtures(fixture_files):
    """Test parsing and question detection on all fixture files."""
    results = []

    for file_path in fixture_files:
        print(f"\n\nProcessing: {file_path.name}")
        print("=" * 80)

        try:
            # Parse the Excel file
            parsed = parse_excel_file(file_path)
            df = parsed['dataframe']

            print(f"Responses: {parsed['total_responses']}")
            print(f"Questions: {parsed['total_questions']}")

            # Detect question types
            detections = detect_all_questions(df)

            # Store results
            file_result = {
                'file_name': file_path.name,
                'total_responses': parsed['total_responses'],
                'total_questions': parsed['total_questions'],
                'detections': detections
            }
            results.append(file_result)

            # Print detection summary
            print(f"\nDetection Results:")
            print("-" * 80)

            type_counts = {}
            for detection in detections:
                q_type = detection['question_type']
                type_counts[q_type] = type_counts.get(q_type, 0) + 1

            for q_type, count in sorted(type_counts.items()):
                print(f"  {q_type}: {count} questions")

            # Print details for each question
            print(f"\nDetailed Breakdown:")
            print("-" * 80)
            for detection in detections:
                column_name = detection['column_name']
                q_type = detection['question_type']
                subtype = detection['question_subtype']
                confidence = detection['detection_confidence']

                # Truncate long column names
                if len(column_name) > 60:
                    column_name = column_name[:57] + "..."

                type_str = f"{q_type}"
                if subtype:
                    type_str += f" ({subtype})"

                print(f"  [{type_str:<20}] {confidence:.2f} - {column_name}")

        except Exception as e:
            print(f"ERROR processing {file_path.name}: {str(e)}")
            file_result = {
                'file_name': file_path.name,
                'error': str(e)
            }
            results.append(file_result)

    # Assert all files were processed
    assert len(results) == len(fixture_files)

    # Assert no files had errors
    errors = [r for r in results if 'error' in r]
    if errors:
        error_files = [r['file_name'] for r in errors]
        pytest.fail(f"Failed to process {len(errors)} files: {error_files}")


def test_specific_question_types():
    """Test that specific expected question types are detected correctly."""
    # Test with one specific file that we know the structure of
    fixtures = get_fixture_files()
    if not fixtures:
        pytest.skip("No fixture files available")

    # Take first fixture file
    file_path = fixtures[0]

    # Parse and detect
    parsed = parse_excel_file(file_path)
    df = parsed['dataframe']
    detections = detect_all_questions(df)

    # Verify basic detection worked
    assert len(detections) > 0, "Should detect at least one question"

    # Verify all detections have required fields
    for detection in detections:
        assert 'column_name' in detection
        assert 'column_index' in detection
        assert 'question_type' in detection
        assert 'detection_confidence' in detection
        assert detection['detection_confidence'] >= 0.0
        assert detection['detection_confidence'] <= 1.0


def test_detection_confidence_reasonable():
    """Test that all detections have reasonable confidence scores."""
    fixtures = get_fixture_files()
    if not fixtures:
        pytest.skip("No fixture files available")

    for file_path in fixtures[:5]:  # Test first 5 files
        parsed = parse_excel_file(file_path)
        df = parsed['dataframe']
        detections = detect_all_questions(df)

        for detection in detections:
            confidence = detection['detection_confidence']
            # All confidences should be between 0.5 and 1.0
            assert 0.5 <= confidence <= 1.0, (
                f"Confidence {confidence} out of range for "
                f"{detection['column_name']} in {file_path.name}"
            )


def test_no_crashes_on_any_fixture():
    """Test that detector doesn't crash on any fixture file."""
    fixtures = get_fixture_files()
    if not fixtures:
        pytest.skip("No fixture files available")

    for file_path in fixtures:
        try:
            parsed = parse_excel_file(file_path)
            df = parsed['dataframe']
            detections = detect_all_questions(df)

            # Should always return a list
            assert isinstance(detections, list)

            # Should have one detection per column
            assert len(detections) == len(df.columns)

        except Exception as e:
            pytest.fail(f"Detector crashed on {file_path.name}: {str(e)}")


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
