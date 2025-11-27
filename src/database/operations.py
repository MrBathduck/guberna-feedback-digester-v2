"""
Database Operations for Guberna Feedback Digester V2

This module provides CRUD operations for all database tables.
All functions use the connection manager for transaction safety.

Design principles:
- Transaction management: All writes use db_transaction context
- Error handling: All functions handle SQLite errors gracefully
- Type hints: Clear function signatures with return types
- Bulk operations: Use pandas for bulk inserts
"""

import json
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Any

import pandas as pd

from .connection import db_transaction, execute_query, execute_insert, execute_update


# =============================================================================
# FORMS TABLE OPERATIONS
# =============================================================================

def insert_form(
    filename: str,
    event_name: Optional[str] = None,
    event_date: Optional[str] = None,
    course_type: Optional[str] = None,
    course_language: Optional[str] = None,
    total_responses: int = 0,
    total_questions: int = 0
) -> int:
    """
    Insert a new form record.

    Args:
        filename: Original filename of uploaded file
        event_name: Event name (extracted or user-edited)
        event_date: Event date (YYYY-MM-DD format)
        course_type: Course type (e.g., "Board Effectiveness")
        course_language: Course language (Dutch, French, English)
        total_responses: Number of responses in form
        total_questions: Number of questions in form

    Returns:
        Inserted form ID

    Raises:
        sqlite3.Error: If insert fails
    """
    query = """
        INSERT INTO forms (
            filename, event_name, event_date, course_type,
            course_language, total_responses, total_questions
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    params = (
        filename, event_name, event_date, course_type,
        course_language, total_responses, total_questions
    )
    return execute_insert(query, params)


def get_form_by_id(form_id: int) -> Optional[Dict[str, Any]]:
    """
    Get form by ID.

    Args:
        form_id: Form ID

    Returns:
        Form record as dictionary, or None if not found
    """
    query = "SELECT * FROM forms WHERE id = ? AND is_deleted = FALSE"
    results = execute_query(query, (form_id,))
    return results[0] if results else None


def get_all_forms(include_deleted: bool = False) -> List[Dict[str, Any]]:
    """
    Get all forms.

    Args:
        include_deleted: Include soft-deleted forms (default: False)

    Returns:
        List of form records as dictionaries
    """
    if include_deleted:
        query = "SELECT * FROM forms ORDER BY upload_date DESC"
        return execute_query(query)
    else:
        query = "SELECT * FROM forms WHERE is_deleted = FALSE ORDER BY upload_date DESC"
        return execute_query(query)


def update_form(form_id: int, **kwargs) -> int:
    """
    Update form fields.

    Args:
        form_id: Form ID
        **kwargs: Fields to update (event_name, event_date, course_type, etc.)

    Returns:
        Number of rows affected

    Example:
        >>> update_form(1, event_name="New Event Name", course_language="Dutch")
    """
    # Build dynamic UPDATE query
    allowed_fields = [
        'event_name', 'event_date', 'course_type', 'course_language',
        'total_responses', 'total_questions', 'is_deleted'
    ]
    updates = []
    params = []

    for field, value in kwargs.items():
        if field in allowed_fields:
            updates.append(f"{field} = ?")
            params.append(value)

    if not updates:
        return 0

    params.append(form_id)
    query = f"UPDATE forms SET {', '.join(updates)} WHERE id = ?"
    return execute_update(query, tuple(params))


def delete_form(form_id: int, soft: bool = True) -> int:
    """
    Delete form (soft or hard delete).

    Args:
        form_id: Form ID
        soft: If True, mark as deleted. If False, permanently delete (default: True)

    Returns:
        Number of rows affected
    """
    if soft:
        query = "UPDATE forms SET is_deleted = TRUE WHERE id = ?"
    else:
        query = "DELETE FROM forms WHERE id = ?"
    return execute_update(query, (form_id,))


# =============================================================================
# QUESTIONS TABLE OPERATIONS
# =============================================================================

def insert_question(
    form_id: int,
    original_text: str,
    display_name: Optional[str],
    question_type: str,
    column_index: int,
    session_title: Optional[str] = None,
    question_subtype: Optional[str] = None,
    has_speakers: bool = False,
    detection_confidence: float = 1.0
) -> int:
    """
    Insert a new question record.

    Args:
        form_id: Parent form ID
        original_text: Original column header from Excel
        display_name: User-editable display name
        question_type: Question type (rating, text, yes_no, etc.)
        column_index: Original column position in Excel
        session_title: Extracted session title (if speakers present)
        question_subtype: Question subtype (rating_1_5, text_short, etc.)
        has_speakers: Flag if speakers were detected
        detection_confidence: Confidence score (0.0-1.0)

    Returns:
        Inserted question ID
    """
    query = """
        INSERT INTO questions (
            form_id, original_text, display_name, session_title,
            question_type, question_subtype, column_index,
            has_speakers, detection_confidence
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    params = (
        form_id, original_text, display_name, session_title,
        question_type, question_subtype, column_index,
        has_speakers, detection_confidence
    )
    return execute_insert(query, params)


def get_questions_by_form(form_id: int) -> List[Dict[str, Any]]:
    """
    Get all questions for a form.

    Args:
        form_id: Form ID

    Returns:
        List of question records ordered by column_index
    """
    query = """
        SELECT * FROM questions
        WHERE form_id = ?
        ORDER BY column_index
    """
    return execute_query(query, (form_id,))


def get_question_by_id(question_id: int) -> Optional[Dict[str, Any]]:
    """
    Get question by ID.

    Args:
        question_id: Question ID

    Returns:
        Question record as dictionary, or None if not found
    """
    query = "SELECT * FROM questions WHERE id = ?"
    results = execute_query(query, (question_id,))
    return results[0] if results else None


def update_question_display_name(question_id: int, display_name: str) -> int:
    """
    Update question display name.

    Args:
        question_id: Question ID
        display_name: New display name

    Returns:
        Number of rows affected
    """
    query = "UPDATE questions SET display_name = ? WHERE id = ?"
    return execute_update(query, (display_name, question_id))


def update_question(question_id: int, **kwargs) -> int:
    """
    Update question fields.

    Args:
        question_id: Question ID
        **kwargs: Fields to update

    Returns:
        Number of rows affected
    """
    allowed_fields = [
        'display_name', 'session_title', 'question_type',
        'question_subtype', 'has_speakers', 'detection_confidence'
    ]
    updates = []
    params = []

    for field, value in kwargs.items():
        if field in allowed_fields:
            updates.append(f"{field} = ?")
            params.append(value)

    if not updates:
        return 0

    params.append(question_id)
    query = f"UPDATE questions SET {', '.join(updates)} WHERE id = ?"
    return execute_update(query, tuple(params))


# =============================================================================
# SPEAKERS TABLE OPERATIONS
# =============================================================================

def insert_speaker(
    question_id: int,
    speaker_name: str,
    speaker_order: int = 1
) -> int:
    """
    Insert a speaker for a question.

    Args:
        question_id: Parent question ID
        speaker_name: Speaker name
        speaker_order: Position if multiple speakers (1, 2, 3, ...)

    Returns:
        Inserted speaker ID
    """
    query = """
        INSERT INTO speakers (question_id, speaker_name, speaker_order)
        VALUES (?, ?, ?)
    """
    return execute_insert(query, (question_id, speaker_name, speaker_order))


def get_speakers_by_question(question_id: int) -> List[Dict[str, Any]]:
    """
    Get all speakers for a question.

    Args:
        question_id: Question ID

    Returns:
        List of speaker records ordered by speaker_order
    """
    query = """
        SELECT * FROM speakers
        WHERE question_id = ?
        ORDER BY speaker_order
    """
    return execute_query(query, (question_id,))


def get_questions_by_speaker(speaker_name: str) -> List[Dict[str, Any]]:
    """
    Get all questions for a speaker.

    Args:
        speaker_name: Speaker name

    Returns:
        List of question records
    """
    query = """
        SELECT q.* FROM questions q
        JOIN speakers s ON q.id = s.question_id
        WHERE s.speaker_name = ?
        ORDER BY q.form_id, q.column_index
    """
    return execute_query(query, (speaker_name,))


def delete_speaker(speaker_id: int) -> int:
    """
    Delete a speaker.

    Args:
        speaker_id: Speaker ID

    Returns:
        Number of rows affected
    """
    query = "DELETE FROM speakers WHERE id = ?"
    return execute_update(query, (speaker_id,))


# =============================================================================
# RESPONSES TABLE OPERATIONS
# =============================================================================

def insert_response(
    form_id: int,
    response_index: int,
    raw_data: Dict[str, Any]
) -> int:
    """
    Insert a single response.

    Args:
        form_id: Parent form ID
        response_index: Row number in original Excel (0-based)
        raw_data: Entire row data as dictionary

    Returns:
        Inserted response ID
    """
    query = """
        INSERT INTO responses (form_id, response_index, raw_data)
        VALUES (?, ?, ?)
    """
    raw_data_json = json.dumps(raw_data)
    return execute_insert(query, (form_id, response_index, raw_data_json))


def insert_responses_bulk(form_id: int, df: pd.DataFrame) -> None:
    """
    Bulk insert responses from pandas DataFrame.

    Args:
        form_id: Parent form ID
        df: DataFrame with response data

    Raises:
        sqlite3.Error: If bulk insert fails
    """
    with db_transaction() as conn:
        for idx, row in df.iterrows():
            # Convert row to dictionary and then to JSON
            raw_data = row.to_dict()
            raw_data_json = json.dumps(raw_data, default=str)

            conn.execute(
                """
                INSERT INTO responses (form_id, response_index, raw_data)
                VALUES (?, ?, ?)
                """,
                (form_id, idx, raw_data_json)
            )


def get_responses_by_form(
    form_id: int,
    include_excluded: bool = False
) -> List[Dict[str, Any]]:
    """
    Get all responses for a form.

    Args:
        form_id: Form ID
        include_excluded: Include excluded responses (default: False)

    Returns:
        List of response records with parsed raw_data
    """
    if include_excluded:
        query = "SELECT * FROM responses WHERE form_id = ? ORDER BY response_index"
    else:
        query = """
            SELECT * FROM responses
            WHERE form_id = ? AND is_excluded = FALSE
            ORDER BY response_index
        """

    results = execute_query(query, (form_id,))

    # Parse raw_data JSON
    for result in results:
        result['parsed_data'] = json.loads(result['raw_data'])

    return results


def get_responses_as_dataframe(
    form_id: int,
    include_excluded: bool = False
) -> pd.DataFrame:
    """
    Get all responses for a form as pandas DataFrame.

    Args:
        form_id: Form ID
        include_excluded: Include excluded responses (default: False)

    Returns:
        DataFrame with response data
    """
    responses = get_responses_by_form(form_id, include_excluded)

    if not responses:
        return pd.DataFrame()

    # Extract parsed_data into DataFrame
    data = [r['parsed_data'] for r in responses]
    df = pd.DataFrame(data)

    # Add metadata columns
    df['response_id'] = [r['id'] for r in responses]
    df['is_excluded'] = [r['is_excluded'] for r in responses]

    return df


def mark_response_excluded(
    response_id: int,
    excluded: bool,
    reason: Optional[str] = None
) -> int:
    """
    Mark response as excluded (soft delete).

    Args:
        response_id: Response ID
        excluded: True to exclude, False to include
        reason: Optional reason for exclusion

    Returns:
        Number of rows affected
    """
    query = """
        UPDATE responses
        SET is_excluded = ?, exclusion_reason = ?
        WHERE id = ?
    """
    return execute_update(query, (excluded, reason, response_id))


# =============================================================================
# QUESTION MATCHES TABLE OPERATIONS
# =============================================================================

def insert_question_match(
    question_id_1: int,
    question_id_2: int,
    match_method: str = 'exact',
    confidence: float = 1.0
) -> int:
    """
    Insert a question match for comparison.

    Args:
        question_id_1: First question ID (must be < question_id_2)
        question_id_2: Second question ID (must be > question_id_1)
        match_method: Match method (exact, manual, fuzzy)
        confidence: Match confidence (0.0-1.0)

    Returns:
        Inserted match ID

    Raises:
        ValueError: If question_id_1 >= question_id_2
    """
    if question_id_1 >= question_id_2:
        raise ValueError("question_id_1 must be less than question_id_2")

    query = """
        INSERT INTO question_matches (
            question_id_1, question_id_2, match_method, confidence
        )
        VALUES (?, ?, ?, ?)
    """
    return execute_insert(query, (question_id_1, question_id_2, match_method, confidence))


def get_matched_questions(question_id: int) -> List[Dict[str, Any]]:
    """
    Get all questions matched to a given question.

    Args:
        question_id: Question ID

    Returns:
        List of matched question records
    """
    query = """
        SELECT q.*, qm.match_method, qm.confidence
        FROM questions q
        JOIN question_matches qm ON (
            (qm.question_id_1 = ? AND qm.question_id_2 = q.id) OR
            (qm.question_id_2 = ? AND qm.question_id_1 = q.id)
        )
        WHERE q.id != ?
    """
    return execute_query(query, (question_id, question_id, question_id))


def delete_question_match(match_id: int) -> int:
    """
    Delete a question match.

    Args:
        match_id: Match ID

    Returns:
        Number of rows affected
    """
    query = "DELETE FROM question_matches WHERE id = ?"
    return execute_update(query, (match_id,))


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def get_database_stats() -> Dict[str, int]:
    """
    Get database statistics.

    Returns:
        Dictionary with table counts
    """
    stats = {}

    tables = ['forms', 'questions', 'speakers', 'responses', 'question_matches']

    for table in tables:
        query = f"SELECT COUNT(*) as count FROM {table}"
        result = execute_query(query)
        stats[table] = result[0]['count'] if result else 0

    return stats


if __name__ == "__main__":
    # Test operations
    print("Database operations module loaded successfully")
    print("\nDatabase statistics:")
    stats = get_database_stats()
    for table, count in stats.items():
        print(f"  {table}: {count} records")
