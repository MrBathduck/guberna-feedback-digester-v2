"""
Upload & Edit Page - Guberna Feedback Digester V2

This page handles:
- File upload (Excel/CSV)
- Question parsing and type detection
- Speaker extraction
- Editable tables for questions and speakers
- Saving data to database
"""

import streamlit as st
import pandas as pd
from pathlib import Path
import tempfile

# Import parsers
from src.parsers.excel_parser import parse_excel_file
from src.parsers.question_detector import detect_all_questions
from src.parsers.speaker_parser import parse_speaker_names
from src.parsers.filename_parser import parse_filename

# Import validators and formatters
from src.utils.validators import validate_upload
from src.utils.formatters import clean_display_name

# Import database operations
from src.database.operations import (
    insert_form,
    insert_question,
    insert_speaker,
    insert_responses_bulk,
)


# =============================================================================
# CONSTANTS
# =============================================================================

SUBTYPE_OPTIONS = {
    'rating': ['', '1-5', '1-10'],
    'likert': ['', '2-point', '3-point', '4-point', '5-point', '6-point',
               '7-point', '8-point', '9-point', '10-point'],
    'nps': ['', '0-5', '0-10'],
    'text': ['', 'short', 'long'],
    'participant_metadata': ['', 'name', 'email', 'company', 'phone', 'language',
                            'firstname', 'lastname', 'first_and_lastname',
                            'id', 'start_time', 'completion_time',
                            'last_edit_time', 'n/a'],
    'choice': ['', 'single'],
    'yes_no': [''],
    'multi_select': [''],
    'date': [''],
}

VALID_QUESTION_TYPES = [
    'rating', 'likert', 'yes_no', 'nps', 'multi_select',
    'date', 'choice', 'text', 'participant_metadata'
]


# =============================================================================
# HELPER FUNCTIONS FOR MODAL STATE MANAGEMENT
# =============================================================================

def init_modal_state_for_question(question_id):
    """
    Initialize temporary modal state variables from selected question.

    Args:
        question_id: The 'id' field from questions_df
    """
    # Get question data
    question_row = st.session_state.questions_df[
        st.session_state.questions_df['id'] == question_id
    ].iloc[0]

    # Initialize temporary state
    st.session_state.modal_editing_id = question_id
    st.session_state.modal_display_name = question_row['display_name']
    st.session_state.modal_type = question_row['question_type']
    st.session_state.modal_subtype = question_row.get('question_subtype', '')
    st.session_state.modal_new_speaker = ''  # Text input for adding speakers


def clear_modal_state():
    """Clear all temporary modal state variables."""
    for key in ['modal_editing_id', 'modal_display_name', 'modal_type',
                'modal_subtype', 'modal_new_speaker']:
        if key in st.session_state:
            del st.session_state[key]


def on_question_type_change():
    """
    Callback when question type changes in modal.
    Resets subtype if it's invalid for the new type.
    """
    new_type = st.session_state.get('modal_type', '')
    current_subtype = st.session_state.get('modal_subtype', '')

    # Check if current subtype is valid for new type
    if new_type in SUBTYPE_OPTIONS:
        valid_subtypes = SUBTYPE_OPTIONS[new_type]
        if current_subtype not in valid_subtypes:
            st.session_state.modal_subtype = ''  # Reset to empty


# =============================================================================
# MODAL DIALOG FOR QUESTION EDITING
# =============================================================================

