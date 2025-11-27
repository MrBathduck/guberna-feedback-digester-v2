"""
Unit tests for speaker_parser.py

Tests speaker name extraction from question text with various formats.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.parsers.speaker_parser import parse_speaker_names, _split_speakers


class TestParseSpeakerNames:
    """Test suite for parse_speaker_names function."""

    def test_single_speaker_ampersand(self):
        """Test extraction of single speaker."""
        result = parse_speaker_names("Praktijkgetuigenis auditcomité (Philip Maeyaert)")

        assert result['session_title'] == "Praktijkgetuigenis auditcomité"
        assert result['speakers'] == ["Philip Maeyaert"]
        assert result['has_speakers'] is True
        assert result['original_text'] == "Praktijkgetuigenis auditcomité (Philip Maeyaert)"

    def test_multiple_speakers_ampersand(self):
        """Test extraction of multiple speakers with & delimiter."""
        result = parse_speaker_names("Sustainability Reporting (Francis Boels & Sofie Boddez)")

        assert result['session_title'] == "Sustainability Reporting"
        assert result['speakers'] == ["Francis Boels", "Sofie Boddez"]
        assert result['has_speakers'] is True
        assert result['original_text'] == "Sustainability Reporting (Francis Boels & Sofie Boddez)"

    def test_multiple_speakers_comma(self):
        """Test extraction of multiple speakers with comma delimiter."""
        result = parse_speaker_names("Board Dynamics (John Doe, Jane Smith, Bob Johnson)")

        assert result['session_title'] == "Board Dynamics"
        assert result['speakers'] == ["John Doe", "Jane Smith", "Bob Johnson"]
        assert result['has_speakers'] is True

    def test_multiple_speakers_en(self):
        """Test extraction of multiple speakers with 'en' delimiter."""
        result = parse_speaker_names("Corporate Governance (Alice Cooper en Bob Dylan)")

        assert result['session_title'] == "Corporate Governance"
        assert result['speakers'] == ["Alice Cooper", "Bob Dylan"]
        assert result['has_speakers'] is True

    def test_multiple_speakers_and(self):
        """Test extraction of multiple speakers with 'and' delimiter."""
        result = parse_speaker_names("Risk Management (Charlie Brown and Lucy van Pelt)")

        assert result['session_title'] == "Risk Management"
        assert result['speakers'] == ["Charlie Brown", "Lucy van Pelt"]
        assert result['has_speakers'] is True

    def test_multiple_speakers_mixed_delimiters(self):
        """Test extraction with mixed delimiters (comma, en, and)."""
        result = parse_speaker_names("Board Dynamics (John Doe, Jane Smith en Bob Johnson)")

        assert result['session_title'] == "Board Dynamics"
        assert result['speakers'] == ["John Doe", "Jane Smith", "Bob Johnson"]
        assert result['has_speakers'] is True

    def test_no_parentheses(self):
        """Test question with no parentheses (no speakers)."""
        result = parse_speaker_names("De kwaliteit van het debat")

        assert result['session_title'] == "De kwaliteit van het debat"
        assert result['speakers'] == []
        assert result['has_speakers'] is False
        assert result['original_text'] == "De kwaliteit van het debat"

    def test_empty_parentheses(self):
        """Test question with empty parentheses."""
        result = parse_speaker_names("Session Title ()")

        assert result['session_title'] == "Session Title"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_whitespace_only_parentheses(self):
        """Test question with whitespace-only parentheses."""
        result = parse_speaker_names("Session Title (   )")

        assert result['session_title'] == "Session Title"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_whitespace_handling(self):
        """Test that whitespace is stripped from session and speakers."""
        result = parse_speaker_names("  Session Title  ( Speaker One  &  Speaker Two  )  ")

        assert result['session_title'] == "Session Title"
        assert result['speakers'] == ["Speaker One", "Speaker Two"]
        assert result['has_speakers'] is True

    def test_case_insensitive_delimiters(self):
        """Test case-insensitive delimiter matching."""
        # Test uppercase "EN"
        result1 = parse_speaker_names("Session (Speaker One EN Speaker Two)")
        assert result1['speakers'] == ["Speaker One", "Speaker Two"]

        # Test uppercase "AND"
        result2 = parse_speaker_names("Session (Speaker One AND Speaker Two)")
        assert result2['speakers'] == ["Speaker One", "Speaker Two"]

        # Test mixed case
        result3 = parse_speaker_names("Session (Speaker One En Speaker Two)")
        assert result3['speakers'] == ["Speaker One", "Speaker Two"]

    def test_none_input(self):
        """Test handling of None input."""
        result = parse_speaker_names(None)

        assert result['session_title'] == ''
        assert result['speakers'] == []
        assert result['has_speakers'] is False
        assert result['original_text'] == ''

    def test_empty_string_input(self):
        """Test handling of empty string input."""
        result = parse_speaker_names("")

        assert result['session_title'] == ''
        assert result['speakers'] == []
        assert result['has_speakers'] is False
        assert result['original_text'] == ''

    def test_nested_parentheses(self):
        """Test handling of nested parentheses (no match - treats as session title)."""
        result = parse_speaker_names("Session (Speaker (PhD) & Another)")

        # The regex pattern [^)]* means no closing parentheses inside
        # So nested parentheses don't match - entire text becomes session title
        assert result['session_title'] == "Session (Speaker (PhD) & Another)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_special_characters_in_names(self):
        """Test speaker names with special characters."""
        result = parse_speaker_names("Session (Jean-Pierre O'Connor & María José)")

        assert result['speakers'] == ["Jean-Pierre O'Connor", "María José"]
        assert result['has_speakers'] is True

    def test_long_session_title(self):
        """Test with long session title."""
        long_title = "Very Long Session Title About Corporate Governance Best Practices"
        result = parse_speaker_names(f"{long_title} (Speaker Name)")

        assert result['session_title'] == long_title
        assert result['speakers'] == ["Speaker Name"]

    def test_multiple_ampersands(self):
        """Test multiple speakers with multiple & delimiters."""
        result = parse_speaker_names("Session (A & B & C & D)")

        assert result['speakers'] == ["A", "B", "C", "D"]
        assert len(result['speakers']) == 4


class TestKeywordPatterns:
    """Test suite for keyword-based speaker detection (by/door/par)."""

    def test_by_keyword_single_speaker(self):
        """Test 'by' keyword with single speaker."""
        result = parse_speaker_names("Hands-on GenAI Experience by Anneleen Van de Meulebroucke")

        assert result['session_title'] == "Hands-on GenAI Experience"
        assert result['speakers'] == ["Anneleen Van de Meulebroucke"]
        assert result['has_speakers'] is True
        assert result['original_text'] == "Hands-on GenAI Experience by Anneleen Van de Meulebroucke"

    def test_by_keyword_multiple_speakers(self):
        """Test 'by' keyword with multiple speakers."""
        result = parse_speaker_names("Sustainability by Francis Boels & Sofie Boddez")

        assert result['session_title'] == "Sustainability"
        assert result['speakers'] == ["Francis Boels", "Sofie Boddez"]
        assert result['has_speakers'] is True

    def test_door_keyword_single_speaker(self):
        """Test 'door' keyword (Dutch) with single speaker."""
        result = parse_speaker_names("Governance sessie door Jan Janssen")

        assert result['session_title'] == "Governance sessie"
        assert result['speakers'] == ["Jan Janssen"]
        assert result['has_speakers'] is True

    def test_door_keyword_multiple_speakers(self):
        """Test 'door' keyword with multiple speakers."""
        result = parse_speaker_names("Workshop door Alice & Bob")

        assert result['session_title'] == "Workshop"
        assert result['speakers'] == ["Alice", "Bob"]
        assert result['has_speakers'] is True

    def test_par_keyword_single_speaker(self):
        """Test 'par' keyword (French) with single speaker."""
        result = parse_speaker_names("Présentation par Marie Dupont")

        assert result['session_title'] == "Présentation"
        assert result['speakers'] == ["Marie Dupont"]
        assert result['has_speakers'] is True

    def test_par_keyword_multiple_speakers(self):
        """Test 'par' keyword with multiple speakers."""
        result = parse_speaker_names("Conférence par Jean & Pierre")

        assert result['session_title'] == "Conférence"
        assert result['speakers'] == ["Jean", "Pierre"]
        assert result['has_speakers'] is True

    def test_keyword_case_insensitive(self):
        """Test case-insensitive keyword matching."""
        # Uppercase BY
        result1 = parse_speaker_names("Session BY John Doe")
        assert result1['session_title'] == "Session"
        assert result1['speakers'] == ["John Doe"]

        # Mixed case Door
        result2 = parse_speaker_names("Workshop Door Jane Smith")
        assert result2['session_title'] == "Workshop"
        assert result2['speakers'] == ["Jane Smith"]

        # Mixed case Par
        result3 = parse_speaker_names("Présentation Par Bob")
        assert result3['session_title'] == "Présentation"
        assert result3['speakers'] == ["Bob"]

    def test_keyword_with_comma_delimiter(self):
        """Test keyword pattern with comma-separated speakers."""
        result = parse_speaker_names("Board Dynamics by John Doe, Jane Smith, Bob Johnson")

        assert result['session_title'] == "Board Dynamics"
        assert result['speakers'] == ["John Doe", "Jane Smith", "Bob Johnson"]
        assert result['has_speakers'] is True

    def test_keyword_with_en_delimiter(self):
        """Test keyword pattern with 'en' delimiter."""
        result = parse_speaker_names("Corporate Governance door Alice en Bob")

        assert result['session_title'] == "Corporate Governance"
        assert result['speakers'] == ["Alice", "Bob"]
        assert result['has_speakers'] is True

    def test_keyword_with_and_delimiter(self):
        """Test keyword pattern with 'and' delimiter."""
        result = parse_speaker_names("Risk Management by Charlie and Lucy")

        assert result['session_title'] == "Risk Management"
        assert result['speakers'] == ["Charlie", "Lucy"]
        assert result['has_speakers'] is True

    def test_keyword_whitespace_handling(self):
        """Test keyword pattern with extra whitespace."""
        result = parse_speaker_names("  Session  by  Speaker Name  ")

        assert result['session_title'] == "Session"
        assert result['speakers'] == ["Speaker Name"]
        assert result['has_speakers'] is True


class TestFormAnnotationExclusion:
    """Test suite for form annotation exclusion."""

    def test_exclude_optional_english(self):
        """Test exclusion of (optional) annotation."""
        result = parse_speaker_names("Question Text (optional)")

        assert result['session_title'] == "Question Text (optional)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_exclude_required_english(self):
        """Test exclusion of (required) annotation."""
        result = parse_speaker_names("Question Text (required)")

        assert result['session_title'] == "Question Text (required)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_exclude_optioneel_dutch(self):
        """Test exclusion of (optioneel) annotation."""
        result = parse_speaker_names("Vraag Tekst (optioneel)")

        assert result['session_title'] == "Vraag Tekst (optioneel)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_exclude_verplicht_dutch(self):
        """Test exclusion of (verplicht) annotation."""
        result = parse_speaker_names("Vraag Tekst (verplicht)")

        assert result['session_title'] == "Vraag Tekst (verplicht)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_exclude_optionnel_french(self):
        """Test exclusion of (optionnel) annotation."""
        result = parse_speaker_names("Texte de question (optionnel)")

        assert result['session_title'] == "Texte de question (optionnel)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_exclude_facultatif_french(self):
        """Test exclusion of (facultatif) annotation."""
        result = parse_speaker_names("Texte de question (facultatif)")

        assert result['session_title'] == "Texte de question (facultatif)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_exclude_obligatoire_french(self):
        """Test exclusion of (obligatoire) annotation."""
        result = parse_speaker_names("Texte de question (obligatoire)")

        assert result['session_title'] == "Texte de question (obligatoire)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_exclude_requis_french(self):
        """Test exclusion of (requis) annotation."""
        result = parse_speaker_names("Texte de question (requis)")

        assert result['session_title'] == "Texte de question (requis)"
        assert result['speakers'] == []
        assert result['has_speakers'] is False

    def test_annotation_case_insensitive(self):
        """Test case-insensitive annotation exclusion."""
        # Uppercase OPTIONAL
        result1 = parse_speaker_names("Question (OPTIONAL)")
        assert result1['session_title'] == "Question (OPTIONAL)"
        assert result1['has_speakers'] is False

        # Mixed case Required
        result2 = parse_speaker_names("Question (Required)")
        assert result2['session_title'] == "Question (Required)"
        assert result2['has_speakers'] is False

        # Mixed case Optioneel
        result3 = parse_speaker_names("Vraag (Optioneel)")
        assert result3['session_title'] == "Vraag (Optioneel)"
        assert result3['has_speakers'] is False


class TestSplitSpeakers:
    """Test suite for _split_speakers helper function."""

    def test_split_by_ampersand(self):
        """Test splitting by ampersand."""
        speakers = _split_speakers("Francis Boels & Sofie Boddez")
        assert speakers == ["Francis Boels", "Sofie Boddez"]

    def test_split_by_comma(self):
        """Test splitting by comma."""
        speakers = _split_speakers("John Doe, Jane Smith, Bob Johnson")
        assert speakers == ["John Doe", "Jane Smith", "Bob Johnson"]

    def test_split_by_en(self):
        """Test splitting by 'en'."""
        speakers = _split_speakers("Alice Cooper en Bob Dylan")
        assert speakers == ["Alice Cooper", "Bob Dylan"]

    def test_split_by_and(self):
        """Test splitting by 'and'."""
        speakers = _split_speakers("Charlie Brown and Lucy van Pelt")
        assert speakers == ["Charlie Brown", "Lucy van Pelt"]

    def test_split_mixed_delimiters(self):
        """Test splitting by mixed delimiters."""
        speakers = _split_speakers("A, B en C & D and E")
        assert speakers == ["A", "B", "C", "D", "E"]

    def test_case_insensitive(self):
        """Test case-insensitive delimiter matching."""
        speakers1 = _split_speakers("A EN B")
        assert speakers1 == ["A", "B"]

        speakers2 = _split_speakers("A AND B")
        assert speakers2 == ["A", "B"]

        speakers3 = _split_speakers("A En B")
        assert speakers3 == ["A", "B"]

    def test_whitespace_stripping(self):
        """Test whitespace is stripped from each speaker."""
        speakers = _split_speakers("  A  &  B  ,  C  ")
        assert speakers == ["A", "B", "C"]

    def test_empty_string(self):
        """Test empty string returns empty list."""
        speakers = _split_speakers("")
        assert speakers == []

    def test_single_speaker(self):
        """Test single speaker (no delimiters)."""
        speakers = _split_speakers("Single Speaker")
        assert speakers == ["Single Speaker"]


if __name__ == "__main__":
    # Run tests manually
    import pytest
    pytest.main([__file__, "-v"])
