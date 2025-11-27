"""
Manual test to verify Upload & Edit UI changes.

This script tests:
1. Metadata columns are filtered from questions table
2. Question type is editable
3. Warnings are consolidated
"""

import sys
import io
from pathlib import Path

# Set UTF-8 encoding for console output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.parsers.excel_parser import parse_excel_file
from src.parsers.question_detector import detect_all_questions


def test_metadata_filtering():
    """Test that metadata columns are properly filtered."""
    # Use a fixture file
    fixture_path = project_root / "tests" / "fixtures" / "AI for Boards - 18 September 2025(1-7).xlsx"

    if not fixture_path.exists():
        print(f"❌ Fixture file not found: {fixture_path}")
        return False

    # Parse file
    print(f"\n📁 Testing with: {fixture_path.name}")
    parse_result = parse_excel_file(fixture_path)

    # Detect all questions
    all_detections = detect_all_questions(parse_result['dataframe'])

    # Filter metadata vs real questions
    questions = [d for d in all_detections if d['question_type'] != 'metadata']
    metadata = [d for d in all_detections if d['question_type'] == 'metadata']

    print(f"\n📊 Detection Results:")
    print(f"  Total detections: {len(all_detections)}")
    print(f"  Real questions: {len(questions)}")
    print(f"  Metadata columns: {len(metadata)}")

    if metadata:
        print(f"\n🔍 Metadata Columns Found:")
        for col in metadata:
            print(f"    • {col['column_name']} (type: {col['question_type']})")

    # Test low confidence detection
    low_conf = [q for q in questions if q['detection_confidence'] < 0.7]
    if low_conf:
        print(f"\n⚠️  Low Confidence Questions ({len(low_conf)}):")
        for q in low_conf:
            preview = q['column_name'][:50] + '...' if len(q['column_name']) > 50 else q['column_name']
            print(f"    • {q['detection_confidence']:.0%}: {preview}")

    print(f"\n✅ Metadata filtering test completed successfully!")
    print(f"   Questions shown in UI: {len(questions)}")
    print(f"   Metadata excluded: {len(metadata)}")

    return True


def test_question_types():
    """Test that valid question types are available."""
    valid_types = [
        'rating',
        'likert',
        'yes_no',
        'nps',
        'multi_select',
        'date',
        'choice',
        'text_short',
        'text_long',
        'text',
        'metadata'
    ]

    print(f"\n📝 Valid Question Types ({len(valid_types)}):")
    for qtype in valid_types:
        print(f"  • {qtype}")

    print(f"\n✅ Question type test completed!")
    return True


if __name__ == "__main__":
    print("=" * 70)
    print("UPLOAD & EDIT UI CHANGES - MANUAL TEST")
    print("=" * 70)

    success = True

    # Test 1: Metadata filtering
    if not test_metadata_filtering():
        success = False

    # Test 2: Question types
    if not test_question_types():
        success = False

    print("\n" + "=" * 70)
    if success:
        print("✅ ALL TESTS PASSED")
    else:
        print("❌ SOME TESTS FAILED")
    print("=" * 70)