@st.dialog("Edit Question", width="large")
def edit_question_modal(question_id):
    """
    Modal dialog for editing question properties and speakers.

    Uses temporary session state (modal_*) for form data.
    Only commits changes to questions_df/speakers_data on Save.

    Args:
        question_id: The 'id' field from questions_df to edit
    """
    # Get question data
    question_mask = st.session_state.questions_df['id'] == question_id
    if not question_mask.any():
        st.error("Question not found!")
        return

    question_row = st.session_state.questions_df[question_mask].iloc[0]
    question_idx = st.session_state.questions_df[question_mask].index[0]

    # Section 1: Read-only original text (for context)
    st.subheader("Original Question")
    st.text_area(
        "Original Text",
        value=question_row['original_text'],
        disabled=True,
        height=100,
        label_visibility="collapsed",
        help="This is the original question text from the Excel file"
    )

    st.markdown("---")

    # Section 2: Editable properties form
    st.subheader("Edit Properties")

    # Display Name
    new_display_name = st.text_input(
        "Display Name *",
        value=st.session_state.get('modal_display_name', question_row['display_name']),
        help="This name will appear in charts and reports",
        key='modal_display_name',
        max_chars=200
    )

    # Question Type
    current_type = st.session_state.get('modal_type', question_row['question_type'])

    # Ensure current type is valid
    if current_type not in VALID_QUESTION_TYPES:
        current_type = 'text'  # Fallback

    new_type = st.selectbox(
        "Question Type *",
        options=VALID_QUESTION_TYPES,
        index=VALID_QUESTION_TYPES.index(current_type),
        help="Select the type of question",
        key='modal_type',
        on_change=on_question_type_change
    )

    # Dynamic Subtype Dropdown
    if new_type in SUBTYPE_OPTIONS and len(SUBTYPE_OPTIONS[new_type]) > 1:
        # Get current subtype from session state or question row
        current_subtype = st.session_state.get('modal_subtype', question_row.get('question_subtype', ''))

        # Validate it's in the allowed list for this type
        if current_subtype not in SUBTYPE_OPTIONS[new_type]:
            current_subtype = ''  # Reset to empty if invalid

        new_subtype = st.selectbox(
            "Question Subtype",
            options=SUBTYPE_OPTIONS[new_type],
            index=SUBTYPE_OPTIONS[new_type].index(current_subtype),
            help=f"Specific subtype for {new_type} questions",
            key='modal_subtype'
        )
    elif new_type in SUBTYPE_OPTIONS and len(SUBTYPE_OPTIONS[new_type]) == 1:
        # Only empty string option (e.g., yes_no)
        st.info(f"ℹ️ '{new_type}' questions have no subtypes")
        st.session_state.modal_subtype = ''
    else:
        # Type not in SUBTYPE_OPTIONS
        st.warning(f"⚠️ Unknown type: {new_type}")
        st.session_state.modal_subtype = ''

    st.markdown("---")

    # Section 3: Speaker management
    st.subheader("👤 Speakers")

    # Only show speaker management for non-metadata questions
    if new_type not in ['participant_metadata', 'metadata']:
        # Get current speakers for this question
        question_speakers = [
            s for s in st.session_state.speakers_data
            if s['question_index'] == question_idx
        ]

        # Display current speakers with remove buttons
        if question_speakers:
            st.caption("**Current speakers:**")

            # Sort by speaker_order
            question_speakers.sort(key=lambda x: x.get('speaker_order', 0))

            # Create columns for each speaker (name + remove button)
            for i, speaker in enumerate(question_speakers):
                col1, col2 = st.columns([4, 1])

                with col1:
                    st.text(f"{i+1}. {speaker['speaker_name']}")

                with col2:
                    # Remove button with unique key
                    if st.button("🗑️", key=f"remove_speaker_{question_idx}_{i}", help="Remove speaker"):
                        # Remove from speakers_data
                        st.session_state.speakers_data.remove(speaker)

                        # Reorder remaining speakers
                        remaining = [
                            s for s in st.session_state.speakers_data
                            if s['question_index'] == question_idx
                        ]
                        for idx, s in enumerate(sorted(remaining, key=lambda x: x.get('speaker_order', 0))):
                            s['speaker_order'] = idx + 1

                        st.rerun()
        else:
            st.caption("_No speakers assigned_")

        # Add new speaker
        st.markdown("**Add Speaker:**")
        col1, col2 = st.columns([3, 1])

        with col1:
            new_speaker = st.text_input(
                "Speaker name",
                key=f"new_speaker_input_{question_idx}",
                placeholder="Enter speaker name...",
                label_visibility="collapsed",
                max_chars=100
            )

        with col2:
            st.write("")  # Spacing to align button
            add_clicked = st.button("+ Add", key=f"add_speaker_btn_{question_idx}")

        # Process add speaker
        if add_clicked:
            if not new_speaker or not new_speaker.strip():
                st.error("Speaker name cannot be empty")
            else:
                # Check for duplicate
                existing = [
                    s for s in st.session_state.speakers_data
                    if s['question_index'] == question_idx
                    and s['speaker_name'].lower() == new_speaker.strip().lower()
                ]

                if existing:
                    st.error(f"Speaker '{new_speaker}' already exists!")
                else:
                    # Add new speaker
                    speaker_order = len(question_speakers) + 1
                    st.session_state.speakers_data.append({
                        'question_index': question_idx,
                        'question_text': new_display_name,  # Use current display name
                        'speaker_name': new_speaker.strip(),
                        'speaker_order': speaker_order
                    })
                    st.success(f"Added speaker '{new_speaker}'!")
                    st.rerun()
    else:
        # Metadata questions don't have speakers
        st.info("ℹ️ Metadata questions cannot have speakers assigned")

    st.markdown("---")

    # Section 4: Action buttons
    col1, col2 = st.columns(2)

    with col1:
        if st.button("💾 Save Changes", type="primary", use_container_width=True):
            # Validate display name is not empty
            if not st.session_state.modal_display_name or not st.session_state.modal_display_name.strip():
                st.error("Display name cannot be empty!")
                st.stop()  # Prevent modal from closing

            # Commit changes to questions_df
            st.session_state.questions_df.loc[question_idx, 'display_name'] = st.session_state.modal_display_name.strip()
            st.session_state.questions_df.loc[question_idx, 'question_type'] = st.session_state.modal_type
            st.session_state.questions_df.loc[question_idx, 'question_subtype'] = st.session_state.modal_subtype

            # Update session_title if type changed to/from having speakers
            if st.session_state.modal_type in ['participant_metadata', 'metadata']:
                st.session_state.questions_df.loc[question_idx, 'has_speakers'] = False
                st.session_state.questions_df.loc[question_idx, 'session_title'] = ''
            else:
                # Check if this question has speakers
                has_speakers = any(
                    s['question_index'] == question_idx
                    for s in st.session_state.speakers_data
                )
                st.session_state.questions_df.loc[question_idx, 'has_speakers'] = has_speakers
                if has_speakers:
                    st.session_state.questions_df.loc[question_idx, 'session_title'] = st.session_state.modal_display_name.strip()

            # Clear modal state
            clear_modal_state()

            # Close modal by rerunning (modal function completes)
            st.rerun()

    with col2:
        if st.button("Cancel", use_container_width=True):
            # Clear modal state without saving
            clear_modal_state()

            # Close modal by rerunning
            st.rerun()


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="Upload & Edit - Guberna Feedback Digester V2",
    page_icon="📤",
    layout="wide",
)


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================

