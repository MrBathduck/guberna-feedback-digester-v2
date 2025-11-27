"""
Example Usage: Input Validators

Demonstrates how to use the validators module in a Streamlit application.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.validators import validate_upload


def example_streamlit_integration(uploaded_file_path: Path):
    """
    Example integration with Streamlit Upload page.

    Args:
        uploaded_file_path: Path to the uploaded file

    Returns:
        bool: True if validation passed, False otherwise
    """
    # Validate the uploaded file
    result = validate_upload(uploaded_file_path)

    # Check if validation passed
    if result['valid']:
        print("File validation successful!")

        # Display any warnings to the user
        if result['warnings']:
            print("\nWarnings:")
            for warning in result['warnings']:
                print(f"  - {warning}")

        return True

    else:
        # Display errors to the user
        print("File validation failed!")
        print("\nErrors:")
        for error in result['errors']:
            print(f"  - {error}")

        return False


def example_custom_validation(file_path: Path):
    """
    Example with custom validation parameters.

    Args:
        file_path: Path to the file to validate

    Returns:
        bool: True if validation passed, False otherwise
    """
    from src.utils.validators import (
        validate_file_size,
        validate_file_format,
        validate_dataframe_structure
    )
    import pandas as pd

    # Step 1: Validate file size (custom limit)
    size_result = validate_file_size(file_path, max_size_mb=50)
    if not size_result['valid']:
        print(f"Size check failed: {size_result['error']}")
        return False

    # Step 2: Validate file format
    format_result = validate_file_format(file_path)
    if not format_result['valid']:
        print(f"Format check failed: {format_result['error']}")
        return False

    # Step 3: Parse the file
    try:
        if file_path.suffix.lower() == '.xlsx':
            df = pd.read_excel(file_path)
        else:
            df = pd.read_csv(file_path)
    except Exception as e:
        print(f"Parse error: {e}")
        return False

    # Step 4: Validate DataFrame structure (custom requirements)
    structure_result = validate_dataframe_structure(
        df,
        min_responses=5,  # Require at least 5 responses
        min_questions=3   # Require at least 3 questions
    )

    if not structure_result['valid']:
        print(f"Structure check failed: {structure_result['error']}")
        return False

    print("Custom validation successful!")
    return True


def main():
    """Demonstrate validator usage."""
    print("=" * 60)
    print("VALIDATOR USAGE EXAMPLES")
    print("=" * 60)

    # Example 1: Simple validation
    print("\nExample 1: Simple Validation")
    print("-" * 60)
    fixtures_dir = project_root / "tests" / "fixtures"
    excel_files = list(fixtures_dir.glob("*.xlsx"))

    if excel_files:
        print(f"Validating: {excel_files[0].name}")
        result = example_streamlit_integration(excel_files[0])
        print(f"Result: {'PASSED' if result else 'FAILED'}")
    else:
        print("No fixture files found")

    # Example 2: Custom validation
    print("\n\nExample 2: Custom Validation Parameters")
    print("-" * 60)
    if excel_files:
        print(f"Validating: {excel_files[0].name}")
        result = example_custom_validation(excel_files[0])
        print(f"Result: {'PASSED' if result else 'FAILED'}")

    print("\n" + "=" * 60)


if __name__ == '__main__':
    main()
