"""
Manual Test Script for Validators

Demonstrates validators with various scenarios. Run this to manually test
validation behavior with different types of files.
"""

import sys
from pathlib import Path
import pandas as pd
import tempfile

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.validators import (
    validate_upload,
    validate_file_size,
    validate_file_format,
    validate_file_content,
    validate_dataframe_structure,
    validate_data_quality
)


def print_result(title: str, result: dict):
    """Pretty print validation result."""
    print(f"\n{'=' * 60}")
    print(f"{title}")
    print(f"{'=' * 60}")
    print(f"Valid: {result['valid']}")

    if 'errors' in result and result['errors']:
        print("\nErrors:")
        for error in result['errors']:
            print(f"  - {error}")

    if 'warnings' in result and result['warnings']:
        print("\nWarnings:")
        for warning in result['warnings']:
            print(f"  - {warning}")

    if result['valid'] and not result.get('warnings'):
        print("No errors or warnings!")


def test_valid_file():
    """Test validation with a valid file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "valid.xlsx"
        df = pd.DataFrame({
            'Question 1': ['Answer 1', 'Answer 2', 'Answer 3'] * 5,  # 15 responses
            'Question 2': [5, 4, 3] * 5,
            'Question 3': ['Yes', 'No', 'Maybe'] * 5
        })
        df.to_excel(file_path, index=False)

        result = validate_upload(file_path)
        print_result("Test 1: Valid File", result)


def test_empty_file():
    """Test validation with an empty file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "empty.xlsx"
        file_path.touch()

        result = validate_upload(file_path)
        print_result("Test 2: Empty File", result)


def test_invalid_format():
    """Test validation with invalid format."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "invalid.txt"
        file_path.write_text("This is not an Excel file")

        result = validate_upload(file_path)
        print_result("Test 3: Invalid Format", result)


def test_missing_values():
    """Test validation with high percentage of missing values."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "missing.xlsx"
        df = pd.DataFrame({
            'Complete Question': [1, 2, 3, 4, 5],
            'Mostly Missing': [1, None, None, None, None],  # 80% missing
            'Completely Empty': [None, None, None, None, None]  # 100% missing
        })
        df.to_excel(file_path, index=False)

        result = validate_upload(file_path)
        print_result("Test 4: High Missing Values", result)


def test_duplicate_columns():
    """Test validation with duplicate column names."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "duplicates.xlsx"
        # Simulate pandas auto-renaming of duplicate columns
        df = pd.DataFrame({
            'Question': [1, 2, 3],
            'Question.1': [4, 5, 6],
            'Question.2': [7, 8, 9]
        })
        df.to_excel(file_path, index=False)

        result = validate_upload(file_path)
        print_result("Test 5: Duplicate Column Names", result)


def test_small_dataset():
    """Test validation with small dataset."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "small.xlsx"
        df = pd.DataFrame({
            'Question 1': [1, 2, 3],
            'Question 2': [4, 5, 6]
        })
        df.to_excel(file_path, index=False)

        result = validate_upload(file_path)
        print_result("Test 6: Small Dataset", result)


def test_unnamed_columns():
    """Test validation with unnamed columns."""
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "unnamed.xlsx"
        df = pd.DataFrame({
            'Named Question': [1, 2, 3, 4, 5],
            'Unnamed: 1': [6, 7, 8, 9, 10],
            'Unnamed: 2': [11, 12, 13, 14, 15]
        })
        df.to_excel(file_path, index=False)

        result = validate_upload(file_path)
        print_result("Test 7: Unnamed Columns", result)


def test_real_fixture():
    """Test validation with a real fixture file."""
    fixtures_dir = project_root / "tests" / "fixtures"
    excel_files = list(fixtures_dir.glob("*.xlsx"))

    if excel_files:
        file_path = excel_files[0]
        result = validate_upload(file_path)
        print_result(f"Test 8: Real Fixture ({file_path.name})", result)
    else:
        print("\nTest 8: Real Fixture - SKIPPED (no fixtures found)")


def test_insufficient_data():
    """Test validation with insufficient rows/columns."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Test insufficient rows
        file_path = Path(tmpdir) / "insufficient_rows.xlsx"
        df = pd.DataFrame({'Q1': [], 'Q2': []})  # No rows
        df.to_excel(file_path, index=False)

        result = validate_upload(file_path)
        print_result("Test 9: Insufficient Rows", result)

        # Test insufficient columns
        file_path = Path(tmpdir) / "insufficient_cols.xlsx"
        df = pd.DataFrame({'Q1': [1, 2, 3]})  # Only 1 column
        df.to_excel(file_path, index=False)

        # Validate with minimum 2 columns requirement
        result = validate_dataframe_structure(df, min_questions=2)
        print_result("Test 10: Insufficient Columns", result)


def main():
    """Run all manual tests."""
    print("\n" + "=" * 60)
    print("VALIDATOR MANUAL TEST SUITE")
    print("=" * 60)

    test_valid_file()
    test_empty_file()
    test_invalid_format()
    test_missing_values()
    test_duplicate_columns()
    test_small_dataset()
    test_unnamed_columns()
    test_real_fixture()
    test_insufficient_data()

    print("\n" + "=" * 60)
    print("All manual tests completed!")
    print("=" * 60)


if __name__ == '__main__':
    main()