def init_session_state():
    """Initialize session state variables."""
    if 'uploaded_file_name' not in st.session_state:
        st.session_state.uploaded_file_name = None
    if 'parsed_data' not in st.session_state:
        st.session_state.parsed_data = None
    if 'questions_df' not in st.session_state:
        st.session_state.questions_df = None
    if 'speakers_data' not in st.session_state:
        st.session_state.speakers_data = []
    if 'validation_result' not in st.session_state:
        st.session_state.validation_result = None
    if 'save_success' not in st.session_state:
        st.session_state.save_success = False
    if 'metadata_columns' not in st.session_state:
        st.session_state.metadata_columns = []
    if 'data_quality_warnings' not in st.session_state:
        st.session_state.data_quality_warnings = []
    # Performance optimization: track pending question edits
    if 'pending_question_edits' not in st.session_state:
        st.session_state.pending_question_edits = False
    if 'last_applied_questions_df' not in st.session_state:
        st.session_state.last_applied_questions_df = None


init_session_state()


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def reset_session_state():
    """Reset all session state for new upload."""
    st.session_state.uploaded_file_name = None
    st.session_state.parsed_data = None
    st.session_state.questions_df = None
    st.session_state.speakers_data = []
    st.session_state.validation_result = None
    st.session_state.save_success = False
    st.session_state.metadata_columns = []
    st.session_state.data_quality_warnings = []
    st.session_state.pending_question_edits = False
    st.session_state.last_applied_questions_df = None


