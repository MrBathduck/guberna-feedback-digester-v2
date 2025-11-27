"""
Excel/CSV Parser for Microsoft Forms Exports

Parses uploaded Excel or CSV files containing Microsoft Forms survey responses.
Returns structured data including the DataFrame and metadata.

This module handles both .xlsx and .csv file formats, with comprehensive error
handling for common issues like empty files, invalid formats, and missing files.
"""

import pandas as pd
from pathlib import Path
from typing import Dict, Any, Union


def parse_excel_file(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Parse Microsoft Forms Excel or CSV export file.

    This function reads Excel (.xlsx) or CSV (.csv) files exported from
    Microsoft Forms and extracts the survey responses along with metadata
    about the file structure.

    Args:
        file_path: Path to .xlsx or .csv file (string or Path object)

    Returns:
        Dictionary containing:
            - dataframe: pandas DataFrame with all responses (rows = responses,
                        columns = questions)
            - column_names: List of question column headers (strings)
            - total_responses: Number of response rows (int)
            - total_questions: Number of question columns (int)

    Raises:
        FileNotFoundError: If the specified file doesn't exist
        ValueError: If file format is invalid, unsupported, or file is empty
        Exception: For other unexpected parsing errors (with descriptive message)

    Example:
        >>> result = parse_excel_file("feedback.xlsx")
        >>> print(f"Found {result['total_responses']} responses")
        >>> print(f"Questions: {result['column_names']}")
        >>> df = result['dataframe']
    """
    # Convert to Path object for consistent handling
    file_path = Path(file_path)

    # Check if file exists
    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}. "
            "Please check the file path and try again."
        )

    # Check file extension
    file_extension = file_path.suffix.lower()
    if file_extension not in ['.xlsx', '.csv']:
        raise ValueError(
            f"Unsupported file format: {file_extension}. "
            "Only .xlsx and .csv files are supported."
        )

    try:
        # Read file based on extension
        if file_extension == '.xlsx':
            df = pd.read_excel(file_path, engine='openpyxl')
        else:  # .csv
            df = pd.read_csv(file_path, encoding='utf-8-sig')

    except pd.errors.EmptyDataError:
        raise ValueError(
            "The file is empty or contains no data. "
            "Please ensure the file has at least a header row."
        )
    except pd.errors.ParserError as e:
        raise ValueError(
            f"Failed to parse file: {str(e)}. "
            "The file may be corrupted or in an invalid format."
        )
    except Exception as e:
        raise Exception(
            f"Unexpected error while reading file: {str(e)}. "
            "Please check the file format and try again."
        )

    # Validate DataFrame is not empty
    if df.empty:
        raise ValueError(
            "The file contains no data rows. "
            "Please ensure the file has at least one response row "
            "in addition to the header row."
        )

    # Check if DataFrame has only headers (no actual data)
    if len(df) == 0:
        raise ValueError(
            "The file contains only headers with no response data. "
            "Please ensure the file has at least one response row."
        )

    # Validate that there are columns
    if len(df.columns) == 0:
        raise ValueError(
            "The file contains no columns. "
            "Please ensure the file has question columns."
        )

    # Extract metadata
    column_names = df.columns.tolist()
    total_responses = len(df)
    total_questions = len(df.columns)

    # Return structured result
    return {
        'dataframe': df,
        'column_names': column_names,
        'total_responses': total_responses,
        'total_questions': total_questions
    }
