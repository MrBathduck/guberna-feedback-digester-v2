"""
Integration Test: Upload & Edit Workflow

Tests the complete upload workflow:
1. File validation
2. Parsing
3. Question detection
4. Speaker extraction
5. Database insertion

Uses real test fixtures from tests/fixtures/
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import pandas as pd
from src.parsers.excel_parser import parse_excel_file
from src.parsers.question_detector import detect_all_questions
from src.parsers.speaker_parser import parse_speaker_names
from src.utils.validators import validate_upload
from src.utils.formatters import clean_display_name
from src.database.operations import (
    insert_form,
    insert_question,
    insert_speaker,
    insert_responses_bulk,
    get_form_by_id,
    get_questions_by_form,
    get_speakers_by_question,
    get_responses_by_form,
)


def test_upload_workflow():
    """Test complete upload workflow with real fixture."""
    print("\n" + "=" * 80)
    print("Integration Test: Upload & Edit Workflow")
    print("=" * 80)

    # Step 1: Select test file
    fixtures_dir = project_root / "tests" / "fixtures"
    test_file = fixtures_dir / "AI for Boards - 18 September 2025(1-7).xlsx"

    print(f"\n1. Testing with file: {test_file.name}")
    assert test_file.exists(), f"Test file not found: {test_file}"

    # Step 2: Validate file
    print("\n2. Validating file...")
    validation_result = validate_upload(test_file)

    print(f"   Valid: {validation_result['valid']}")
    if validation_result['errors']:
        print(f"   Errors: {validation_result['errors']}")
    if validation_result['warnings']:
        print(f"   Warnings: {validation_result['warnings']}")

    assert validation_result['valid'], "File validation failed"

    # Step 3: Parse file
    print("\n3. Parsing file...")
    parse_result = parse_excel_file(test_file)

    print(f"   Total Responses: {parse_result['total_responses']}")
    print(f"   Total Questions: {parse_result['total_questions']}")
    print(f"   Column Names: {parse_result['column_names'][:3]}... (showing first 3)")

    assert parse_result['total_responses'] > 0, "No responses found"
    assert parse_result['total_questions'] > 0, "No questions found"

    # Step 4: Detect question types
    print("\n4. Detecting question types...")
    questions_detected = detect_all_questions(parse_result['dataframe'])

    print(f"   Detected {len(questions_detected)} questions")

    # Show first 3 detections
    for i, q_data in enumerate(questions_detected[:3], 1):
        print(f"\n   Question {i}:")
        print(f"     Text: {q_data['column_name'][:60]}...")
        print(f"     Type: {q_data['question_type']}")
        print(f"     Subtype: {q_data.get('question_subtype', 'N/A')}")
        print(f"     Confidence: {q_data['detection_confidence']:.2f}")

    assert len(questions_detected) == parse_result['total_questions']

    # Step 5: Extract speakers
    print("\n5. Extracting speakers...")
    questions_with_speakers = 0
    total_speakers = 0

    for q_data in questions_detected:
        speaker_result = parse_speaker_names(q_data['column_name'])
        if speaker_result['has_speakers']:
            questions_with_speakers += 1
            total_speakers += len(speaker_result['speakers'])

            # Show first speaker extraction
            if questions_with_speakers == 1:
                print(f"\n   Example speaker extraction:")
                print(f"     Original: {q_data['column_name'][:60]}...")
                print(f"     Session: {speaker_result['session_title']}")
                print(f"     Speakers: {speaker_result['speakers']}")

    print(f"\n   Questions with speakers: {questions_with_speakers}")
    print(f"   Total speakers extracted: {total_speakers}")

    # Step 6: Build questions DataFrame (mimics Upload & Edit page)
    print("\n6. Building questions DataFrame...")
    questions_list = []
    speakers_list = []

    for q_idx, q_data in enumerate(questions_detected):
        speaker_result = parse_speaker_names(q_data['column_name'])

        questions_list.append({
            'column_index': q_data['column_index'],
            'original_text': q_data['column_name'],
            'display_name': clean_display_name(
                speaker_result['session_title']
                if speaker_result['has_speakers']
                else q_data['column_name']
            ),
            'question_type': q_data['question_type'],
            'question_subtype': q_data.get('question_subtype', ''),
            'session_title': (
                speaker_result['session_title']
                if speaker_result['has_speakers']
                else ''
            ),
            'has_speakers': speaker_result['has_speakers'],
            'detection_confidence': q_data['detection_confidence'],
        })

        if speaker_result['has_speakers']:
            for speaker_order, speaker_name in enumerate(
                speaker_result['speakers'], start=1
            ):
                speakers_list.append({
                    'question_index': q_idx,
                    'speaker_name': speaker_name,
                    'speaker_order': speaker_order,
                })

    questions_df = pd.DataFrame(questions_list)
    print(f"   Questions DataFrame shape: {questions_df.shape}")
    print(f"   Speakers list length: {len(speakers_list)}")

    # Step 7: Save to database
    print("\n7. Saving to database...")

    # Insert form
    form_id = insert_form(
        filename=test_file.name,
        event_name="AI for Boards - Test",
        event_date="2025-09-18",
        course_type="AI for Boards",
        course_language="Dutch",
        total_responses=parse_result['total_responses'],
        total_questions=parse_result['total_questions'],
    )
    print(f"   Form inserted with ID: {form_id}")

    # Insert questions
    question_id_map = {}
    for _, row in questions_df.iterrows():
        question_id = insert_question(
            form_id=form_id,
            original_text=row['original_text'],
            display_name=row['display_name'],
            question_type=row['question_type'],
            column_index=row['column_index'],
            session_title=row['session_title'] if row['session_title'] else None,
            question_subtype=(
                row['question_subtype'] if row['question_subtype'] else None
            ),
            has_speakers=row['has_speakers'],
            detection_confidence=row['detection_confidence'],
        )
        question_id_map[row['column_index']] = question_id

    print(f"   Inserted {len(question_id_map)} questions")

    # Insert speakers
    speakers_inserted = 0
    for speaker in speakers_list:
        question_row = questions_df.iloc[speaker['question_index']]
        question_id = question_id_map[question_row['column_index']]

        insert_speaker(
            question_id=question_id,
            speaker_name=speaker['speaker_name'],
            speaker_order=speaker['speaker_order'],
        )
        speakers_inserted += 1

    print(f"   Inserted {speakers_inserted} speakers")

    # Insert responses
    insert_responses_bulk(
        form_id=form_id,
        df=parse_result['dataframe']
    )
    print(f"   Inserted {parse_result['total_responses']} responses")

    # Step 8: Verify data integrity
    print("\n8. Verifying data integrity...")

    # Verify form
    saved_form = get_form_by_id(form_id)
    assert saved_form is not None, "Form not found in database"
    assert saved_form['filename'] == test_file.name
    print(f"   [OK] Form verified: {saved_form['event_name']}")

    # Verify questions
    saved_questions = get_questions_by_form(form_id)
    assert len(saved_questions) == len(questions_df)
    print(f"   [OK] Questions verified: {len(saved_questions)} questions")

    # Verify speakers
    total_saved_speakers = 0
    for question in saved_questions:
        speakers = get_speakers_by_question(question['id'])
        total_saved_speakers += len(speakers)
    assert total_saved_speakers == speakers_inserted
    print(f"   [OK] Speakers verified: {total_saved_speakers} speakers")

    # Verify responses
    saved_responses = get_responses_by_form(form_id)
    assert len(saved_responses) == parse_result['total_responses']
    print(f"   [OK] Responses verified: {len(saved_responses)} responses")

    print("\n" + "=" * 80)
    print("[PASS] Integration test PASSED!")
    print("=" * 80)
    print("\nSummary:")
    print(f"  File: {test_file.name}")
    print(f"  Form ID: {form_id}")
    print(f"  Questions: {len(saved_questions)}")
    print(f"  Speakers: {total_saved_speakers}")
    print(f"  Responses: {len(saved_responses)}")
    print(f"  Total records: {1 + len(saved_questions) + total_saved_speakers + len(saved_responses)}")
    print("=" * 80)

    return form_id


if __name__ == "__main__":
    try:
        form_id = test_upload_workflow()
        print(f"\n[SUCCESS] Test completed successfully! Form ID: {form_id}")
    except AssertionError as e:
        print(f"\n[FAIL] Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