def process_uploaded_file(uploaded_file):
    """
    Process uploaded file: validate, parse, and detect questions/speakers.

    Args:
        uploaded_file: Streamlit UploadedFile object

    Returns:
        bool: True if processing succeeded, False otherwise
    """
    try:
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=Path(uploaded_file.name).suffix
        ) as tmp_file:
            tmp_file.write(uploaded_file.getbuffer())
            tmp_path = Path(tmp_file.name)

        # Validate file
        st.session_state.validation_result = validate_upload(tmp_path)

        if not st.session_state.validation_result['valid']:
            # Cleanup temp file
            tmp_path.unlink()
            return False

        # Parse file
        parse_result = parse_excel_file(tmp_path)
        st.session_state.parsed_data = parse_result

        # Detect question types
        all_detections = detect_all_questions(parse_result['dataframe'])

        # Re-validate data quality with question metadata (to filter optional questions)
        from src.utils.validators import validate_data_quality
        quality_result = validate_data_quality(parse_result['dataframe'], all_detections)

        # Update validation result with refined warnings
        if st.session_state.validation_result and quality_result.get('warnings'):
            # Replace data quality warnings with refined ones
            st.session_state.validation_result['warnings'] = [
                w for w in st.session_state.validation_result.get('warnings', [])
                if 'missing values' not in w.lower()  # Remove old missing value warnings
            ] + quality_result['warnings']  # Add refined warnings

            # Store data quality warnings in session state for persistent display
            st.session_state.data_quality_warnings = [
                {'message': w, 'question': 'Various'}
                for w in quality_result.get('warnings', [])
            ]

        # Filter out metadata columns only (keep participant_metadata in main list for now)
        questions_detected = [
            d for d in all_detections
            if d['question_type'] != 'metadata'
        ]
        metadata_columns = [d for d in all_detections if d['question_type'] == 'metadata']

        # Store metadata columns in session state
        st.session_state.metadata_columns = metadata_columns

        # Build questions DataFrame for editing (ALL questions including participant_metadata)
        questions_list = []
        speakers_list = []

        for q_idx, q_data in enumerate(questions_detected):
            # Parse speaker names
            speaker_result = parse_speaker_names(q_data['column_name'])

            # Add question to list (with unique ID for row selection)
            questions_list.append({
                'id': q_idx,  # Unique ID for row selection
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

            # Add speakers to list
            if speaker_result['has_speakers']:
                for speaker_order, speaker_name in enumerate(
                    speaker_result['speakers'], start=1
                ):
                    speakers_list.append({
                        'question_index': q_idx,
                        'question_text': q_data['column_name'],
                        'speaker_name': speaker_name,
                        'speaker_order': speaker_order,
                    })

        st.session_state.questions_df = pd.DataFrame(questions_list)
        st.session_state.speakers_data = speakers_list
        st.session_state.uploaded_file_name = uploaded_file.name

        # Cleanup temp file
        tmp_path.unlink()

        return True

    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        return False


def save_to_database():
    """
    Save parsed data to database.

    Returns:
        bool: True if save succeeded, False otherwise
    """
    try:
        # Parse filename for metadata
        filename_metadata = parse_filename(st.session_state.uploaded_file_name)

        # Insert form
        form_id = insert_form(
            filename=st.session_state.uploaded_file_name,
            event_name=filename_metadata['course_type'],  # Use parsed course type
            event_date=None,
            course_type=filename_metadata['course_type'],  # Use parsed course type
            course_language=None,
            total_responses=st.session_state.parsed_data['total_responses'],
            total_questions=st.session_state.parsed_data['total_questions'],
        )

        # Insert questions and track question IDs
        question_id_map = {}  # Maps column_index to database ID

        for _, row in st.session_state.questions_df.iterrows():
            question_id = insert_question(
                form_id=form_id,
                original_text=row['original_text'],
                display_name=row['display_name'],
                question_type=row['question_type'],
                column_index=row['column_index'],
                session_title=row['session_title'] if row['session_title'] else None,
                question_subtype=(
                    row['question_subtype']
                    if row['question_subtype']
                    else None
                ),
                has_speakers=row['has_speakers'],
                detection_confidence=row['detection_confidence'],
            )
            question_id_map[row['column_index']] = question_id

        # Insert speakers (filter out empty/whitespace-only names)
        for speaker in st.session_state.speakers_data:
            # Skip empty or whitespace-only speaker names
            if not speaker['speaker_name'] or not speaker['speaker_name'].strip():
                continue

            # Get question_id from map using question_index
            question_row = st.session_state.questions_df.iloc[
                speaker['question_index']
            ]
            question_id = question_id_map[question_row['column_index']]

            insert_speaker(
                question_id=question_id,
                speaker_name=speaker['speaker_name'],
                speaker_order=speaker['speaker_order'],
            )

        # Insert responses (bulk)
        insert_responses_bulk(
            form_id=form_id,
            df=st.session_state.parsed_data['dataframe']
        )

        st.session_state.save_success = True
        return True

    except Exception as e:
        st.error(f"Error saving to database: {str(e)}")
        return False


# =============================================================================
# PAGE HEADER
# =============================================================================

st.title("📤 Upload & Edit")

st.markdown("""
Upload your Microsoft Forms export (Excel or CSV) and review the auto-detected
questions and speakers before saving to the database.

**Workflow:**
1. Upload file → 2. Review questions table → 3. Click Edit button to modify questions → 4. Save to database

**Tip:** Each question has an Edit button below the table. Click it to modify the question's display name, type, subtype, and assigned speakers in a popup dialog.

---
""")


# =============================================================================
# PERSISTENT DATA QUALITY WARNINGS
# =============================================================================

# Display persistent data quality warnings
if 'data_quality_warnings' in st.session_state and st.session_state.data_quality_warnings:
    with st.expander(
        f"⚠️ {len(st.session_state.data_quality_warnings)} Data Quality Warning(s)",
        expanded=False
    ):
        st.warning("**Active data quality issues:**")
        for i, warn in enumerate(st.session_state.data_quality_warnings, 1):
            st.warning(f"{i}. {warn.get('message', 'Unknown issue')} (Question: '{warn.get('question', 'N/A')}')")

        if st.button("Clear All Warnings"):
            st.session_state.data_quality_warnings = []
            st.rerun()


# =============================================================================
# STEP 1: FILE UPLOAD
# =============================================================================

st.subheader("Step 1: Upload File")

uploaded_file = st.file_uploader(
    "Choose an Excel (.xlsx) or CSV (.csv) file",
    type=['xlsx', 'csv'],
    help="Upload a Microsoft Forms export file. Maximum size: 200 MB",
)

# Process file when uploaded
if uploaded_file is not None:
    # Check if this is a new file
    if st.session_state.uploaded_file_name != uploaded_file.name:
        reset_session_state()

        with st.spinner("Processing file..."):
            success = process_uploaded_file(uploaded_file)

            if success:
                st.success(
                    f"✅ File processed successfully: {uploaded_file.name}"
                )
            else:
                st.error("❌ File validation failed. Please see errors below.")


# =============================================================================
# STEP 2: DISPLAY VALIDATION RESULTS
# =============================================================================

if st.session_state.validation_result is not None:
    validation = st.session_state.validation_result

    # Display errors
    if validation['errors']:
        st.error("**Validation Errors:**")
        for error in validation['errors']:
            st.error(f"• {error}")

    # Note: Warnings are now consolidated with low confidence warnings
    # and displayed in the questions section below

    # Display file metadata if valid
    if validation['valid'] and st.session_state.parsed_data:
        with st.expander("📋 File Metadata", expanded=False):
            metadata = st.session_state.parsed_data

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Responses", metadata['total_responses'])
            with col2:
                st.metric("Total Questions", metadata['total_questions'])
            with col3:
                st.metric(
                    "File Size",
                    f"{uploaded_file.size / 1024:.1f} KB"
                    if uploaded_file else "N/A"
                )


# =============================================================================
# STEP 3: EDITABLE QUESTIONS TABLE
# =============================================================================

if st.session_state.questions_df is not None:
    st.markdown("---")
    st.subheader("Step 2: Review & Edit Questions")

    st.markdown("""
    Review the auto-detected questions below. **Click an Edit button to modify any question.**

    **Column Guide:**
    - **ID**: Question identifier
    - **Original Text**: Original question text from Excel (read-only)
    - **Display Name**: Name shown in charts/reports (edit via Edit button)
    - **Question Type**: Auto-detected type (edit via Edit button)
    - **Question Subtype**: More specific type (1-5, 1-10, short, long, etc.)
    - **Confidence**: How confident the auto-detection is (0.0-1.0)
    """)

    # Show metadata columns info box
    if st.session_state.metadata_columns:
        with st.expander(
            f"ℹ️ {len(st.session_state.metadata_columns)} System Metadata Column"
            f"{'s' if len(st.session_state.metadata_columns) > 1 else ''} (Auto-Excluded)",
            expanded=False
        ):
            st.info(
                "These Microsoft Forms system columns are automatically "
                "excluded from the questions table below:"
            )
            for col in st.session_state.metadata_columns:
                st.text(f"  • {col['column_name']}")

            st.markdown("---")
            st.caption(
                "**Note:** Participant metadata columns (name, email, company, etc.) "
                "ARE included in the questions table below and can be edited or converted to other types."
            )

    # Show all questions in the table (including participant_metadata)
    # Table is read-only - editing happens in modal dialogs
    questions_to_display = st.session_state.questions_df.copy()

    # Create read-only DataFrame
    st.dataframe(
        questions_to_display[
            [
                'id',
                'original_text',
                'display_name',
                'question_type',
                'question_subtype',
                'detection_confidence',
            ]
        ],
        column_config={
            'id': st.column_config.NumberColumn(
                'ID',
                help="Question identifier",
                width='small',
            ),
            'original_text': st.column_config.TextColumn(
                'Original Text',
                help="Original question text from Excel file",
                width='large',
            ),
            'display_name': st.column_config.TextColumn(
                'Display Name',
                help="Name shown in charts/reports (click Edit to modify)",
                width='large',
            ),
            'question_type': st.column_config.TextColumn(
                'Question Type',
                help="Auto-detected type (click Edit to modify)",
                width='medium',
            ),
            'question_subtype': st.column_config.TextColumn(
                'Subtype',
                help="Specific type variant (click Edit to modify)",
                width='small',
            ),
            'detection_confidence': st.column_config.NumberColumn(
                'Confidence',
                help="Detection confidence (0.00-1.00)",
                format="%.2f",
                width='small',
            ),
        },
        hide_index=True,
        use_container_width=True,
        key='questions_editor',
    )

    # Add Edit buttons in a separate section
    st.markdown("#### Actions")
    st.caption("Click 'Edit' to modify question properties and speakers")

    # Create columns for edit buttons (5 buttons per row)
    num_questions = len(questions_to_display)
    num_cols = 5

    for row_start in range(0, num_questions, num_cols):
        cols = st.columns(num_cols)
        for col_idx, global_idx in enumerate(range(row_start, min(row_start + num_cols, num_questions))):
            question = questions_to_display.iloc[global_idx]
            with cols[col_idx]:
                button_label = f"✏️ Edit Q{question['id']}"
                if st.button(button_label, key=f"edit_btn_{question['id']}", use_container_width=True):
                    # Initialize modal state and open modal
                    init_modal_state_for_question(question['id'])
                    edit_question_modal(question['id'])

    # =========================================================================
    # BATCH 4: TYPE/SUBTYPE VALIDATION & MANAGEMENT
    # =========================================================================

    # Helper function: Validate if subtype is valid for question type
    def validate_subtype(question_type: str, subtype: str) -> bool:
        """Check if subtype is valid for question type."""
        if not subtype or subtype == '':
            return True  # Empty is always valid

        valid_subtypes = {
            'rating': ['1-5', '1-10'],
            'likert': ['2-point', '3-point', '4-point', '5-point', '6-point',
                       '7-point', '8-point', '9-point', '10-point'],
            'nps': ['0-5', '0-10'],
            'text': ['short', 'long'],
            'participant_metadata': ['name', 'email', 'company', 'phone', 'language',
                                    'firstname', 'lastname', 'first_and_lastname',
                                    'id', 'start_time', 'completion_time',
                                    'last_edit_time', 'n/a'],
            'choice': ['single'],
            'yes_no': [],
            'multi_select': [],
            'date': [],
        }

        allowed = valid_subtypes.get(question_type, [])
        return subtype in allowed

    # Validate all subtypes (show warnings but don't block)
    subtype_warnings = []
    for idx, row in st.session_state.questions_df.iterrows():
        if not validate_subtype(row['question_type'], row['question_subtype']):
            question_preview = row['original_text'][:50] + ('...' if len(row['original_text']) > 50 else '')
            subtype_warnings.append(
                f"Unusual subtype '{row['question_subtype']}' for type '{row['question_type']}' "
                f"(question: '{question_preview}')"
            )

    if subtype_warnings:
        with st.expander("⚠️ Subtype Validation Warnings", expanded=True):
            st.warning("**The following subtypes may be invalid:**")
            for warning in subtype_warnings:
                st.warning(f"• {warning}")
            st.info("These warnings won't prevent saving, but please review before proceeding to analysis.")

    # Collect all warnings (validation + low confidence)
    all_warnings = []

    # Add validation warnings if any
    if (st.session_state.validation_result and
        st.session_state.validation_result.get('warnings')):
        all_warnings.extend(st.session_state.validation_result['warnings'])

    # Add low confidence warnings
    low_confidence = st.session_state.questions_df[
        st.session_state.questions_df['detection_confidence'] < 0.7
    ]

    if not low_confidence.empty:
        for _, row in low_confidence.iterrows():
            question_preview = (
                row['original_text'][:50] + '...'
                if len(row['original_text']) > 50
                else row['original_text']
            )
            all_warnings.append(
                f"Low confidence ({row['detection_confidence']:.0%}) for "
                f"question: '{question_preview}'"
            )

    # Display all warnings in consolidated expander
    if all_warnings:
        with st.expander(
            f"⚠️ {len(all_warnings)} Warning"
            f"{'s' if len(all_warnings) > 1 else ''}",
            expanded=False
        ):
            for i, warning in enumerate(all_warnings, 1):
                st.warning(f"{i}. {warning}")


# =============================================================================
# STEP 4: EDITABLE SPEAKERS TABLE
# =============================================================================

if st.session_state.speakers_data:
    st.markdown("---")
    st.subheader("Step 3: Review & Edit Speakers")

    st.markdown("""
    Speakers were auto-extracted from question text (pattern: "Session (Speaker1 & Speaker2)").
    You can edit speaker names below.
    """)

    # Convert speakers list to DataFrame
    speakers_df = pd.DataFrame(st.session_state.speakers_data)

    # Create editable DataFrame
    edited_speakers_df = st.data_editor(
        speakers_df[['question_text', 'speaker_name', 'speaker_order']],
        column_config={
            'question_text': st.column_config.TextColumn(
                'Question',
                help="Question this speaker is associated with",
                disabled=True,
                width='large',
            ),
            'speaker_name': st.column_config.TextColumn(
                'Speaker Name ✏️',
                help="Edit speaker name",
                max_chars=100,
                width='medium',
            ),
            'speaker_order': st.column_config.NumberColumn(
                'Order',
                help="Speaker order (1, 2, 3, ...)",
                disabled=True,
                width='small',
            ),
        },
        hide_index=True,
        use_container_width=True,
        num_rows="dynamic",  # Allow add/remove rows
        key='speakers_editor',
    )

    # Update session state with edited speakers
    st.session_state.speakers_data = edited_speakers_df.to_dict('records')

    # Add question_index back (it was removed for display)
    for i, speaker in enumerate(st.session_state.speakers_data):
        if i < len(speakers_df):
            speaker['question_index'] = speakers_df.iloc[i]['question_index']

elif st.session_state.questions_df is not None:
    st.markdown("---")
    st.subheader("Step 3: Review & Edit Speakers")
    st.info("No speakers detected in this form.")


# =============================================================================
# NOTE: Manual speaker assignment is integrated in the modal edit dialog
# Click "Edit" buttons above to modify speakers for each question
# =============================================================================


# =============================================================================
# STEP 4: RESPONSES PREVIEW
# =============================================================================

if st.session_state.parsed_data is not None:
    st.markdown("---")
    st.subheader("Step 3: Preview Responses")

    with st.expander("👥 View Sample Responses", expanded=False):
        st.markdown("""
        Preview the first 5 responses from the uploaded file.
        All responses will be saved to the database.
        """)

        df_preview = st.session_state.parsed_data['dataframe'].head(5)
        st.dataframe(df_preview, use_container_width=True)


# =============================================================================
# STEP 5: SAVE TO DATABASE
# =============================================================================

if st.session_state.questions_df is not None:
    st.markdown("---")
    st.subheader("Step 4: Save to Database")

    # Check if already saved
    if st.session_state.save_success:
        st.success("✅ Data has been saved to database!")
        st.info("You can now view the analysis on the **Analysis** page.")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Upload Another File", type="secondary"):
                reset_session_state()
                st.rerun()
        with col2:
            st.markdown(
                "[Go to Analysis Page →](http://localhost:8501/Analysis)",
                unsafe_allow_html=True
            )
    else:
        # Show save button
        st.markdown("""
        Review your edits above, then click **Save to Database** to store the data.
        This will create:
        - 1 form record
        - {} question records
        - {} speaker records
        - {} response records
        """.format(
            len(st.session_state.questions_df),
            len(st.session_state.speakers_data),
            st.session_state.parsed_data['total_responses'],
        ))

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button(
                "💾 Save to Database",
                type="primary",
                use_container_width=True,
            ):
                with st.spinner("Saving to database..."):
                    success = save_to_database()

                    if success:
                        st.rerun()


# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")
st.caption("Upload & Edit Page | Guberna Feedback Digester V2")
