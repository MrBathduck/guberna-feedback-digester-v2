"""
Manual test script for string formatting utilities.

Run this script to see the formatter functions in action.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.formatters import (
    slugify,
    truncate,
    format_excel_sheet_name,
    clean_display_name,
)


def demo_slugify():
    """Demonstrate slugify function."""
    print("\n=== SLUGIFY DEMO ===")

    examples = [
        "Hello World!",
        "Café René",
        "Test Question: How satisfied are you?",
        "Speaker Name & Company",
        "Very Long Question Text That Needs To Be Shortened",
    ]

    for text in examples:
        slug = slugify(text)
        slug_short = slugify(text, max_length=20)
        print(f"Original: {text}")
        print(f"  Slug: {slug}")
        print(f"  Slug (max 20): {slug_short}")
        print()


def demo_truncate():
    """Demonstrate truncate function."""
    print("\n=== TRUNCATE DEMO ===")

    text = "This is a very long question text that needs to be truncated for display"

    print(f"Original: {text}")
    print(f"  Truncate to 30 (word boundary): {truncate(text, 30)}")
    print(f"  Truncate to 30 (no boundary): {truncate(text, 30, word_boundary=False)}")
    print(f"  Truncate to 20 (custom suffix): {truncate(text, 20, suffix=' ...')}")
    print()


def demo_excel_sheet_name():
    """Demonstrate format_excel_sheet_name function."""
    print("\n=== EXCEL SHEET NAME DEMO ===")

    examples = [
        "Question: How satisfied are you?",
        "Speaker: John Doe (Company X)",
        "Very Long Question Text That Exceeds The 31 Character Limit For Excel",
        "Array[0] / Path\\to\\file",
    ]

    for text in examples:
        formatted = format_excel_sheet_name(text)
        print(f"Original ({len(text)} chars): {text}")
        print(f"  Formatted ({len(formatted)} chars): {formatted}")
        print()

    # Demonstrate unique names
    print("Making unique names:")
    existing = ["Summary", "Summary (2)", "Summary (3)"]
    unique = format_excel_sheet_name("Summary", make_unique=True, existing_names=existing)
    print(f"  Existing: {existing}")
    print(f"  New unique name: {unique}")
    print()


def demo_clean_display_name():
    """Demonstrate clean_display_name function."""
    print("\n=== CLEAN DISPLAY NAME DEMO ===")

    examples = [
        "Hello   World",
        "Question\nwith\nline\nbreaks",
        "  Leading and trailing spaces  ",
        "Mixed\t\ttabs\nand   spaces",
    ]

    for text in examples:
        cleaned = clean_display_name(text)
        print(f"Original: {repr(text)}")
        print(f"  Cleaned: {repr(cleaned)}")
        print()


if __name__ == "__main__":
    print("=" * 60)
    print("STRING FORMATTING UTILITIES - MANUAL DEMO")
    print("=" * 60)

    demo_slugify()
    demo_truncate()
    demo_excel_sheet_name()
    demo_clean_display_name()

    print("=" * 60)
    print("DEMO COMPLETE")
    print("=" * 60)
