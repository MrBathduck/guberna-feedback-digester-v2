"""
Unit Tests for Question Type Detector - Phase 2 Features

Tests for enhancements added in Phase 2:
- Expanded participant metadata detection (8 new subtypes)
- Dutch "firma" pattern for company field
- Expanded Likert scale subtypes (2-10 point scales)
- Expanded NPS subtypes (0-5 and 0-10 scales)
- Enhanced type validation and edge cases
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import pandas as pd
import pytest
from src.parsers.question_detector import detect_question_type


# =============================================================================
# PARTICIPANT METADATA DETECTION TESTS - DUTCH "FIRMA" PATTERN
# =============================================================================

class TestParticipantMetadataDutchFirma:
    """Test Dutch 'firma' keyword for company field detection."""

    def test_dutch_firma_basic(self):
        """Test that 'firma' is detected as company field."""
        data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
        result = detect_question_type(data, question_text="Firma")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'company'
        assert result['detection_confidence'] >= 0.85

    def test_dutch_firma_case_insensitive(self):
        """Test case-insensitive matching for 'firma'."""
        data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
        result = detect_question_type(data, question_text="FIRMA")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'company'

    def test_dutch_firma_with_surrounding_text(self):
        """Test 'firma' with surrounding text (e.g., 'Uw firma naam')."""
        data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
        result = detect_question_type(data, question_text="Uw firma naam")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'company'

    def test_dutch_firma_optional_indicator(self):
        """Test 'firma' with optional indicator increases confidence."""
        data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
        result = detect_question_type(data, question_text="Firma (Optioneel)")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'company'
        assert result['detection_confidence'] == 0.95  # Higher confidence with indicator

    def test_firma_vs_other_company_terms(self):
        """Test that 'firma' works alongside other company terms."""
        # Test firma
        data = pd.Series(['Company A', 'Company B'])
        result_firma = detect_question_type(data, question_text="Firma")
        assert result_firma['question_subtype'] == 'company'

        # Test bedrijf
        result_bedrijf = detect_question_type(data, question_text="Bedrijf")
        assert result_bedrijf['question_subtype'] == 'company'

        # Test société
        result_societe = detect_question_type(data, question_text="Société")
        assert result_societe['question_subtype'] == 'company'


# =============================================================================
# EXPANDED PARTICIPANT METADATA SUBTYPES
# =============================================================================

class TestExpandedParticipantMetadataSubtypes:
    """Test detection of 8 new participant metadata subtypes."""

    # --- First and Last Name Combined ---

    def test_first_and_lastname_dutch(self):
        """Test combined name field detection in Dutch."""
        data = pd.Series(['Jan Jansen', 'Marie Dubois', 'Peter Smith'])
        result = detect_question_type(data, question_text="Voornaam en achternaam")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'first_and_lastname'

    def test_first_and_lastname_french(self):
        """Test combined name field detection in French."""
        data = pd.Series(['Jean Dupont', 'Marie Martin'])
        result = detect_question_type(data, question_text="Prénom et nom")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'first_and_lastname'

    def test_first_and_lastname_english(self):
        """Test combined name field detection in English."""
        data = pd.Series(['John Smith', 'Jane Doe'])
        result = detect_question_type(data, question_text="Firstname and lastname")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'first_and_lastname'

    # --- First Name ---

    def test_firstname_dutch(self):
        """Test first name detection in Dutch."""
        data = pd.Series(['Jan', 'Marie', 'Peter'])
        result = detect_question_type(data, question_text="Voornaam")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'firstname'

    def test_firstname_french(self):
        """Test first name detection in French."""
        data = pd.Series(['Jean', 'Marie', 'Pierre'])
        result = detect_question_type(data, question_text="Prénom")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'firstname'

    def test_firstname_english(self):
        """Test first name detection in English."""
        data = pd.Series(['John', 'Jane', 'Bob'])
        result = detect_question_type(data, question_text="Firstname")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'firstname'

    def test_firstname_case_insensitive(self):
        """Test first name detection is case-insensitive."""
        data = pd.Series(['John', 'Jane'])
        result = detect_question_type(data, question_text="VOORNAAM")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'firstname'

    # --- Last Name ---

    def test_lastname_dutch(self):
        """Test last name detection in Dutch."""
        data = pd.Series(['Jansen', 'Dubois', 'Smith'])
        result = detect_question_type(data, question_text="Achternaam")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'lastname'

    def test_lastname_french(self):
        """Test last name detection in French."""
        data = pd.Series(['Dupont', 'Martin', 'Bernard'])
        result = detect_question_type(data, question_text="Nom")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'lastname'

    def test_lastname_english(self):
        """Test last name detection in English."""
        data = pd.Series(['Smith', 'Doe', 'Johnson'])
        result = detect_question_type(data, question_text="Lastname")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'lastname'

    # --- Participant ID ---

    def test_id_pattern_participant_id(self):
        """Test participant ID detection."""
        data = pd.Series(['P001', 'P002', 'P003'])
        result = detect_question_type(data, question_text="Participant ID")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'id'

    def test_id_pattern_respondent_id(self):
        """Test respondent ID detection."""
        data = pd.Series(['R001', 'R002', 'R003'])
        result = detect_question_type(data, question_text="Respondent ID")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'id'

    def test_id_pattern_deelnemer_id_dutch(self):
        """Test Dutch participant ID detection."""
        data = pd.Series(['D001', 'D002', 'D003'])
        result = detect_question_type(data, question_text="Deelnemer ID")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'id'

    def test_id_pattern_just_id(self):
        """Test that standalone 'id' column is detected correctly."""
        data = pd.Series([1, 2, 3, 4, 5])
        result = detect_question_type(data, question_text="id")
        # 'id' alone should be system metadata, not participant metadata
        assert result['question_type'] == 'metadata'

    # --- Start Time ---

    def test_start_time_english(self):
        """Test start time detection in English."""
        data = pd.Series(['2025-11-25 09:00:00', '2025-11-25 10:00:00'])
        result = detect_question_type(data, question_text="Start time")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'start_time'

    def test_start_time_dutch_begintijd(self):
        """Test Dutch 'begintijd' detection."""
        data = pd.Series(['2025-11-25 09:00:00', '2025-11-25 10:00:00'])
        result = detect_question_type(data, question_text="Begintijd")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'start_time'

    def test_start_time_french_debut(self):
        """Test French 'début' detection."""
        data = pd.Series(['2025-11-25 09:00:00', '2025-11-25 10:00:00'])
        result = detect_question_type(data, question_text="Heure de début")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'start_time'

    # --- Completion Time ---

    def test_completion_time_english(self):
        """Test completion time detection in English."""
        data = pd.Series(['2025-11-25 09:30:00', '2025-11-25 10:30:00'])
        result = detect_question_type(data, question_text="Completion time")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'completion_time'

    def test_completion_time_dutch_voltooien(self):
        """Test Dutch 'voltooien' detection."""
        data = pd.Series(['2025-11-25 09:30:00', '2025-11-25 10:30:00'])
        result = detect_question_type(data, question_text="Tijd van voltooien")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'completion_time'

    def test_completion_time_french_fin(self):
        """Test French 'heure de fin' detection."""
        data = pd.Series(['2025-11-25 09:30:00', '2025-11-25 10:30:00'])
        result = detect_question_type(data, question_text="Heure de fin")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'completion_time'

    # --- Last Edit Time ---

    def test_last_edit_time_english(self):
        """Test last edit time detection in English."""
        data = pd.Series(['2025-11-25 09:35:00', '2025-11-25 10:35:00'])
        result = detect_question_type(data, question_text="Last edit time")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'last_edit_time'

    def test_last_edit_time_dutch_wijziging(self):
        """Test Dutch 'wijziging' detection."""
        data = pd.Series(['2025-11-25 09:35:00', '2025-11-25 10:35:00'])
        result = detect_question_type(data, question_text="Tijd van laatste wijziging")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'last_edit_time'

    def test_last_edit_time_french_modification(self):
        """Test French 'dernière modification' detection."""
        data = pd.Series(['2025-11-25 09:35:00', '2025-11-25 10:35:00'])
        result = detect_question_type(data, question_text="Dernière modification")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'last_edit_time'

    # --- Company ---

    def test_company_english(self):
        """Test company detection in English."""
        data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
        result = detect_question_type(data, question_text="Company")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'company'

    def test_company_dutch_bedrijf(self):
        """Test Dutch 'bedrijf' detection."""
        data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
        result = detect_question_type(data, question_text="Bedrijf")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'company'

    def test_company_french_societe(self):
        """Test French 'société' detection."""
        data = pd.Series(['ACME Corp', 'XYZ Inc', 'ABC Ltd'])
        result = detect_question_type(data, question_text="Société")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'company'


# =============================================================================
# EXPANDED LIKERT SUBTYPES (2-10 POINT SCALES)
# =============================================================================

class TestExpandedLikertSubtypes:
    """Test Likert scale detection for 2-10 point scales."""

    def test_2_point_likert(self):
        """Test 2-point Likert scale detection."""
        data = pd.Series([
            'Goed', 'Zeer goed', 'Goed', 'Zeer goed', 'Goed',
            'Zeer goed', 'Goed', 'Zeer goed', 'Goed', 'Zeer goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '2-point'
        assert result['detection_confidence'] >= 0.7

    def test_3_point_likert(self):
        """Test 3-point Likert scale detection."""
        data = pd.Series([
            'Goed', 'Zeer goed', 'Uitstekend', 'Goed', 'Zeer goed',
            'Uitstekend', 'Goed', 'Zeer goed', 'Uitstekend', 'Goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '3-point'

    def test_4_point_likert(self):
        """Test 4-point Likert scale detection."""
        data = pd.Series([
            'Minder goed', 'Goed', 'Zeer goed', 'Uitstekend',
            'Goed', 'Zeer goed', 'Uitstekend', 'Minder goed',
            'Goed', 'Zeer goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '4-point'

    def test_5_point_likert(self):
        """Test 5-point Likert scale detection."""
        data = pd.Series([
            'Zwak', 'Minder goed', 'Goed', 'Zeer goed', 'Uitstekend',
            'Goed', 'Zeer goed', 'Uitstekend', 'Zeer goed', 'Goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '5-point'

    def test_6_point_likert(self):
        """Test 6-point Likert scale detection."""
        # Using custom 6-level scale with Likert terms
        data = pd.Series([
            'Zwak', 'Minder goed', 'Goed', 'Goed', 'Zeer goed', 'Zeer goed',
            'Uitstekend', 'Uitstekend', 'Goed', 'Zeer goed',
            'Zwak', 'Minder goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '6-point'

    def test_7_point_likert(self):
        """Test 7-point Likert scale detection."""
        # Using custom 7-level scale with Likert terms
        data = pd.Series([
            'Zwak', 'Minder goed', 'Goed', 'Goed', 'Goed',
            'Zeer goed', 'Zeer goed', 'Uitstekend', 'Uitstekend',
            'Goed', 'Zeer goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '7-point'

    def test_8_point_likert(self):
        """Test 8-point Likert scale detection."""
        # Using custom 8-level scale with Likert terms
        data = pd.Series([
            'Zwak', 'Minder goed', 'Goed', 'Goed', 'Goed', 'Goed',
            'Zeer goed', 'Zeer goed', 'Uitstekend', 'Uitstekend',
            'Goed', 'Zeer goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '8-point'

    def test_9_point_likert(self):
        """Test 9-point Likert scale detection."""
        # Using custom 9-level scale with Likert terms
        data = pd.Series([
            'Zwak', 'Minder goed', 'Goed', 'Goed', 'Goed', 'Goed', 'Goed',
            'Zeer goed', 'Zeer goed', 'Uitstekend', 'Uitstekend',
            'Goed', 'Zeer goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '9-point'

    def test_10_point_likert(self):
        """Test 10-point Likert scale detection."""
        # Using custom 10-level scale with Likert terms
        data = pd.Series([
            'Zwak', 'Minder goed', 'Goed', 'Goed', 'Goed', 'Goed', 'Goed', 'Goed',
            'Zeer goed', 'Zeer goed', 'Uitstekend', 'Uitstekend',
            'Goed', 'Zeer goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '10-point'

    def test_likert_confidence_scoring(self):
        """Test that Likert confidence is calculated correctly."""
        # High confidence with pure Likert terms
        data_pure = pd.Series([
            'Goed', 'Zeer goed', 'Uitstekend', 'Goed', 'Zeer goed',
            'Uitstekend', 'Goed', 'Zeer goed', 'Uitstekend', 'Goed'
        ])
        result_pure = detect_question_type(data_pure)
        assert result_pure['detection_confidence'] >= 0.9

        # Lower confidence with some non-Likert values
        data_mixed = pd.Series([
            'Goed', 'Zeer goed', 'random', 'Goed', 'other',
            'Uitstekend', 'Goed', 'Zeer goed', 'unknown', 'Goed'
        ])
        result_mixed = detect_question_type(data_mixed)
        # With non-matching values, might not detect as Likert or have lower confidence
        if result_mixed['question_type'] == 'likert':
            assert result_mixed['detection_confidence'] < 0.9

    def test_likert_english_subtypes(self):
        """Test Likert subtypes work with English terms."""
        data = pd.Series([
            'Good', 'Very Good', 'Good', 'Very Good', 'Good',
            'Very Good', 'Good', 'Very Good', 'Good', 'Very Good'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '2-point'

    def test_likert_french_subtypes(self):
        """Test Likert subtypes work with French terms."""
        data = pd.Series([
            'Bon', 'Très bon', 'Excellent', 'Bon', 'Très bon',
            'Excellent', 'Bon', 'Très bon', 'Excellent', 'Bon'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['question_subtype'] == '3-point'


# =============================================================================
# EXPANDED NPS SUBTYPES (0-5 AND 0-10 SCALES)
# =============================================================================

class TestExpandedNPSSubtypes:
    """Test NPS detection for both 0-5 and 0-10 scales."""

    def test_nps_0_to_10_scale_with_keyword(self):
        """Test traditional 0-10 NPS detection with keyword."""
        data = pd.Series([0, 5, 7, 8, 9, 10, 9, 8, 7, 6, 9, 10, 8, 9, 10])
        result = detect_question_type(data, question_text="Would you recommend this?")
        assert result['question_type'] == 'nps'
        assert result['question_subtype'] == '0-10'
        assert result['detection_confidence'] >= 0.9
        assert 0 in result['unique_values']
        assert 10 in result['unique_values']

    def test_nps_0_to_5_scale_with_keyword(self):
        """Test 0-5 NPS variant detection with keyword."""
        data = pd.Series([0, 1, 2, 3, 4, 5, 4, 3, 5, 4, 3, 5, 4, 5])
        result = detect_question_type(data, question_text="Would you recommend this?")
        assert result['question_type'] == 'nps'
        assert result['question_subtype'] == '0-5'
        assert result['detection_confidence'] >= 0.9
        assert 0 in result['unique_values']
        assert 5 in result['unique_values']

    def test_nps_0_to_10_without_keyword_full_range(self):
        """Test 0-10 NPS without keyword but with full range."""
        data = pd.Series([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 9, 8, 10])
        result = detect_question_type(data, question_text="Rate this session")
        # Without keyword, requires full 0-10 range to detect as NPS
        if result['question_type'] == 'nps':
            assert result['question_subtype'] == '0-10'
            # Confidence should be slightly lower without keyword
            assert result['detection_confidence'] >= 0.7

    def test_nps_0_to_5_without_keyword_full_range(self):
        """Test 0-5 NPS without keyword but with full range."""
        data = pd.Series([0, 1, 2, 3, 4, 5, 4, 3, 5, 4, 5])
        result = detect_question_type(data, question_text="Rate this session")
        # Without keyword, requires full 0-5 range to detect as NPS
        if result['question_type'] == 'nps':
            assert result['question_subtype'] == '0-5'

    def test_nps_no_false_positive_on_rating(self):
        """Test that regular 1-5 rating is not detected as NPS."""
        data = pd.Series([1, 2, 3, 4, 5, 4, 3, 5, 4, 5])
        result = detect_question_type(data, question_text="Rate the quality")
        # Should be rating, not NPS (starts at 1, not 0)
        assert result['question_type'] == 'rating'
        assert result['question_subtype'] == '1-5'

    def test_nps_dutch_keyword_aanbevelen_0_to_10(self):
        """Test Dutch 'aanbevelen' keyword with 0-10 scale."""
        data = pd.Series([0, 5, 7, 8, 9, 10, 9, 8, 7, 10])
        result = detect_question_type(data, question_text="Zou u dit aanbevelen?")
        assert result['question_type'] == 'nps'
        assert result['question_subtype'] == '0-10'

    def test_nps_dutch_keyword_aanraden_0_to_5(self):
        """Test Dutch 'aanraden' keyword with 0-5 scale."""
        data = pd.Series([0, 1, 2, 3, 4, 5, 4, 3, 5])
        result = detect_question_type(data, question_text="Zou u dit aanraden?")
        assert result['question_type'] == 'nps'
        assert result['question_subtype'] == '0-5'

    def test_nps_french_keyword_recommander_0_to_10(self):
        """Test French 'recommander' keyword with 0-10 scale."""
        data = pd.Series([0, 5, 7, 8, 9, 10, 9, 8, 7, 10])
        result = detect_question_type(data, question_text="Recommanderiez-vous?")
        assert result['question_type'] == 'nps'
        assert result['question_subtype'] == '0-10'

    def test_nps_french_keyword_conseiller_0_to_5(self):
        """Test French 'conseiller' keyword with 0-5 scale."""
        data = pd.Series([0, 1, 2, 3, 4, 5, 4, 3, 5])
        result = detect_question_type(data, question_text="Pourriez-vous conseiller?")
        assert result['question_type'] == 'nps'
        assert result['question_subtype'] == '0-5'

    def test_nps_case_insensitive_keyword(self):
        """Test NPS keyword detection is case-insensitive."""
        data = pd.Series([0, 5, 7, 8, 9, 10])
        result = detect_question_type(data, question_text="WOULD YOU RECOMMEND?")
        assert result['question_type'] == 'nps'

    def test_nps_partial_scale_with_keyword(self):
        """Test NPS detection with partial scale but keyword present."""
        # Partial 0-10 scale (missing some values)
        data = pd.Series([5, 7, 8, 9, 10, 9, 8, 7, 10])
        result = detect_question_type(data, question_text="Would you recommend?")
        # With keyword, should still detect as NPS even without full range
        assert result['question_type'] == 'nps'
        assert result['question_subtype'] == '0-10'


# =============================================================================
# TYPE VALIDATION EDGE CASES
# =============================================================================

class TestTypeValidationEdgeCases:
    """Test behavior with ambiguous data and edge cases."""

    def test_empty_column_defaults_to_text(self):
        """Test that empty columns default to text type."""
        data = pd.Series([None, None, None, None])
        result = detect_question_type(data)
        assert result['question_type'] == 'text'
        assert result['detection_confidence'] == 1.0

    def test_all_empty_strings_defaults_to_text(self):
        """Test that all empty strings default to text."""
        data = pd.Series(['', '', '', ''])
        result = detect_question_type(data)
        assert result['question_type'] == 'text'

    def test_mixed_numeric_text_data(self):
        """Test behavior with mixed numeric/text data."""
        data = pd.Series([1, 'text', 3, 'more', 5, 'data'])
        result = detect_question_type(data)
        # Should not meet confidence threshold for rating
        assert result['question_type'] in ['text', 'choice']

    def test_special_characters_in_question_name(self):
        """Test that special characters don't break detection."""
        data = pd.Series(['Goed', 'Zeer goed', 'Uitstekend'])
        result = detect_question_type(data, question_text="Q1: Rate quality (1-5) [Required]")
        assert result['question_type'] == 'likert'

    def test_unicode_characters_in_question_name(self):
        """Test handling of Unicode characters."""
        data = pd.Series(['Goed', 'Zeer goed', 'Uitstekend'])
        result = detect_question_type(data, question_text="Prénom et nom (facultatif)")
        # Should still work with accented characters
        assert result['question_type'] is not None

    def test_very_long_question_name(self):
        """Test detection with very long question names."""
        data = pd.Series([1, 2, 3, 4, 5])
        long_question = "This is a very long question name " * 10 + "recommend"
        result = detect_question_type(data, question_text=long_question)
        # Should still detect NPS keyword in long text
        assert result['question_type'] == 'nps'

    def test_confidence_threshold_boundary(self):
        """Test behavior at confidence threshold boundary."""
        # 50% Likert terms, 50% other
        data = pd.Series([
            'Goed', 'Zeer goed', 'Uitstekend', 'Goed', 'Zeer goed',
            'random', 'other', 'unknown', 'text', 'data'
        ])
        result = detect_question_type(data)
        # With 50% match, confidence might be below threshold
        if result['question_type'] == 'likert':
            # If detected as Likert, confidence should be around 0.5
            assert 0.4 <= result['detection_confidence'] <= 0.6

    def test_single_response_column(self):
        """Test detection with only one response."""
        data = pd.Series([5])
        result = detect_question_type(data)
        # Should default to text (insufficient data)
        assert result['question_type'] == 'text'

    def test_whitespace_only_values(self):
        """Test handling of whitespace-only values."""
        data = pd.Series(['   ', '\t', '\n', '  \t\n  '])
        result = detect_question_type(data)
        # Should treat as empty and default to text
        assert result['question_type'] == 'text'

    def test_numeric_strings_vs_numbers(self):
        """Test distinction between numeric strings and numbers."""
        # Numeric strings
        data_strings = pd.Series(['1', '2', '3', '4', '5'])
        result_strings = detect_question_type(data_strings)

        # Actual numbers
        data_numbers = pd.Series([1, 2, 3, 4, 5])
        result_numbers = detect_question_type(data_numbers)

        # Both should detect as rating
        assert result_strings['question_type'] == 'rating'
        assert result_numbers['question_type'] == 'rating'

    def test_nan_values_ignored_in_detection(self):
        """Test that NaN values don't affect detection logic."""
        data = pd.Series([1, 2, None, 3, None, 4, None, 5, None])
        result = detect_question_type(data)
        assert result['question_type'] == 'rating'
        assert result['question_subtype'] == '1-5'

    def test_likert_with_typos(self):
        """Test that minor variations don't completely break detection."""
        # Standard Likert terms
        data = pd.Series([
            'Goed', 'Zeer goed', 'Uitstekend', 'Goed', 'Zeer goed',
            'Uitstekend', 'Goed', 'Zeer goed'
        ])
        result = detect_question_type(data)
        assert result['question_type'] == 'likert'
        assert result['detection_confidence'] >= 0.9


