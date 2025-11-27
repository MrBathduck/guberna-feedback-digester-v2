"""
Integration Tests for Validators with Real Files

Tests validators using actual Microsoft Forms export files from the fixtures directory.
"""

import sys
from pathlib import Path
import pytest

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.validators import validate_upload


# Test with real fixtures
FIXTURES_DIR = project_root / "tests" / "fixtures"


def test_validate_upload_with_real_excel_file():
    """Test comprehensive validation with a real Microsoft Forms Excel export."""
    # Look for any .xlsx file in fixtures
    excel_files = list(FIXTURES_DIR.glob("*.xlsx"))

    if not excel_files:
        pytest.skip("No Excel fixtures found for testing")

    # Test with first available file
    file_path = excel_files[0]
    result = validate_upload(file_path)

    # Should be valid
    assert result['valid'] is True
    assert isinstance(result['errors'], list)
    assert isinstance(result['warnings'], list)
    assert len(result['errors']) == 0


def test_validate_upload_with_all_fixtures():
    """Test validation with all fixture files to ensure robustness."""
    # Get all Excel and CSV files
    all_files = list(FIXTURES_DIR.glob("*.xlsx")) + list(FIXTURES_DIR.glob("*.csv"))

    if not all_files:
        pytest.skip("No fixture files found for testing")

    results = {}
    for file_path in all_files:
        result = validate_upload(file_path)
        results[file_path.name] = result

        # All fixture files should be valid
        if not result['valid']:
            print(f"\nFile: {file_path.name}")
            print(f"Errors: {result['errors']}")
            print(f"Warnings: {result['warnings']}")

        assert result['valid'] is True, \
            f"Fixture file {file_path.name} failed validation: {result['errors']}"

    # Print summary
    print(f"\nValidated {len(results)} fixture files successfully")
    for name, result in results.items():
        if result['warnings']:
            print(f"\n{name}: {len(result['warnings'])} warning(s)")
            for warning in result['warnings']:
                print(f"  - {warning}")


if __name__ == '__main__':
    pytest.main([__file__, '-v', '-s'])
