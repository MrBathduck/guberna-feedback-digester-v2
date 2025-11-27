"""
Unit tests for string formatting utilities.

Tests slugify, truncate, format_excel_sheet_name, and clean_display_name functions.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import pytest
from src.utils.formatters import (
    slugify,
    truncate,
    format_excel_sheet_name,
    clean_display_name,
)


class TestSlugify:
    """Tests for slugify function."""

    def test_basic_slugify(self):
        """Test basic slugification."""
        assert slugify("Hello World") == "hello-world"
        assert slugify("Test String") == "test-string"

    def test_lowercase_conversion(self):
        """Test conversion to lowercase."""
        assert slugify("UPPERCASE") == "uppercase"
        assert slugify("MixedCase") == "mixedcase"

    def test_special_characters_removed(self):
        """Test removal of special characters."""
        assert slugify("Hello! World?") == "hello-world"
        assert slugify("Foo & Bar") == "foo-bar"
        assert slugify("Test@Email.com") == "testemailcom"
        assert slugify("Price: $100") == "price-100"

    def test_accented_characters(self):
        """Test handling of accented characters."""
        assert slugify("Café René") == "cafe-rene"
        assert slugify("naïve") == "naive"
        assert slugify("Zürich") == "zurich"
        assert slugify("São Paulo") == "sao-paulo"

    def test_multiple_spaces_collapsed(self):
        """Test collapsing multiple spaces to single hyphen."""
        assert slugify("Hello   World") == "hello-world"
        assert slugify("Too    Many     Spaces") == "too-many-spaces"

    def test_multiple_hyphens_collapsed(self):
        """Test collapsing multiple hyphens to single hyphen."""
        assert slugify("Hello---World") == "hello-world"
        assert slugify("Test--String") == "test-string"

    def test_leading_trailing_hyphens_removed(self):
        """Test trimming leading/trailing hyphens."""
        assert slugify("-Hello-") == "hello"
        assert slugify("--Test--") == "test"
        assert slugify("---Multiple---") == "multiple"

    def test_underscores_replaced(self):
        """Test underscores replaced with hyphens."""
        assert slugify("hello_world") == "hello-world"
        assert slugify("test_string_here") == "test-string-here"

    def test_max_length(self):
        """Test maximum length parameter."""
        assert slugify("Hello World", max_length=5) == "hello"
        assert slugify("Foo & Bar", max_length=5) == "foo-b"
        assert slugify("Very Long String Here", max_length=10) == "very-long"

    def test_max_length_trims_trailing_hyphen(self):
        """Test that max_length doesn't leave trailing hyphen."""
        # "hello-world" truncated at 6 would be "hello-", should become "hello"
        assert slugify("hello-world", max_length=6) == "hello"

    def test_empty_string(self):
        """Test empty string input."""
        assert slugify("") == ""
        assert slugify("   ") == ""

    def test_only_special_characters(self):
        """Test string with only special characters."""
        assert slugify("!!!") == ""
        assert slugify("@#$%") == ""

    def test_numbers_preserved(self):
        """Test that numbers are preserved."""
        assert slugify("Test 123") == "test-123"
        assert slugify("2024 Report") == "2024-report"


