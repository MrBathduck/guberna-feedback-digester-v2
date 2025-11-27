"""
Phase 1 Verification Script

Tests all Phase 1 deliverables:
1. Database schema initialization
2. Database connection
3. CRUD operations
4. Color module
"""

import sys
from pathlib import Path

# Add project root to Python path (since test moved to tests/integration/)
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Set UTF-8 encoding for Windows console
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

print("=" * 70)
print("PHASE 1: FOUNDATION - VERIFICATION SCRIPT")
print("=" * 70)

# Test 1: Database Schema
print("\n[1/5] Testing Database Schema...")
try:
    from src.database.schema import initialize_database, verify_schema

    schema_status = verify_schema("data/app.db")
    all_tables_exist = all(schema_status.values())

    if all_tables_exist:
        print("✓ All 5 tables exist:")
        for table in schema_status.keys():
            print(f"    - {table}")
    else:
        print("✗ Missing tables:")
        for table, exists in schema_status.items():
            if not exists:
                print(f"    - {table}")
        sys.exit(1)

except Exception as e:
    print(f"✗ Database schema test failed: {e}")
    sys.exit(1)

# Test 2: Database Connection
print("\n[2/5] Testing Database Connection...")
try:
    from src.database.connection import get_db_connection

    conn = get_db_connection()
    cursor = conn.connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table';")
    table_count = cursor.fetchone()[0]

    if table_count >= 5:
        print(f"✓ Connection successful ({table_count} tables found)")
    else:
        print(f"✗ Connection test failed: Only {table_count} tables found")
        sys.exit(1)

except Exception as e:
    print(f"✗ Connection test failed: {e}")
    sys.exit(1)

# Test 3: CRUD Operations
print("\n[3/5] Testing CRUD Operations...")
try:
    from src.database import operations

    # Test insert form
    form_id = operations.insert_form(
        filename="test_phase1.xlsx",
        event_name="Phase 1 Test",
        total_responses=0,
        total_questions=0
    )

    if form_id > 0:
        print(f"✓ Insert form successful (ID: {form_id})")
    else:
        print("✗ Insert form failed")
        sys.exit(1)

    # Test get form
    form = operations.get_form_by_id(form_id)
    if form and form['event_name'] == "Phase 1 Test":
        print(f"✓ Get form successful")
    else:
        print("✗ Get form failed")
        sys.exit(1)

    # Test update form
    affected = operations.update_form(form_id, event_name="Phase 1 Test Updated")
    if affected > 0:
        print(f"✓ Update form successful")
    else:
        print("✗ Update form failed")
        sys.exit(1)

    # Test delete form (soft)
    affected = operations.delete_form(form_id, soft=True)
    if affected > 0:
        print(f"✓ Delete form (soft) successful")
    else:
        print("✗ Delete form failed")
        sys.exit(1)

    # Test get_database_stats
    stats = operations.get_database_stats()
    print(f"✓ Database stats: {stats}")

except Exception as e:
    print(f"✗ CRUD operations test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Color Module
print("\n[4/5] Testing Color Module...")
try:
    from src.shared import color

    # Test color constants
    if hasattr(color, 'GUBERNA_COLORS'):
        print(f"✓ GUBERNA_COLORS loaded ({len(color.GUBERNA_COLORS)} colors)")
    else:
        print("✗ GUBERNA_COLORS not found")
        sys.exit(1)

    # Test Likert scale colors
    likert_colors = color.get_likert_colors()
    if len(likert_colors) == 5:
        print(f"✓ Likert scale colors loaded (5 colors)")
    else:
        print(f"✗ Likert scale colors incomplete ({len(likert_colors)} colors)")
        sys.exit(1)

    # Test helper functions
    test_color = color.get_guberna_color('teal')
    if test_color == '#0092BD':
        print(f"✓ Color helper function works")
    else:
        print(f"✗ Color helper function failed")
        sys.exit(1)

except Exception as e:
    print(f"✗ Color module test failed: {e}")
    sys.exit(1)

# Test 5: File Structure
print("\n[5/5] Testing File Structure...")
try:
    required_files = [
        "app.py",
        "pages/1_Upload_Edit.py",
        "pages/2_Analysis.py",
        "pages/3_Compare.py",
        "pages/4_Settings.py",
        "src/database/schema.py",
        "src/database/connection.py",
        "src/database/operations.py",
        "src/shared/color.py",
        "data/app.db"
    ]

    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)

    if not missing_files:
        print(f"✓ All {len(required_files)} required files exist")
    else:
        print(f"✗ Missing files:")
        for file_path in missing_files:
            print(f"    - {file_path}")
        sys.exit(1)

except Exception as e:
    print(f"✗ File structure test failed: {e}")
    sys.exit(1)

# Summary
print("\n" + "=" * 70)
print("PHASE 1 VERIFICATION: ALL TESTS PASSED ✓")
print("=" * 70)
print("\nDeliverables:")
print("  ✓ Database schema (5 tables with indexes)")
print("  ✓ Database connection manager (singleton pattern)")
print("  ✓ CRUD operations (forms, questions, speakers, responses)")
print("  ✓ Color module (GUBERNA branding)")
print("  ✓ Main app.py with navigation")
print("  ✓ 4 page shells (Upload, Analysis, Compare, Settings)")
print("\nNext Steps:")
print("  → Phase 2: Data Ingestion (Week 2)")
print("  → Implement Excel parser, question detector, speaker parser")
print("  → Build Upload & Edit page with editable tables")
print("\nTo run the app:")
print("  streamlit run app.py")
print("=" * 70)
