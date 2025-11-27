"""
Manual test script to verify filename parsing on all fixture files

Shows parsing results for each fixture file for manual verification.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.parsers.filename_parser import parse_filename


def test_all_fixtures():
    """Parse and display results for all fixture files"""
    fixtures_dir = project_root / "tests" / "fixtures"

    # Get all Excel files
    excel_files = sorted(fixtures_dir.glob("*.xlsx"))

    print(f"Found {len(excel_files)} fixture files\n")
    print("=" * 100)

    for filepath in excel_files:
        filename = filepath.name
        result = parse_filename(filename)

        print(f"\nFilename: {filename}")
        print(f"  Course Type:        {result['course_type']}")
        print(f"  Period:             {result['period']}")
        print(f"  Day:                {result['day']}")
        print(f"  Participant Range:  {result['participant_range']}")
        print(f"  Is Anonymous:       {result['is_anonymous']}")
        print("-" * 100)

    print("\n" + "=" * 100)
    print(f"Successfully parsed all {len(excel_files)} files!")


if __name__ == "__main__":
    test_all_fixtures()
