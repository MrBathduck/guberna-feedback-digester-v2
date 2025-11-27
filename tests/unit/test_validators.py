"""
Unit Tests for Input Validators

Tests all validation functions for file uploads and data quality checks.
"""

import sys
from pathlib import Path
import pytest
import pandas as pd
import tempfile
import os

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.validators import (
    validate_file_size,
    validate_file_format,
    validate_file_content,
    validate_dataframe_structure,
    validate_data_quality,
    validate_upload,
    MAX_FILE_SIZE_MB,
    ALLOWED_EXTENSIONS,
    MIN_RESPONSES_DEFAULT,
    MIN_QUESTIONS_DEFAULT,
    MAX_MISSING_PERCENTAGE
)


# Test Fixtures
@pytest.fixture
def temp_dir():
    """Create temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def valid_excel_file(temp_dir):
    """Create a valid Excel file with sample data."""
    file_path = temp_dir / "valid.xlsx"
    df = pd.DataFrame({
        'Question 1': ['Answer 1', 'Answer 2', 'Answer 3'],
        'Question 2': [5, 4, 3],
        'Question 3': ['Yes', 'No', 'Yes']
    })
    df.to_excel(file_path, index=False)
    return file_path


@pytest.fixture
def valid_csv_file(temp_dir):
    """Create a valid CSV file with sample data."""
    file_path = temp_dir / "valid.csv"
    df = pd.DataFrame({
        'Question 1': ['Answer 1', 'Answer 2', 'Answer 3'],
        'Question 2': [5, 4, 3],
        'Question 3': ['Yes', 'No', 'Yes']
    })
    df.to_csv(file_path, index=False)
    return file_path


@pytest.fixture
def empty_file(temp_dir):
    """Create an empty file."""
    file_path = temp_dir / "empty.xlsx"
    file_path.touch()
    return file_path


@pytest.fixture
def large_file(temp_dir):
    """Create a file larger than max size (for testing)."""
    file_path = temp_dir / "large.xlsx"
    # Create a file with 1MB of data
    with open(file_path, 'wb') as f:
        f.write(b'0' * (1024 * 1024))
    return file_path


@pytest.fixture
def sample_dataframe():
    """Create a sample DataFrame for testing."""
    return pd.DataFrame({
        'Question 1': ['Answer 1', 'Answer 2', 'Answer 3'],
        'Question 2': [5, 4, 3],
        'Question 3': ['Yes', 'No', 'Yes']
    })


@pytest.fixture
def empty_dataframe():
    """Create an empty DataFrame."""
    return pd.DataFrame()


@pytest.fixture
def dataframe_with_missing_values():
    """Create a DataFrame with missing values."""
    return pd.DataFrame({
        'Question 1': ['Answer 1', None, 'Answer 3', None, 'Answer 5'],
        'Question 2': [5, 4, None, 2, 1],
        'Question 3': [None, None, None, None, None]  # 100% missing
    })


@pytest.fixture
def dataframe_with_duplicates():
    """Create a DataFrame with duplicate column names (pandas auto-renamed)."""
    # When pandas reads a file with duplicate columns, it auto-renames them
    df = pd.DataFrame({
        'Question 1': ['Answer 1', 'Answer 2'],
        'Question 2': [5, 4],
        'Question 1.1': ['Yes', 'No']  # Simulates pandas auto-rename of duplicate 'Question 1'
    })
    return df


# Tests for validate_file_size
def test_validate_file_size_valid(valid_excel_file):
    """Test file size validation with valid file."""
    result = validate_file_size(valid_excel_file)
    assert result['valid'] is True
    assert result['error'] is None


def test_validate_file_size_too_large(large_file):
    """Test file size validation with file exceeding limit."""
    result = validate_file_size(large_file, max_size_mb=0.5)  # 0.5 MB limit
    assert result['valid'] is False
    assert 'exceeds maximum allowed size' in result['error']


def test_validate_file_size_nonexistent():
    """Test file size validation with nonexistent file."""
    result = validate_file_size(Path("nonexistent.xlsx"))
    assert result['valid'] is False
    assert 'does not exist' in result['error']


def test_validate_file_size_custom_limit(valid_excel_file):
    """Test file size validation with custom size limit."""
    result = validate_file_size(valid_excel_file, max_size_mb=1000)
    assert result['valid'] is True


# Tests for validate_file_format
def test_validate_file_format_xlsx(valid_excel_file):
    """Test format validation with .xlsx file."""
    result = validate_file_format(valid_excel_file)
    assert result['valid'] is True
    assert result['error'] is None


def test_validate_file_format_csv(valid_csv_file):
    """Test format validation with .csv file."""
    result = validate_file_format(valid_csv_file)
    assert result['valid'] is True
    assert result['error'] is None


def test_validate_file_format_invalid(temp_dir):
    """Test format validation with unsupported format."""
    file_path = temp_dir / "invalid.txt"
    file_path.touch()
    result = validate_file_format(file_path)
    assert result['valid'] is False
    assert 'Unsupported file format' in result['error']
    assert '.txt' in result['error']


def test_validate_file_format_case_insensitive(temp_dir):
    """Test format validation is case-insensitive."""
    file_path = temp_dir / "valid.XLSX"
    file_path.touch()
    result = validate_file_format(file_path)
    assert result['valid'] is True


def test_validate_file_format_no_extension(temp_dir):
    """Test format validation with file without extension."""
    file_path = temp_dir / "noextension"
    file_path.touch()
    result = validate_file_format(file_path)
    assert result['valid'] is False


# Tests for validate_file_content
def test_validate_file_content_valid(valid_excel_file):
    """Test content validation with valid file."""
    result = validate_file_content(valid_excel_file)
    assert result['valid'] is True
    assert result['error'] is None


def test_validate_file_content_empty(empty_file):
    """Test content validation with empty file."""
    result = validate_file_content(empty_file)
    assert result['valid'] is False
    assert 'empty' in result['error'].lower()


def test_validate_file_content_nonexistent():
    """Test content validation with nonexistent file."""
    result = validate_file_content(Path("nonexistent.xlsx"))
    assert result['valid'] is False
    assert 'does not exist' in result['error']


# Tests for validate_dataframe_structure
def test_validate_dataframe_structure_valid(sample_dataframe):
    """Test DataFrame structure validation with valid data."""
    result = validate_dataframe_structure(sample_dataframe)
    assert result['valid'] is True
    assert result['error'] is None


def test_validate_dataframe_structure_empty(empty_dataframe):
    """Test DataFrame structure validation with empty DataFrame."""
    result = validate_dataframe_structure(empty_dataframe)
    assert result['valid'] is False
    assert 'no data' in result['error'].lower()


def test_validate_dataframe_structure_insufficient_rows(sample_dataframe):
    """Test DataFrame structure validation with insufficient rows."""
    result = validate_dataframe_structure(sample_dataframe, min_responses=10)
    assert result['valid'] is False
    assert 'Insufficient responses' in result['error']


def test_validate_dataframe_structure_insufficient_columns(sample_dataframe):
    """Test DataFrame structure validation with insufficient columns."""
    result = validate_dataframe_structure(sample_dataframe, min_questions=10)
    assert result['valid'] is False
    assert 'Insufficient questions' in result['error']


def test_validate_dataframe_structure_small_dataset_warning(sample_dataframe):
    """Test warning for small datasets."""
    result = validate_dataframe_structure(sample_dataframe)
    assert result['valid'] is True
    assert len(result['warnings']) > 0
    assert 'Small dataset' in result['warnings'][0]


def test_validate_dataframe_structure_large_dataset_no_warning():
    """Test no warning for large datasets."""
    large_df = pd.DataFrame({
        'Q1': range(100),
        'Q2': range(100)
    })
    result = validate_dataframe_structure(large_df)
    assert result['valid'] is True
    assert len(result['warnings']) == 0


# Tests for validate_data_quality
def test_validate_data_quality_clean_data(sample_dataframe):
    """Test data quality validation with clean data."""
    result = validate_data_quality(sample_dataframe)
    assert result['valid'] is True
    assert len(result['warnings']) == 0


def test_validate_data_quality_duplicate_columns(dataframe_with_duplicates):
    """Test data quality validation with duplicate columns (pandas auto-renamed)."""
    result = validate_data_quality(dataframe_with_duplicates)
    assert result['valid'] is True
    assert len(result['warnings']) > 0
    # Should detect the 'Question 1.1' as a pandas-renamed duplicate
    assert any('auto-renamed' in w for w in result['warnings'])


def test_validate_data_quality_unnamed_columns():
    """Test data quality validation with unnamed columns."""
    df = pd.DataFrame({
        'Question 1': [1, 2, 3],
        'Unnamed: 1': [4, 5, 6]
    })
    result = validate_data_quality(df)
    assert result['valid'] is True
    assert any('without headers' in w for w in result['warnings'])


def test_validate_data_quality_high_missing_percentage(dataframe_with_missing_values):
    """Test data quality validation with high missing percentage."""
    result = validate_data_quality(dataframe_with_missing_values)
    assert result['valid'] is True
    # Should have warnings for Question 1 (40%) and Question 3 (100%)
    missing_warnings = [w for w in result['warnings'] if 'missing values' in w]
    assert len(missing_warnings) > 0


def test_validate_data_quality_empty_columns(dataframe_with_missing_values):
    """Test data quality validation with completely empty columns."""
    result = validate_data_quality(dataframe_with_missing_values)
    assert result['valid'] is True
    assert any('no responses' in w for w in result['warnings'])


def test_validate_data_quality_no_missing_values():
    """Test data quality validation with no missing values."""
    df = pd.DataFrame({
        'Q1': [1, 2, 3, 4, 5],
        'Q2': ['a', 'b', 'c', 'd', 'e']
    })
    result = validate_data_quality(df)
    assert result['valid'] is True
    assert len(result['warnings']) == 0


# Tests for validate_upload (comprehensive)
def test_validate_upload_valid_excel(valid_excel_file):
    """Test comprehensive validation with valid Excel file."""
    result = validate_upload(valid_excel_file)
    assert result['valid'] is True
    assert len(result['errors']) == 0


def test_validate_upload_valid_csv(valid_csv_file):
    """Test comprehensive validation with valid CSV file."""
    result = validate_upload(valid_csv_file)
    assert result['valid'] is True
    assert len(result['errors']) == 0


def test_validate_upload_nonexistent_file():
    """Test comprehensive validation with nonexistent file."""
    result = validate_upload(Path("nonexistent.xlsx"))
    assert result['valid'] is False
    assert len(result['errors']) > 0


def test_validate_upload_empty_file(empty_file):
    """Test comprehensive validation with empty file."""
    result = validate_upload(empty_file)
    assert result['valid'] is False
    assert any('empty' in e.lower() for e in result['errors'])


def test_validate_upload_invalid_format(temp_dir):
    """Test comprehensive validation with invalid format."""
    file_path = temp_dir / "invalid.txt"
    file_path.write_text("Some text")
    result = validate_upload(file_path)
    assert result['valid'] is False
    assert any('format' in e.lower() for e in result['errors'])


def test_validate_upload_large_file(large_file):
    """Test comprehensive validation with oversized file."""
    result = validate_upload(large_file)
    # May fail on size or parsing, both acceptable
    assert result['valid'] is False


def test_validate_upload_with_warnings(temp_dir):
    """Test comprehensive validation returns warnings for quality issues."""
    file_path = temp_dir / "warnings.xlsx"
    df = pd.DataFrame({
        'Question 1': [1, 2, 3],
        'Question 2': [None, None, None]  # Empty column
    })
    df.to_excel(file_path, index=False)

    result = validate_upload(file_path)
    # Should be valid but have warnings
    assert result['valid'] is True
    assert len(result['warnings']) > 0


def test_validate_upload_corrupted_file(temp_dir):
    """Test comprehensive validation with corrupted Excel file."""
    file_path = temp_dir / "corrupted.xlsx"
    file_path.write_bytes(b'corrupted data not an excel file')
    result = validate_upload(file_path)
    assert result['valid'] is False
    assert len(result['errors']) > 0


def test_validate_upload_returns_all_keys(valid_excel_file):
    """Test that validate_upload returns all expected keys."""
    result = validate_upload(valid_excel_file)
    assert 'valid' in result
    assert 'errors' in result
    assert 'warnings' in result
    assert isinstance(result['errors'], list)
    assert isinstance(result['warnings'], list)


# Edge Cases
def test_validate_file_size_zero_bytes(empty_file):
    """Test file size validation allows zero bytes (content validation catches it)."""
    result = validate_file_size(empty_file)
    assert result['valid'] is True  # Size check passes, content check catches empty


def test_validate_dataframe_structure_single_row():
    """Test DataFrame structure validation with single row."""
    df = pd.DataFrame({'Q1': [1], 'Q2': [2]})
    result = validate_dataframe_structure(df, min_responses=1)
    assert result['valid'] is True


def test_validate_dataframe_structure_single_column():
    """Test DataFrame structure validation with single column."""
    df = pd.DataFrame({'Q1': [1, 2, 3]})
    result = validate_dataframe_structure(df, min_questions=1)
    assert result['valid'] is True


def test_validate_data_quality_exactly_50_percent_missing():
    """Test data quality validation at exactly 50% missing threshold."""
    df = pd.DataFrame({
        'Q1': [1, 2, None, None]  # Exactly 50%
    })
    result = validate_data_quality(df)
    assert result['valid'] is True
    # Should not trigger warning (> 50%, not >= 50%)
    missing_warnings = [w for w in result['warnings'] if 'Q1' in w and 'missing' in w]
    assert len(missing_warnings) == 0


def test_validate_data_quality_just_over_50_percent_missing():
    """Test data quality validation just over 50% missing threshold."""
    df = pd.DataFrame({
        'Q1': [1, None, None]  # 66.7% missing
    })
    result = validate_data_quality(df)
    assert result['valid'] is True
    missing_warnings = [w for w in result['warnings'] if 'Q1' in w and 'missing' in w]
    assert len(missing_warnings) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