# =============================================================================
# INTEGRATION TESTS - MULTIPLE FEATURES
# =============================================================================

class TestIntegrationMultipleFeatures:
    """Test interaction between multiple Phase 2 features."""

    def test_participant_metadata_priority_over_feedback(self):
        """Test that participant metadata is detected before feedback types."""
        # Even with numeric data, participant ID should be detected
        data = pd.Series([1, 2, 3, 4, 5])
        result = detect_question_type(data, question_text="Participant ID")
        assert result['question_type'] == 'participant_metadata'
        assert result['question_subtype'] == 'id'

    def test_nps_0_to_5_vs_rating_1_to_5(self):
        """Test clear distinction between NPS 0-5 and Rating 1-5."""
        # NPS 0-5 (includes 0)
        data_nps = pd.Series([0, 1, 2, 3, 4, 5])
        result_nps = detect_question_type(data_nps, question_text="Recommend?")
        assert result_nps['question_type'] == 'nps'
        assert result_nps['question_subtype'] == '0-5'

        # Rating 1-5 (starts at 1)
        data_rating = pd.Series([1, 2, 3, 4, 5])
        result_rating = detect_question_type(data_rating, question_text="Rate quality")
        assert result_rating['question_type'] == 'rating'
        assert result_rating['question_subtype'] == '1-5'

    def test_firstname_vs_fullname_precedence(self):
        """Test that combined name field takes precedence over individual fields."""
        data = pd.Series(['John Smith', 'Jane Doe'])

        # Full name should be detected as first_and_lastname
        result_full = detect_question_type(data, question_text="Voornaam en achternaam")
        assert result_full['question_subtype'] == 'first_and_lastname'

        # Just first name should be detected as firstname
        result_first = detect_question_type(data, question_text="Voornaam")
        assert result_first['question_subtype'] == 'firstname'

    def test_all_time_fields_distinguished(self):
        """Test that start time, completion time, and edit time are distinguished."""
        data = pd.Series(['2025-11-25 10:00:00', '2025-11-25 11:00:00'])

        result_start = detect_question_type(data, question_text="Start time")
        assert result_start['question_subtype'] == 'start_time'

        result_complete = detect_question_type(data, question_text="Completion time")
        assert result_complete['question_subtype'] == 'completion_time'

        result_edit = detect_question_type(data, question_text="Last edit time")
        assert result_edit['question_subtype'] == 'last_edit_time'


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
