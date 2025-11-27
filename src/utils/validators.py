"""
Input Validators for File Upload and Data Quality

Validates file uploads and data quality before processing Microsoft Forms exports.
Provides clear error messages for common issues.

Example usage:
    >>> from pathlib import Path
    >>> result = validate_upload(Path("feedback.xlsx"))
    >>> if result['valid']:
    >>>     print("File is valid!")
    >>> else:
    >>>     for error in result['errors']:
    >>>         print(f"Error: {error}")
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
import pandas as pd


# Constants
MAX_FILE_SIZE_MB = 200
ALLOWED_EXTENSIONS = ['.xlsx', '.csv']
MIN_RESPONSES_DEFAULT = 1
MIN_QUESTIONS_DEFAULT = 1
MAX_MISSING_PERCENTAGE = 50.0


def validate_file_size(file_path: Path, max_size_mb: int = MAX_FILE_SIZE_MB) -> Dict[str, Any]:
    """
    Validate file size is within acceptable limits.

    Args:
        file_path: Path to file
        max_size_mb: Maximum allowed size in megabytes

    Returns:
        Dict with 'valid': bool and 'error': Optional[str]

    Example:
        >>> result = validate_file_size(Path("large_file.xlsx"), max_size_mb=100)
        >>> if not result['valid']:
        >>>     print(result['error'])
    """
    try:
        if not file_path.exists():
            return {
                'valid': False,
                'error': f"File does not exist: {file_path}"
            }

        file_size_bytes = file_path.stat().st_size
        file_size_mb = file_size_bytes / (1024 * 1024)

        if file_size_mb > max_size_mb:
            return {
                'valid': False,
                'error': (
                    f"File size ({file_size_mb:.2f} MB) exceeds maximum "
                    f"allowed size ({max_size_mb} MB)"
                )
            }

        return {'valid': True, 'error': None}

    except Exception as e:
        return {
            'valid': False,
            'error': f"Error checking file size: {str(e)}"
        }


def validate_file_format(file_path: Path) -> Dict[str, Any]:
    """
    Validate file has supported extension.

    Args:
        file_path: Path to file

    Returns:
        Dict with 'valid': bool and 'error': Optional[str]

    Example:
        >>> result = validate_file_format(Path("data.txt"))
        >>> if not result['valid']:
        >>>     print(result['error'])  # "Unsupported file format..."
    """
    try:
        extension = file_path.suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            allowed_str = ', '.join(ALLOWED_EXTENSIONS)
            return {
                'valid': False,
                'error': (
                    f"Unsupported file format '{extension}'. "
                    f"Allowed formats: {allowed_str}"
                )
            }

        return {'valid': True, 'error': None}

    except Exception as e:
        return {
            'valid': False,
            'error': f"Error checking file format: {str(e)}"
        }


def validate_file_content(file_path: Path) -> Dict[str, Any]:
    """
    Validate file is not empty.

    Args:
        file_path: Path to file

    Returns:
        Dict with 'valid': bool and 'error': Optional[str]

    Example:
        >>> result = validate_file_content(Path("empty.xlsx"))
        >>> if not result['valid']:
        >>>     print(result['error'])  # "File is empty (0 bytes)"
    """
    try:
        if not file_path.exists():
            return {
                'valid': False,
                'error': f"File does not exist: {file_path}"
            }

        file_size = file_path.stat().st_size

        if file_size == 0:
            return {
                'valid': False,
                'error': "File is empty (0 bytes)"
            }

        return {'valid': True, 'error': None}

    except Exception as e:
        return {
            'valid': False,
            'error': f"Error checking file content: {str(e)}"
        }


def validate_dataframe_structure(
    df: pd.DataFrame,
    min_responses: int = MIN_RESPONSES_DEFAULT,
    min_questions: int = MIN_QUESTIONS_DEFAULT
) -> Dict[str, Any]:
    """
    Validate DataFrame has minimum rows and columns.

    Args:
        df: pandas DataFrame
        min_responses: Minimum number of rows required
        min_questions: Minimum number of columns required

    Returns:
        Dict with 'valid': bool, 'error': Optional[str], 'warnings': List[str]

    Example:
        >>> df = pd.read_excel("feedback.xlsx")
        >>> result = validate_dataframe_structure(df, min_responses=5)
        >>> if not result['valid']:
        >>>     print(result['error'])
        >>> for warning in result['warnings']:
        >>>     print(f"Warning: {warning}")
    """
    warnings = []

    try:
        # Check if DataFrame is empty
        if df.empty:
            return {
                'valid': False,
                'error': "File contains no data",
                'warnings': warnings
            }

        # Check minimum rows (responses)
        num_responses = len(df)
        if num_responses < min_responses:
            return {
                'valid': False,
                'error': (
                    f"Insufficient responses: found {num_responses}, "
                    f"minimum required is {min_responses}"
                ),
                'warnings': warnings
            }

        # Check minimum columns (questions)
        num_questions = len(df.columns)
        if num_questions < min_questions:
            return {
                'valid': False,
                'error': (
                    f"Insufficient questions: found {num_questions}, "
                    f"minimum required is {min_questions}"
                ),
                'warnings': warnings
            }

        # Warning for small datasets
        if num_responses < 10:
            warnings.append(
                f"Small dataset: only {num_responses} responses. "
                "Results may not be statistically significant."
            )

        return {
            'valid': True,
            'error': None,
            'warnings': warnings
        }

    except Exception as e:
        return {
            'valid': False,
            'error': f"Error validating DataFrame structure: {str(e)}",
            'warnings': warnings
        }


def validate_data_quality(df: pd.DataFrame, questions_metadata: list = None) -> Dict[str, Any]:
    """
    Check data quality issues (duplicates, missing values).

    Args:
        df: pandas DataFrame
        questions_metadata: Optional list of question detection results
                           (used to identify optional vs mandatory questions)

    Returns:
        Dict with 'valid': bool, 'warnings': List[str]

    Example:
        >>> df = pd.read_excel("feedback.xlsx")
        >>> result = validate_data_quality(df)
        >>> for warning in result['warnings']:
        >>>     print(f"Warning: {warning}")
    """
    warnings = []

    try:
        # Check for duplicate column names
        # Note: pandas auto-renames duplicates when reading (e.g., 'Q1', 'Q1.1', 'Q1.2')
        duplicate_cols = df.columns[df.columns.duplicated()].tolist()
        if duplicate_cols:
            warnings.append(
                f"Duplicate column names found: {', '.join(duplicate_cols)}. "
                "This may cause issues during analysis."
            )

        # Check for pandas-renamed duplicate columns (pattern: 'Name.1', 'Name.2')
        import re
        renamed_pattern = re.compile(r'^(.+)\.\d+$')
        renamed_cols = []
        for col in df.columns:
            if renamed_pattern.match(str(col)):
                renamed_cols.append(col)

        if renamed_cols:
            warnings.append(
                f"Duplicate column names detected (auto-renamed by pandas): "
                f"{', '.join(str(c) for c in renamed_cols)}. "
                "The original file likely had duplicate headers."
            )

        # Check for missing column headers (unnamed columns)
        unnamed_cols = [col for col in df.columns if str(col).startswith('Unnamed:')]
        if unnamed_cols:
            warnings.append(
                f"Found {len(unnamed_cols)} column(s) without headers. "
                "Please ensure all questions have proper names."
            )

        # Check for high percentage of missing values per column
        for col in df.columns:
            missing_count = df[col].isna().sum()
            if missing_count > 0:
                missing_percentage = (missing_count / len(df)) * 100

                # Skip warning for optional question types
                is_optional = False
                if questions_metadata:
                    col_meta = next((q for q in questions_metadata if q['column_name'] == col), None)
                    if col_meta:
                        question_type = col_meta.get('question_type', '')
                        # Text and participant_metadata questions are optional (open-ended responses)
                        if question_type in ['text', 'participant_metadata']:
                            is_optional = True

                # Only warn for mandatory questions with high missing percentage
                if not is_optional and missing_percentage > MAX_MISSING_PERCENTAGE:
                    warnings.append(
                        f"Column '{col}' has {missing_percentage:.1f}% missing values "
                        f"({missing_count}/{len(df)} responses). "
                        "Consider reviewing this question."
                    )

        # Check for completely empty columns
        empty_cols = df.columns[df.isna().all()].tolist()
        if empty_cols:
            warnings.append(
                f"Column(s) with no responses: {', '.join(empty_cols)}. "
                "These columns will be excluded from analysis."
            )

        # Always valid, but may have warnings
        return {
            'valid': True,
            'warnings': warnings
        }

    except Exception as e:
        return {
            'valid': False,
            'warnings': [f"Error checking data quality: {str(e)}"]
        }


def validate_upload(file_path: Path, questions_metadata: list = None) -> Dict[str, Any]:
    """
    Comprehensive validation for uploaded file.

    Runs all validation checks and returns combined result.

    Args:
        file_path: Path to uploaded file
        questions_metadata: Optional list of question detection results
                           (used to identify optional vs mandatory questions)

    Returns:
        Dict with 'valid': bool, 'errors': List[str], 'warnings': List[str]

    Example:
        >>> from pathlib import Path
        >>> result = validate_upload(Path("feedback.xlsx"))
        >>> if result['valid']:
        >>>     print("File passed all validations!")
        >>>     for warning in result['warnings']:
        >>>         print(f"Warning: {warning}")
        >>> else:
        >>>     print("Validation failed:")
        >>>     for error in result['errors']:
        >>>         print(f"  - {error}")
    """
    errors = []
    warnings = []

    # Phase 1: File-level validations (don't require parsing)
    size_result = validate_file_size(file_path)
    if not size_result['valid']:
        errors.append(size_result['error'])

    format_result = validate_file_format(file_path)
    if not format_result['valid']:
        errors.append(format_result['error'])

    content_result = validate_file_content(file_path)
    if not content_result['valid']:
        errors.append(content_result['error'])

    # If any file-level validation failed, return early
    if errors:
        return {
            'valid': False,
            'errors': errors,
            'warnings': warnings
        }

    # Phase 2: Data-level validations (require parsing)
    try:
        # Try to parse the file
        extension = file_path.suffix.lower()
        if extension == '.xlsx':
            df = pd.read_excel(file_path)
        elif extension == '.csv':
            df = pd.read_csv(file_path)
        else:
            # Should not reach here due to format validation
            errors.append(f"Unsupported file extension: {extension}")
            return {
                'valid': False,
                'errors': errors,
                'warnings': warnings
            }

        # Validate DataFrame structure
        structure_result = validate_dataframe_structure(df)
        if not structure_result['valid']:
            errors.append(structure_result['error'])
        warnings.extend(structure_result.get('warnings', []))

        # If structure validation failed, return early
        if not structure_result['valid']:
            return {
                'valid': False,
                'errors': errors,
                'warnings': warnings
            }

        # Validate data quality (pass metadata to filter optional questions)
        quality_result = validate_data_quality(df, questions_metadata)
        warnings.extend(quality_result.get('warnings', []))

    except pd.errors.EmptyDataError:
        errors.append("File is empty or contains no parseable data")
    except pd.errors.ParserError as e:
        errors.append(f"Error parsing file: {str(e)}")
    except Exception as e:
        errors.append(f"Unexpected error during validation: {str(e)}")

    # Final result
    return {
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings
    }