class TestTruncate:
    """Tests for truncate function."""

    def test_no_truncation_needed(self):
        """Test string shorter than max_length."""
        assert truncate("Short", 10) == "Short"
        assert truncate("Test", 20) == "Test"

    def test_basic_truncation_with_word_boundary(self):
        """Test basic truncation at word boundary."""
        assert truncate("The quick brown fox", 10) == "The..."
        assert truncate("Hello World Test", 15) == "Hello World..."

    def test_truncation_without_word_boundary(self):
        """Test truncation without word boundary."""
        assert truncate("The quick brown fox", 10, word_boundary=False) == "The qui..."
        assert truncate("Hello World", 8, word_boundary=False) == "Hello..."

    def test_custom_suffix(self):
        """Test custom suffix parameter."""
        # With word_boundary=True (default), finds last space in available length
        # "The quick brown fox", max=10, suffix=">>" (2 chars)
        # Available=8, "The quic" -> last space at 3 -> "The>>"
        assert truncate("The quick brown fox", 10, suffix=">>") == "The>>"
        # Without word boundary, just truncates to available length
        # max=10, suffix=">>" (2 chars), available=8, so "The quic>>"
        assert truncate("The quick brown fox", 10, suffix=">>", word_boundary=False) == "The quic>>"

    def test_word_boundary_finds_last_space(self):
        """Test that word boundary finds the last space."""
        # "The quick brown" (15 chars), truncate to 12 -> "The quick..."
        assert truncate("The quick brown", 12) == "The..."

    def test_no_space_in_truncated_part(self):
        """Test when no space exists in truncated part."""
        # No space in available length (7 chars), last_space will be -1 or 0
        # So it just adds suffix to whatever fits
        # "Verylongword here", max=10, suffix="..." (3 chars), available=7
        # "Verylon" has no space, so last_space <= 0, returns just suffix
        # Actually, rfind returns -1 if not found, which is <= 0, so returns "Verylon..."
        assert truncate("Verylongword here", 10) == "Verylon..."

    def test_max_length_too_short_for_suffix(self):
        """Test when max_length is less than or equal to suffix length."""
        assert truncate("Hello World", 3) == "Hel"
        assert truncate("Hello World", 2) == "He"
        assert truncate("Hello World", 1) == "H"

    def test_exact_length_match(self):
        """Test when text is exactly max_length."""
        assert truncate("Hello", 5) == "Hello"
        assert truncate("Test", 4) == "Test"

    def test_empty_string(self):
        """Test empty string input."""
        assert truncate("", 10) == ""

    def test_preserves_words_when_possible(self):
        """Test that whole words are preserved when possible."""
        text = "This is a test sentence"
        result = truncate(text, 15, word_boundary=True)
        # Should be "This is a..." (11 chars)
        assert result == "This is a..."
        assert len(result) <= 15

    def test_single_word_longer_than_max(self):
        """Test single word longer than max_length."""
        result = truncate("Supercalifragilisticexpialidocious", 10)
        # No space to break at, so should truncate with suffix
        assert len(result) <= 10
        assert result.endswith("...")


class TestFormatExcelSheetName:
    """Tests for format_excel_sheet_name function."""

    def test_basic_formatting(self):
        """Test basic sheet name formatting."""
        assert format_excel_sheet_name("Test Sheet") == "Test Sheet"
        assert format_excel_sheet_name("Report 2024") == "Report 2024"

    def test_removes_invalid_characters(self):
        """Test removal of invalid Excel characters."""
        assert format_excel_sheet_name("Report: 2024") == "Report 2024"
        assert format_excel_sheet_name("Path\\to\\file") == "Path to file"
        assert format_excel_sheet_name("Question?") == "Question"
        assert format_excel_sheet_name("Array[0]") == "Array 0"
        # Invalid chars are replaced with space, then cleaned
        assert format_excel_sheet_name("Wild*card") == "Wild card"
        assert format_excel_sheet_name("File/Name") == "File Name"

    def test_truncates_to_31_characters(self):
        """Test truncation to 31 character limit."""
        long_name = "Very Long Question Text That Exceeds The Excel Limit"
        result = format_excel_sheet_name(long_name)
        assert len(result) <= 31
        # Exact truncation at 31 chars, then right-strip whitespace
        # "Very Long Question Text That Exceeds The Excel Limit"[:31] =
        # "Very Long Question Text That Ex"
        assert result == "Very Long Question Text That Ex"

    def test_respects_custom_max_length(self):
        """Test custom max_length parameter."""
        result = format_excel_sheet_name("Test Sheet Name", max_length=10)
        assert len(result) <= 10
        assert result == "Test Sheet"

    def test_cleans_whitespace(self):
        """Test whitespace cleaning."""
        assert format_excel_sheet_name("  Test  Sheet  ") == "Test Sheet"
        assert format_excel_sheet_name("Multiple   Spaces") == "Multiple Spaces"
        assert format_excel_sheet_name("Line\nBreak") == "Line Break"

    def test_make_unique_with_existing_names(self):
        """Test making unique names when duplicates exist."""
        existing = ["Test"]
        result = format_excel_sheet_name("Test", make_unique=True, existing_names=existing)
        assert result == "Test (2)"

    def test_make_unique_increments_counter(self):
        """Test that unique counter increments correctly."""
        existing = ["Test", "Test (2)", "Test (3)"]
        result = format_excel_sheet_name("Test", make_unique=True, existing_names=existing)
        assert result == "Test (4)"

    def test_make_unique_truncates_for_suffix(self):
        """Test that original name is truncated to fit suffix."""
        # 31 char limit, suffix " (2)" is 4 chars, so name should be max 27 chars
        long_name = "Very Long Question Text That Is"  # 31 chars
        existing = [long_name]
        result = format_excel_sheet_name(
            long_name,
            make_unique=True,
            existing_names=existing
        )
        assert len(result) <= 31
        assert result.endswith("(2)")
        # Should be "Very Long Question Text (2)"

    def test_make_unique_without_existing_names(self):
        """Test make_unique when name doesn't exist yet."""
        result = format_excel_sheet_name("Test", make_unique=True, existing_names=[])
        assert result == "Test"

    def test_empty_string(self):
        """Test empty string input."""
        assert format_excel_sheet_name("") == ""

    def test_only_invalid_characters(self):
        """Test string with only invalid characters."""
        result = format_excel_sheet_name(":::\\\\//??**[]")
        # Should become empty after removing invalid chars and cleaning
        assert result == ""

    def test_preserves_valid_special_chars(self):
        """Test that valid special characters are preserved."""
        assert format_excel_sheet_name("Test (Group A)") == "Test (Group A)"
        assert format_excel_sheet_name("Score: 95%") == "Score 95%"


class TestCleanDisplayName:
    """Tests for clean_display_name function."""

    def test_basic_cleaning(self):
        """Test basic display name cleaning."""
        assert clean_display_name("Hello World") == "Hello World"
        assert clean_display_name("Test String") == "Test String"

    def test_removes_line_breaks(self):
        """Test removal of line breaks."""
        assert clean_display_name("Hello\nWorld") == "Hello World"
        assert clean_display_name("Line1\r\nLine2") == "Line1 Line2"
        assert clean_display_name("Test\r\nMultiple\r\nLines") == "Test Multiple Lines"

    def test_removes_tabs(self):
        """Test removal of tabs."""
        assert clean_display_name("Hello\tWorld") == "Hello World"
        assert clean_display_name("Test\t\tString") == "Test String"

    def test_collapses_multiple_spaces(self):
        """Test collapsing multiple spaces to single space."""
        assert clean_display_name("Hello   World") == "Hello World"
        assert clean_display_name("Too    Many     Spaces") == "Too Many Spaces"

    def test_trims_whitespace(self):
        """Test trimming leading/trailing whitespace."""
        assert clean_display_name("  Hello World  ") == "Hello World"
        assert clean_display_name("\t\tTest\t\t") == "Test"
        assert clean_display_name("\n\nMultiple\n\n") == "Multiple"

    def test_complex_whitespace_combination(self):
        """Test complex combinations of whitespace."""
        assert clean_display_name("  Hello   World\n  Test  ") == "Hello World Test"
        assert clean_display_name("\t\nMixed\r\n  Whitespace\t\t") == "Mixed Whitespace"

    def test_empty_string(self):
        """Test empty string input."""
        assert clean_display_name("") == ""

    def test_only_whitespace(self):
        """Test string with only whitespace."""
        assert clean_display_name("   ") == ""
        assert clean_display_name("\n\n\n") == ""
        assert clean_display_name("\t\t\t") == ""

    def test_preserves_single_spaces(self):
        """Test that single spaces between words are preserved."""
        assert clean_display_name("This is a test") == "This is a test"

    def test_unicode_preservation(self):
        """Test that unicode characters are preserved."""
        assert clean_display_name("Café René") == "Café René"
        assert clean_display_name("Test 日本語 String") == "Test 日本語 String"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
