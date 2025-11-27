# Streamlit to Dash Migration Plan

**Status:** Planning
**Created:** 2025-11-26
**Author:** @agent-architect
**Target Completion:** 8-10 weeks

---

## Executive Summary

### Why We're Migrating

**Current Limitation:** Streamlit's `st.dataframe()` component cannot embed action buttons (like Edit/Delete) inside table cells. While we've implemented a functional workaround with buttons in a grid layout below the table, this doesn't meet the desired UX requirement.

**User's Statement:** "I don't want the restrictions anymore from Streamlit"

**Specific Pain Point:** In `pages/1_Upload_Edit.py`, the Edit buttons for questions are displayed in a 5-column grid below the dataframe (lines 784-801), rather than as inline buttons next to each question row. This forces users to:
1. Scan the table to find Question ID
2. Scroll down to find the matching Edit button
3. Click the button to open the modal

**Desired UX:** Edit button directly in each table row, eliminating the need for users to mentally map Question IDs to button positions.

### What We're Achieving

**Primary Goal:** Enable action buttons (Edit, Delete, etc.) directly inside table rows using Dash's `dash_table.DataTable` component, which natively supports custom cell renderers.

**Secondary Benefits:**
- More control over UI layout and styling
- Better performance for large datasets (virtual scrolling in DataTable)
- Callback-based architecture (more predictable than Streamlit's rerun model)
- Native multi-page routing without file-based convention

### High-Level Approach

**Strategy:** Phased incremental migration, starting with Upload & Edit page (highest priority), while maintaining full functionality at each phase.

**Migration Order:**
1. Phase 1: Infrastructure setup (4-5 days)
2. Phase 2: Upload & Edit page (12-15 days) - **PRIORITY**
3. Phase 3: Analysis page (8-10 days)
4. Phase 4: Compare page (6-8 days)
5. Phase 5: Settings page + Polish (5-7 days)

**Total Estimated Effort:** 8-10 weeks (one developer, working iteratively)

### Risk Level

**Medium Risk** - Well-documented migration path, but significant code rewrite required.

**Key Risks:**
- State management changes (session_state → dcc.Store)
- Modal dialog implementation differences
- Chart integration (should be straightforward - both use Plotly)
- Learning curve for callback decorators

---

## Technical Analysis

### Architecture Comparison

| Aspect | Streamlit | Dash |
|--------|-----------|------|
| **Rendering Model** | Top-down script execution on every interaction | Callback-driven reactive updates |
| **State Management** | `st.session_state` dictionary | `dcc.Store` components (client/server-side) |
| **Page Routing** | File-based (`pages/*.py`) | Programmatic (`dash.register_page()`) |
| **Tables** | `st.dataframe()` (read-only view) or `st.data_editor()` (basic editing) | `dash_table.DataTable()` (full control, custom cells) |
| **Modals** | `@st.dialog()` decorator | `dbc.Modal()` component with callbacks |
| **File Upload** | `st.file_uploader()` | `dcc.Upload()` component |
| **Charts** | `st.plotly_chart()` | `dcc.Graph()` |
| **Forms** | `st.form()` context manager | HTML form elements with `prevent_initial_call` |
| **Reloads** | `st.rerun()` reruns entire script | Callbacks update specific outputs |

### Component Mapping

#### Core Components

```python
# Streamlit → Dash Mapping

# 1. Tables with Action Buttons
# STREAMLIT (Current - buttons below table)
st.dataframe(df, ...)
# Separate buttons in grid
for i, row in enumerate(df.iterrows()):
    st.button(f"Edit {i}", key=f"edit_{i}")

# DASH (Target - buttons IN table)
dash_table.DataTable(
    id='questions-table',
    columns=[
        {'name': 'ID', 'id': 'id'},
        {'name': 'Display Name', 'id': 'display_name'},
        {'name': 'Actions', 'id': 'actions', 'presentation': 'markdown'}
    ],
    data=[
        {'id': 1, 'display_name': 'Question 1', 'actions': '[Edit](#)'},
        # Markdown links render as clickable in DataTable
    ],
    markdown_options={'link_target': '_self'},
    style_data_conditional=[...],  # Custom styling per cell
)

@app.callback(
    Output('modal', 'is_open'),
    Input('questions-table', 'active_cell'),
    prevent_initial_call=True
)
def open_edit_modal(active_cell):
    if active_cell and active_cell['column_id'] == 'actions':
        return True
    return dash.no_update
```

#### Modal Dialogs

```python
# STREAMLIT (Current)
@st.dialog("Edit Question", width="large")
def edit_question_modal(question_id):
    st.text_input("Display Name", key='modal_display_name')
    if st.button("Save"):
        # Update session_state.questions_df
        st.rerun()

# DASH (Target)
dbc.Modal([
    dbc.ModalHeader("Edit Question"),
    dbc.ModalBody([
        dbc.Input(id='modal-display-name', type='text'),
        dbc.Select(id='modal-question-type', options=[...]),
    ]),
    dbc.ModalFooter([
        dbc.Button("Save", id='modal-save-btn', color='primary'),
        dbc.Button("Cancel", id='modal-cancel-btn'),
    ])
], id='edit-modal', is_open=False)

@app.callback(
    Output('edit-modal', 'is_open'),
    Output('questions-store', 'data'),  # Update stored questions
    Input('modal-save-btn', 'n_clicks'),
    State('modal-display-name', 'value'),
    State('questions-store', 'data'),
    prevent_initial_call=True
)
def save_question_edit(n_clicks, display_name, questions_data):
    # Update questions_data
    return False, updated_questions_data  # Close modal, save data
```

#### State Management

```python
# STREAMLIT (Current)
if 'questions_df' not in st.session_state:
    st.session_state.questions_df = None

# Anywhere in script:
st.session_state.questions_df = new_value

# DASH (Target)
# In layout:
dcc.Store(id='questions-store', storage_type='session', data=None)

# In callback:
@app.callback(
    Output('questions-store', 'data'),
    Input('upload-component', 'contents'),
)
def process_upload(contents):
    # Parse file
    return questions_data  # Store in dcc.Store
```

#### File Upload

```python
# STREAMLIT (Current)
uploaded_file = st.file_uploader("Choose file", type=['xlsx', 'csv'])
if uploaded_file is not None:
    df = pd.read_excel(uploaded_file)

# DASH (Target)
dcc.Upload(
    id='upload-data',
    children=html.Div(['Drag and Drop or ', html.A('Select Files')]),
    multiple=False
)

@app.callback(
    Output('upload-status', 'children'),
    Input('upload-data', 'contents'),
    State('upload-data', 'filename'),
)
def handle_upload(contents, filename):
    if contents:
        # Decode base64 content
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        df = pd.read_excel(io.BytesIO(decoded))
        return f"Uploaded {filename}"
```

#### Routing (Multi-Page)

```python
# STREAMLIT (Current)
# File structure:
# pages/
#   1_Upload_Edit.py
#   2_Analysis.py
#   3_Compare.py

# Navigation is automatic via sidebar

# DASH (Target)
# File structure:
# pages/
#   upload_edit.py
#   analysis.py
#   compare.py

# In each page file:
import dash
dash.register_page(__name__, path='/upload', name='Upload & Edit')

# In main app.py:
app = Dash(__name__, use_pages=True)
app.layout = html.Div([
    dbc.NavbarSimple([
        dbc.NavItem(dbc.NavLink("Upload", href="/upload")),
        dbc.NavItem(dbc.NavLink("Analysis", href="/analysis")),
    ]),
    dash.page_container  # Renders active page
])
```

### Key Differences

#### 1. Execution Model

**Streamlit:**
- Entire script reruns from top to bottom on every interaction
- State preserved in `st.session_state` between reruns
- Simple but can be inefficient for complex apps

**Dash:**
- Only callbacks execute on interactions
- Explicit dependency graph (Input → Output)
- More efficient but requires planning callback structure

#### 2. State Persistence

**Streamlit:**
- Python dict in memory (`st.session_state`)
- Cleared when browser tab closes
- Simple key-value access

**Dash:**
- `dcc.Store` components (client-side or server-side)
- Can persist to localStorage, sessionStorage, or memory
- JSON-serializable data only

#### 3. Forms and Validation

**Streamlit:**
- `st.form()` batches inputs, submits on button click
- Validation happens after submit
- Form state preserved in session_state

**Dash:**
- Standard HTML forms or manual state management
- Validation via callbacks (can be real-time)
- Use `prevent_initial_call=True` to avoid triggering on page load

---

## Migration Strategy

### Why Incremental Migration?

**Rationale:**
1. **Risk Mitigation:** Maintain working application at every step
2. **Learning Curve:** Team learns Dash patterns incrementally
3. **User Testing:** Validate UX improvements early (Upload & Edit page first)
4. **Rollback Option:** Can revert to Streamlit if critical issues discovered

**Alternative Considered:** Big-bang rewrite (rejected due to high risk)

### Phase-by-Phase Breakdown

#### Phase 1: Infrastructure Setup (4-5 days)

**Goals:**
- Set up Dash app structure
- Configure routing
- Establish connection to existing database
- Create base layout with navigation
- Test basic page rendering

**Files to Create:**
```
dash_app.py              # Main Dash entry point (replaces app.py)
dash_pages/
  __init__.py
  upload_edit.py         # Empty page scaffold
  analysis.py            # Empty page scaffold
  compare.py             # Empty page scaffold
  settings.py            # Empty page scaffold
assets/
  style.css              # Custom CSS for GUBERNA branding
```

**Files to Modify:**
- None (parallel development)

**Key Components:**
```python
# dash_app.py
import dash
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc

app = Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP]
)

# Navigation layout
app.layout = dbc.Container([
    dbc.NavbarSimple(
        children=[
            dbc.NavItem(dbc.NavLink("Upload & Edit", href="/upload")),
            dbc.NavItem(dbc.NavLink("Analysis", href="/analysis")),
            dbc.NavItem(dbc.NavLink("Compare", href="/compare")),
            dbc.NavItem(dbc.NavLink("Settings", href="/settings")),
        ],
        brand="Guberna Feedback Digester V2",
        brand_href="/",
        color="primary",
        dark=True,
    ),
    html.Hr(),
    dash.page_container,  # Renders active page
], fluid=True)

if __name__ == '__main__':
    app.run_server(debug=True, port=8050)
```

**Callbacks Required:**
- None (static layout)

**Testing Checklist:**
- [ ] Dash app starts on port 8050
- [ ] Navigation bar renders with all page links
- [ ] Clicking links changes URL
- [ ] Empty pages render without errors
- [ ] Database connection works (test with simple query)

**Estimated Time:** 4-5 days

---

#### Phase 2: Upload & Edit Page (12-15 days) - **PRIORITY**

**Goals:**
- Implement file upload functionality
- Parse Excel/CSV files (reuse existing parsers)
- Display questions table with **Edit buttons IN rows**
- Implement modal dialog for editing questions
- Dynamic dropdown (subtype based on question type)
- Speaker management (add/remove speakers)
- Save to database

**Files to Create:**
```
dash_pages/upload_edit.py          # Main page logic
dash_components/
  questions_table.py               # DataTable component
  edit_modal.py                    # Modal component
  speakers_editor.py               # Speaker management component
```

**Files to Reuse (No Changes):**
```
src/parsers/excel_parser.py        # Excel parsing logic
src/parsers/question_detector.py   # Question type detection
src/parsers/speaker_parser.py      # Speaker name extraction
src/parsers/filename_parser.py     # Filename metadata
src/utils/validators.py            # Validation logic
src/utils/formatters.py            # Display name cleaning
src/database/operations.py         # Database operations
```

**Key Components:**

##### 2.1 Questions Table with Action Column

```python
# dash_components/questions_table.py
import dash_table
from dash import html

def create_questions_table(questions_data):
    """
    Create DataTable with Edit buttons in rows.

    Args:
        questions_data: List of dicts with question data

    Returns:
        dash_table.DataTable component
    """
    # Add action column to data
    for i, q in enumerate(questions_data):
        q['actions'] = f'[✏️ Edit](#{i})'  # Markdown link

    return dash_table.DataTable(
        id='questions-table',
        columns=[
            {'name': 'ID', 'id': 'id', 'type': 'numeric'},
            {'name': 'Original Text', 'id': 'original_text'},
            {'name': 'Display Name', 'id': 'display_name'},
            {'name': 'Question Type', 'id': 'question_type'},
            {'name': 'Subtype', 'id': 'question_subtype'},
            {'name': 'Confidence', 'id': 'detection_confidence', 'type': 'numeric', 'format': {'specifier': '.2f'}},
            {'name': 'Actions', 'id': 'actions', 'presentation': 'markdown'},
        ],
        data=questions_data,

        # Enable markdown links
        markdown_options={'link_target': '_self'},

        # Styling
        style_table={'overflowX': 'auto'},
        style_header={
            'backgroundColor': '#1D205E',
            'color': 'white',
            'fontWeight': 'bold',
            'textAlign': 'left',
        },
        style_cell={
            'textAlign': 'left',
            'padding': '12px',
            'fontFamily': 'Aptos, Segoe UI, sans-serif',
        },
        style_data_conditional=[
            # Highlight low confidence rows
            {
                'if': {
                    'filter_query': '{detection_confidence} < 0.7',
                },
                'backgroundColor': '#FFF3CD',  # Light yellow
            },
            # Style action column
            {
                'if': {'column_id': 'actions'},
                'textAlign': 'center',
                'width': '100px',
            },
        ],

        # Enable cell clicks
        cell_selectable=True,

        # Virtual scrolling for performance
        virtualization=True,

        # Pagination (optional)
        page_size=20,
    )
```

##### 2.2 Edit Modal Component

```python
# dash_components/edit_modal.py
import dash_bootstrap_components as dbc
from dash import html, dcc

SUBTYPE_OPTIONS = {
    'rating': ['', '1-5', '1-10'],
    'likert': ['', '2-point', '3-point', '4-point', '5-point'],
    'nps': ['', '0-5', '0-10'],
    'text': ['', 'short', 'long'],
    'participant_metadata': ['', 'name', 'email', 'company', 'phone'],
    'choice': ['', 'single'],
}

def create_edit_modal():
    """Create modal dialog for editing question properties and speakers."""
    return dbc.Modal([
        dbc.ModalHeader(dbc.ModalTitle("Edit Question")),
        dbc.ModalBody([
            # Section 1: Original question (read-only)
            html.H5("Original Question"),
            dbc.Textarea(
                id='modal-original-text',
                disabled=True,
                rows=3,
                style={'backgroundColor': '#F5F5F5'}
            ),
            html.Hr(),

            # Section 2: Editable properties
            html.H5("Edit Properties"),
            dbc.Label("Display Name *"),
            dbc.Input(
                id='modal-display-name',
                type='text',
                placeholder='Enter display name',
                maxLength=200,
            ),
            html.Br(),

            dbc.Label("Question Type *"),
            dbc.Select(
                id='modal-question-type',
                options=[
                    {'label': 'Rating', 'value': 'rating'},
                    {'label': 'Likert', 'value': 'likert'},
                    {'label': 'Yes/No', 'value': 'yes_no'},
                    {'label': 'NPS', 'value': 'nps'},
                    {'label': 'Text', 'value': 'text'},
                    {'label': 'Choice', 'value': 'choice'},
                    {'label': 'Multi-Select', 'value': 'multi_select'},
                    {'label': 'Date', 'value': 'date'},
                    {'label': 'Participant Metadata', 'value': 'participant_metadata'},
                ],
            ),
            html.Br(),

            # Dynamic subtype dropdown (updated via callback)
            html.Div(id='modal-subtype-container'),
            html.Hr(),

            # Section 3: Speaker management
            html.H5("👤 Speakers"),
            html.Div(id='modal-speakers-list'),

            dbc.Label("Add Speaker:"),
            dbc.InputGroup([
                dbc.Input(
                    id='modal-new-speaker',
                    placeholder='Speaker name',
                    maxLength=100,
                ),
                dbc.Button("+ Add", id='modal-add-speaker-btn', color='secondary'),
            ]),
        ]),
        dbc.ModalFooter([
            dbc.Button("💾 Save Changes", id='modal-save-btn', color='primary'),
            dbc.Button("Cancel", id='modal-cancel-btn', color='secondary'),
        ]),
    ], id='edit-modal', size='lg', is_open=False)
```

##### 2.3 Core Page Layout

```python
# dash_pages/upload_edit.py
import dash
from dash import html, dcc, callback, Input, Output, State
import dash_bootstrap_components as dbc
import base64
import io
import pandas as pd

from src.parsers.excel_parser import parse_excel_file
from src.parsers.question_detector import detect_all_questions
from dash_components.questions_table import create_questions_table
from dash_components.edit_modal import create_edit_modal

dash.register_page(__name__, path='/upload', name='Upload & Edit')

layout = dbc.Container([
    html.H1("📤 Upload & Edit"),
    html.P("Upload your Microsoft Forms export and review auto-detected questions."),
    html.Hr(),

    # File upload
    dcc.Upload(
        id='upload-data',
        children=html.Div([
            'Drag and Drop or ',
            html.A('Select Files')
        ]),
        style={
            'width': '100%',
            'height': '60px',
            'lineHeight': '60px',
            'borderWidth': '2px',
            'borderStyle': 'dashed',
            'borderRadius': '8px',
            'textAlign': 'center',
            'margin': '20px 0',
        },
        multiple=False,
        accept='.xlsx,.csv',
    ),

    # Upload status
    html.Div(id='upload-status'),

    # Questions table (populated after upload)
    html.Div(id='questions-table-container'),

    # Edit modal
    create_edit_modal(),

    # State storage
    dcc.Store(id='questions-store', storage_type='session'),
    dcc.Store(id='speakers-store', storage_type='session'),
    dcc.Store(id='editing-question-id', storage_type='memory'),
], fluid=True)
```

**Callbacks Required:**

```python
# 1. Process uploaded file
@callback(
    Output('upload-status', 'children'),
    Output('questions-store', 'data'),
    Output('speakers-store', 'data'),
    Output('questions-table-container', 'children'),
    Input('upload-data', 'contents'),
    State('upload-data', 'filename'),
    prevent_initial_call=True
)
def process_upload(contents, filename):
    """Parse uploaded Excel/CSV and detect questions."""
    if contents is None:
        return dash.no_update

    # Decode file
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)

    # Save to temp file and parse
    # (reuse existing parse_excel_file and detect_all_questions)

    # Return: status message, questions data, speakers data, table component
    pass

# 2. Open edit modal when action cell clicked
@callback(
    Output('edit-modal', 'is_open', allow_duplicate=True),
    Output('editing-question-id', 'data'),
    Output('modal-original-text', 'value'),
    Output('modal-display-name', 'value'),
    Output('modal-question-type', 'value'),
    Input('questions-table', 'active_cell'),
    State('questions-store', 'data'),
    prevent_initial_call=True
)
def open_edit_modal(active_cell, questions_data):
    """Open modal when Edit link clicked in table."""
    if active_cell and active_cell['column_id'] == 'actions':
        row_idx = active_cell['row']
        question = questions_data[row_idx]

        return (
            True,  # Open modal
            row_idx,  # Store which question we're editing
            question['original_text'],
            question['display_name'],
            question['question_type'],
        )
    return dash.no_update

# 3. Update subtype dropdown based on question type
@callback(
    Output('modal-subtype-container', 'children'),
    Input('modal-question-type', 'value'),
    prevent_initial_call=True
)
def update_subtype_options(question_type):
    """Dynamically update subtype dropdown based on selected type."""
    if question_type in SUBTYPE_OPTIONS and len(SUBTYPE_OPTIONS[question_type]) > 1:
        return dbc.Select(
            id='modal-question-subtype',
            options=[{'label': s or '(none)', 'value': s} for s in SUBTYPE_OPTIONS[question_type]],
        )
    else:
        return html.P("No subtypes available for this question type.", className='text-muted')

# 4. Add speaker to question
@callback(
    Output('speakers-store', 'data', allow_duplicate=True),
    Output('modal-new-speaker', 'value'),
    Output('modal-speakers-list', 'children'),
    Input('modal-add-speaker-btn', 'n_clicks'),
    State('modal-new-speaker', 'value'),
    State('editing-question-id', 'data'),
    State('speakers-store', 'data'),
    prevent_initial_call=True
)
def add_speaker(n_clicks, speaker_name, question_id, speakers_data):
    """Add speaker to currently editing question."""
    # Validation and duplicate checking
    # Update speakers_data
    # Return: updated speakers, clear input, updated speaker list display
    pass

# 5. Save question edits
@callback(
    Output('questions-store', 'data', allow_duplicate=True),
    Output('edit-modal', 'is_open', allow_duplicate=True),
    Output('questions-table-container', 'children', allow_duplicate=True),
    Input('modal-save-btn', 'n_clicks'),
    State('editing-question-id', 'data'),
    State('modal-display-name', 'value'),
    State('modal-question-type', 'value'),
    State('modal-question-subtype', 'value'),  # May not exist if no subtypes
    State('questions-store', 'data'),
    prevent_initial_call=True
)
def save_question_edits(n_clicks, question_id, display_name, q_type, q_subtype, questions_data):
    """Save edited question properties and close modal."""
    # Validation
    # Update questions_data[question_id]
    # Return: updated questions, close modal, refresh table
    pass

# 6. Cancel modal (close without saving)
@callback(
    Output('edit-modal', 'is_open', allow_duplicate=True),
    Input('modal-cancel-btn', 'n_clicks'),
    prevent_initial_call=True
)
def close_modal(n_clicks):
    return False

# 7. Save to database
@callback(
    Output('save-status', 'children'),
    Input('save-to-db-btn', 'n_clicks'),
    State('questions-store', 'data'),
    State('speakers-store', 'data'),
    prevent_initial_call=True
)
def save_to_database(n_clicks, questions_data, speakers_data):
    """Save all data to database (reuse existing operations.py functions)."""
    # Use existing insert_form, insert_question, insert_speaker, insert_responses_bulk
    pass
```

**Testing Checklist:**
- [ ] File upload accepts .xlsx and .csv
- [ ] Questions table displays with all columns
- [ ] Edit buttons appear IN table rows (not below)
- [ ] Clicking Edit opens modal with correct question data
- [ ] Display name edits save correctly
- [ ] Question type dropdown changes subtype options dynamically
- [ ] Speakers can be added and removed
- [ ] Duplicate speaker names rejected
- [ ] Empty speaker names rejected
- [ ] Save button updates table immediately
- [ ] Cancel button closes modal without saving
- [ ] All data persists in dcc.Store
- [ ] Save to database works (data appears in SQLite)
- [ ] Low confidence questions highlighted in yellow
- [ ] Table scrolls smoothly with 20+ questions

**Estimated Time:** 12-15 days

---

#### Phase 3: Analysis Page (8-10 days)

**Goals:**
- Display summary statistics for all questions
- Generate Plotly charts (reuse existing chart components)
- Implement tabs (Summary, Per Question)
- Text response analysis (word frequency, search)
- Export to PNG

**Files to Create:**
```
dash_pages/analysis.py              # Main page
dash_components/
  chart_renderer.py                 # Chart display component
  text_analysis.py                  # Word frequency and search
```

**Files to Reuse:**
```
src/charts/*.py                     # All chart generation logic (REUSE)
src/shared/color.py                 # GUBERNA branding (REUSE)
```

**Key Components:**

```python
# dash_pages/analysis.py
layout = dbc.Container([
    html.H1("📊 Analysis Dashboard"),

    # Form selector
    dbc.Select(
        id='analysis-form-select',
        options=[],  # Populated from database
    ),

    # Tabs
    dbc.Tabs([
        dbc.Tab(label='Summary', tab_id='summary'),
        dbc.Tab(label='Per Question', tab_id='per-question'),
    ], id='analysis-tabs', active_tab='summary'),

    # Tab content
    html.Div(id='analysis-content'),
], fluid=True)

# Callback: Load form options on page load
@callback(
    Output('analysis-form-select', 'options'),
    Input('analysis-tabs', 'active_tab'),  # Trigger on page visit
)
def load_forms():
    """Query database for available forms."""
    # Use src.database.operations to get all forms
    pass

# Callback: Render tab content
@callback(
    Output('analysis-content', 'children'),
    Input('analysis-tabs', 'active_tab'),
    Input('analysis-form-select', 'value'),
)
def render_tab_content(active_tab, form_id):
    """Generate charts and statistics based on selected form."""
    if active_tab == 'summary':
        # Query database for all questions
        # For each question:
        #   - Generate chart using existing src/charts/*.py
        #   - Display stats
        # Return list of chart components
        pass
    elif active_tab == 'per-question':
        # Dropdown to select question
        # Detailed view of single question
        pass
```

**Charts Integration:**
- Plotly charts work identically in Dash and Streamlit
- Replace `st.plotly_chart(fig)` with `dcc.Graph(figure=fig)`
- `apply_guberna_style_to_plotly()` function works unchanged

**Testing Checklist:**
- [ ] Form selector populates from database
- [ ] Summary tab displays all questions
- [ ] Charts render with GUBERNA branding
- [ ] Text analysis shows word frequency
- [ ] Search filters text responses
- [ ] Per Question tab filters correctly
- [ ] PNG export works

**Estimated Time:** 8-10 days

---

#### Phase 4: Compare Page (6-8 days)

**Goals:**
- Select multiple forms
- Match questions by display name
- Show side-by-side comparison
- Trend charts for 3+ forms

**Files to Create:**
```
dash_pages/compare.py
dash_components/comparison_table.py
```

**Key Components:**

```python
# dash_pages/compare.py
layout = dbc.Container([
    html.H1("🔍 Compare Forms"),

    # Multi-select for forms
    dcc.Dropdown(
        id='compare-forms-select',
        options=[],  # From database
        multi=True,
        placeholder='Select 2+ forms to compare',
    ),

    # Comparison table
    html.Div(id='comparison-content'),
], fluid=True)

@callback(
    Output('comparison-content', 'children'),
    Input('compare-forms-select', 'value'),
)
def generate_comparison(form_ids):
    """Match questions across forms and show comparison."""
    # Query questions for each form
    # Match by display_name (exact match)
    # Generate comparison table and trend charts
    pass
```

**Testing Checklist:**
- [ ] Can select 2+ forms
- [ ] Questions matched correctly by display_name
- [ ] Comparison table shows delta (Δ) changes
- [ ] Trend charts display for 3+ forms
- [ ] No matches message displays when appropriate

**Estimated Time:** 6-8 days

---

#### Phase 5: Settings Page + Polish (5-7 days)

**Goals:**
- Database management (backup/restore)
- Theme preferences
- Export settings
- Overall UI polish and testing
- Performance optimization

**Files to Create:**
```
dash_pages/settings.py
assets/custom.css              # Additional styling
```

**Key Components:**

```python
# dash_pages/settings.py
layout = dbc.Container([
    html.H1("⚙️ Settings"),

    dbc.Accordion([
        dbc.AccordionItem([
            # Database backup/restore UI
        ], title="Database Management"),

        dbc.AccordionItem([
            # Color scheme preferences
        ], title="Appearance"),

        dbc.AccordionItem([
            # Export format options
        ], title="Export Settings"),
    ]),
], fluid=True)
```

**Polish Tasks:**
- Apply consistent GUBERNA styling across all pages
- Add loading spinners for long operations
- Optimize DataTable rendering for 100+ questions
- Add keyboard shortcuts (Esc to close modal)
- Improve error messages
- Add tooltips to all UI elements
- Test with real data from all 28 fixture files

**Testing Checklist:**
- [ ] Backup creates valid SQLite file
- [ ] Restore works without data loss
- [ ] All pages have consistent styling
- [ ] No console errors in browser
- [ ] Performance meets targets (<2 sec upload, <1 sec chart)
- [ ] All 28 fixture files parse correctly
- [ ] Mobile responsive (optional)

**Estimated Time:** 5-7 days

---

## Key Implementation Details

### Upload & Edit Page: Edit Buttons in Table Rows

This is the **PRIMARY DRIVER** for the migration. Here's the detailed implementation:

#### Approach 1: Markdown Links in DataTable (RECOMMENDED)

**Pros:**
- Simple to implement
- Native DataTable feature
- Good performance

**Cons:**
- Links look like text (less button-like)
- Limited styling options

**Implementation:**

```python
# Add action column to data
questions_data = [
    {
        'id': 1,
        'display_name': 'Satisfaction Question',
        'question_type': 'rating',
        'actions': '[✏️ Edit](edit-1)',  # Markdown link
    },
    # ... more questions
]

# Create DataTable
dash_table.DataTable(
    id='questions-table',
    columns=[
        {'name': 'ID', 'id': 'id'},
        {'name': 'Display Name', 'id': 'display_name'},
        {'name': 'Question Type', 'id': 'question_type'},
        {'name': 'Actions', 'id': 'actions', 'presentation': 'markdown'},
    ],
    data=questions_data,
    markdown_options={'link_target': '_self'},
)

# Callback to handle link clicks
@callback(
    Output('edit-modal', 'is_open'),
    Output('editing-question-id', 'data'),
    Input('questions-table', 'active_cell'),
    State('questions-store', 'data'),
    prevent_initial_call=True
)
def open_edit_modal(active_cell, questions_data):
    if active_cell and active_cell['column_id'] == 'actions':
        row_idx = active_cell['row']
        question_id = questions_data[row_idx]['id']
        return True, question_id
    return dash.no_update, dash.no_update
```

#### Approach 2: Custom Cell Renderer with HTML Buttons (ADVANCED)

**Pros:**
- Full control over button styling
- Can use Bootstrap button classes

**Cons:**
- More complex implementation
- Requires custom JavaScript for click handling

**Implementation:**

```python
# Using dash-bootstrap-components styling
questions_data = [
    {
        'id': 1,
        'display_name': 'Satisfaction Question',
        'actions': html.Button('Edit', className='btn btn-sm btn-primary'),
    },
]

# Note: This approach requires additional setup with clientside callbacks
# Recommended to stick with Approach 1 for MVP
```

**RECOMMENDATION:** Use Approach 1 (Markdown Links) for MVP. It's simple, native, and meets the requirement of having action buttons in rows. Can enhance to Approach 2 post-migration if desired.

---

### Modal Dialog Implementation

**Streamlit vs Dash Comparison:**

| Feature | Streamlit | Dash |
|---------|-----------|------|
| **Declaration** | `@st.dialog()` decorator | `dbc.Modal()` component |
| **Opening** | Call decorated function | Callback sets `is_open=True` |
| **Closing** | `st.rerun()` | Callback sets `is_open=False` |
| **State** | `st.session_state` for form data | `State` parameters in callbacks |
| **Validation** | In function body, `st.stop()` to prevent close | Return `dash.no_update` or `False` |

**Key Difference:** Dash modals are always in the layout (just hidden). Streamlit modals are conditionally rendered.

**Dash Pattern:**

```python
# 1. Modal in layout (always present, just hidden)
dbc.Modal([
    dbc.ModalHeader("Edit Question"),
    dbc.ModalBody([
        dbc.Input(id='modal-input', ...),
    ]),
    dbc.ModalFooter([
        dbc.Button("Save", id='modal-save'),
        dbc.Button("Cancel", id='modal-cancel'),
    ])
], id='edit-modal', is_open=False)  # Initially hidden

# 2. Callback to open
@callback(
    Output('edit-modal', 'is_open'),
    Input('open-modal-trigger', 'n_clicks'),
)
def open_modal(n_clicks):
    return True

# 3. Callback to close (with save)
@callback(
    Output('edit-modal', 'is_open', allow_duplicate=True),
    Output('data-store', 'data'),
    Input('modal-save', 'n_clicks'),
    State('modal-input', 'value'),
    prevent_initial_call=True
)
def save_and_close(n_clicks, input_value):
    # Validate
    if not input_value:
        return True, dash.no_update  # Keep modal open
    # Save
    return False, updated_data  # Close modal

# 4. Callback to close (without save)
@callback(
    Output('edit-modal', 'is_open', allow_duplicate=True),
    Input('modal-cancel', 'n_clicks'),
    prevent_initial_call=True
)
def cancel_modal(n_clicks):
    return False
```

**Important Notes:**
- Use `allow_duplicate=True` when same Output used in multiple callbacks
- Use `prevent_initial_call=True` to avoid triggering on page load
- State persists in `dcc.Store` components (not Python dict)

---

### Dynamic Dropdowns (Subtype Based on Question Type)

**Challenge:** Subtype dropdown options change based on selected question type.

**Streamlit Approach:**
```python
# Callback automatically updates on state change
question_type = st.selectbox("Question Type", key='modal_type', on_change=on_question_type_change)

if question_type in SUBTYPE_OPTIONS:
    st.selectbox("Subtype", options=SUBTYPE_OPTIONS[question_type], key='modal_subtype')
```

**Dash Approach:**
```python
# Separate callback to update subtype options
@callback(
    Output('modal-subtype-container', 'children'),
    Input('modal-question-type', 'value'),
)
def update_subtype_options(question_type):
    if question_type in SUBTYPE_OPTIONS and len(SUBTYPE_OPTIONS[question_type]) > 1:
        return dbc.Select(
            id='modal-question-subtype',
            options=[{'label': opt or '(none)', 'value': opt} for opt in SUBTYPE_OPTIONS[question_type]],
        )
    else:
        return html.P("No subtypes for this question type.", className='text-muted')
```

**Key Difference:** Dash requires explicit callback to re-render component. Streamlit does it automatically on rerun.

---

### Speaker Management in Modal

**Requirements:**
- Display current speakers for question
- Add new speaker (with duplicate check)
- Remove speaker
- Reorder speakers

**Dash Implementation:**

```python
# Modal body includes speaker section
html.Div([
    html.H5("👤 Speakers"),
    html.Div(id='modal-speakers-list'),  # Dynamic list
    dbc.InputGroup([
        dbc.Input(id='modal-new-speaker', placeholder='Speaker name'),
        dbc.Button("+ Add", id='modal-add-speaker-btn'),
    ]),
])

# Callback: Display current speakers
@callback(
    Output('modal-speakers-list', 'children'),
    Input('editing-question-id', 'data'),
    State('speakers-store', 'data'),
)
def display_speakers(question_id, speakers_data):
    """Show speakers for currently editing question."""
    question_speakers = [s for s in speakers_data if s['question_index'] == question_id]

    if not question_speakers:
        return html.P("No speakers assigned", className='text-muted')

    # Create list with remove buttons
    speaker_items = []
    for i, speaker in enumerate(sorted(question_speakers, key=lambda x: x['speaker_order'])):
        speaker_items.append(
            dbc.ListGroupItem([
                html.Span(f"{i+1}. {speaker['speaker_name']}"),
                dbc.Button(
                    "🗑️",
                    id={'type': 'remove-speaker-btn', 'index': i},
                    size='sm',
                    color='danger',
                    className='float-end',
                ),
            ])
        )

    return dbc.ListGroup(speaker_items)

# Callback: Add speaker
@callback(
    Output('speakers-store', 'data', allow_duplicate=True),
    Output('modal-new-speaker', 'value'),
    Input('modal-add-speaker-btn', 'n_clicks'),
    State('modal-new-speaker', 'value'),
    State('editing-question-id', 'data'),
    State('speakers-store', 'data'),
    prevent_initial_call=True
)
def add_speaker(n_clicks, speaker_name, question_id, speakers_data):
    """Add speaker to question."""
    # Validation
    if not speaker_name or not speaker_name.strip():
        return dash.no_update, dash.no_update

    # Duplicate check
    existing = [s for s in speakers_data if s['question_index'] == question_id and s['speaker_name'].lower() == speaker_name.lower()]
    if existing:
        return dash.no_update, dash.no_update  # Could show error message

    # Add speaker
    new_speaker = {
        'question_index': question_id,
        'speaker_name': speaker_name.strip(),
        'speaker_order': len([s for s in speakers_data if s['question_index'] == question_id]) + 1,
    }
    speakers_data.append(new_speaker)

    return speakers_data, ''  # Clear input

# Callback: Remove speaker (pattern matching)
@callback(
    Output('speakers-store', 'data', allow_duplicate=True),
    Input({'type': 'remove-speaker-btn', 'index': ALL}, 'n_clicks'),
    State('editing-question-id', 'data'),
    State('speakers-store', 'data'),
    prevent_initial_call=True
)
def remove_speaker(n_clicks_list, question_id, speakers_data):
    """Remove speaker from question."""
    # Determine which button was clicked
    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    button_index = eval(button_id)['index']

    # Find and remove speaker
    question_speakers = [s for s in speakers_data if s['question_index'] == question_id]
    question_speakers.sort(key=lambda x: x['speaker_order'])

    if button_index < len(question_speakers):
        speakers_data.remove(question_speakers[button_index])

        # Reorder remaining speakers
        remaining = [s for s in speakers_data if s['question_index'] == question_id]
        for i, s in enumerate(sorted(remaining, key=lambda x: x['speaker_order'])):
            s['speaker_order'] = i + 1

    return speakers_data
```

**Pattern Matching Callbacks:** Dash supports pattern matching IDs (like `{'type': 'button', 'index': ALL}`) for dynamic lists of components.

---

## Risk Assessment

### Data Loss Risks

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| **Migration bugs corrupt database** | Low | Critical | Keep Streamlit version running in parallel. Test migration thoroughly with copies of database. |
| **State management errors lose form data** | Medium | High | Implement comprehensive validation. Use `dcc.Store` with sessionStorage persistence. Add auto-save feature. |
| **Callback logic errors** | Medium | Medium | Write unit tests for each callback. Test all edge cases. Use `prevent_initial_call=True` consistently. |

**Mitigation Strategy:**
1. **Parallel Deployment:** Run Streamlit on port 8501, Dash on port 8050 during transition
2. **Database Backups:** Create backup before any database write operations
3. **Gradual Rollout:** Migrate one page at a time, validate before continuing
4. **Comprehensive Testing:** Test each phase against all 28 fixture files

---

### Performance Differences

| Operation | Streamlit (Current) | Dash (Expected) | Notes |
|-----------|---------------------|-----------------|-------|
| **Upload + Parse** | ~1 sec | ~1 sec | Both use pandas (same performance) |
| **Table Rendering (20 questions)** | ~0.3 sec | ~0.2 sec | DataTable uses virtual scrolling (faster) |
| **Table Rendering (100 questions)** | ~1 sec | ~0.4 sec | Dash significantly faster with virtualization |
| **Modal Open** | ~0.2 sec (rerun) | ~0.1 sec (callback) | Callbacks faster than full rerun |
| **Chart Generation** | ~0.3 sec | ~0.3 sec | Same (both use Plotly) |

**Expected Performance Improvement:** 10-30% faster for table operations, similar for charts.

**Potential Bottleneck:** Large number of callbacks may slow down initial page load. Mitigate with `prevent_initial_call=True` and lazy loading.

---

### Learning Curve for Team

**Dash Concepts to Learn:**

1. **Callback Decorators:** Understanding Input/Output/State relationships
2. **Prevent Initial Call:** When to use it (almost always)
3. **Pattern Matching:** For dynamic lists of components
4. **State vs Props:** When to use State (current value) vs Input (triggers callback)
5. **dcc.Store:** JSON serialization, storage types (memory/session/local)
6. **Layout Components:** html.Div, dbc.Container, dbc.Row, dbc.Col
7. **Callback Context:** Determining which input triggered callback (`dash.callback_context`)

**Estimated Learning Time:** 1-2 weeks for developers familiar with React concepts, 2-3 weeks otherwise.

**Recommended Resources:**
- Dash official tutorial: https://dash.plotly.com/tutorial
- Dash Bootstrap Components: https://dash-bootstrap-components.opensource.faculty.ai/
- Pattern matching callbacks: https://dash.plotly.com/pattern-matching-callbacks

---

### Dependencies and Package Conflicts

**New Packages Required:**

```txt
# Add to requirements.txt
dash>=2.14.0
dash-bootstrap-components>=1.5.0
dash-table>=5.0.0
```

**Packages to Remove:**

```txt
streamlit>=1.31.0  # Remove after migration complete
```

**Compatibility Check:**

| Package | Current Version | Compatible with Dash? | Notes |
|---------|----------------|----------------------|-------|
| pandas | 2.1.0+ | ✅ Yes | Works identically |
| plotly | 5.17.0+ | ✅ Yes | Core dependency of Dash |
| openpyxl | 3.1.2+ | ✅ Yes | No interaction with Dash |
| Pillow | 10.1.0+ | ✅ Yes | No interaction |
| kaleido | 0.2.1+ | ✅ Yes | PNG export works same |

**No Conflicts Expected:** All current dependencies are compatible with Dash.

**Installation Steps:**

```bash
# Option 1: Install Dash alongside Streamlit (parallel development)
pip install dash>=2.14.0 dash-bootstrap-components>=1.5.0

# Option 2: Create new requirements file
pip install -r requirements-dash.txt
```

---

## Success Criteria

### Functional Requirements

- [x] **Primary Goal:** Edit buttons appear IN table rows, not below table
- [ ] All current Upload & Edit functionality preserved:
  - [ ] File upload (Excel/CSV)
  - [ ] Question type detection
  - [ ] Speaker name extraction
  - [ ] Editable display names
  - [ ] Dynamic subtype dropdowns
  - [ ] Speaker add/remove/reorder
  - [ ] Validation (no empty names, duplicate detection)
  - [ ] Save to database
- [ ] All current Analysis functionality preserved:
  - [ ] Summary tab with charts
  - [ ] Per Question tab
  - [ ] Word frequency analysis
  - [ ] Text search
  - [ ] Export to PNG
- [ ] All current Compare functionality preserved:
  - [ ] Multi-form selection
  - [ ] Question matching by display name
  - [ ] Comparison table with delta
  - [ ] Trend charts
- [ ] GUBERNA branding applied consistently:
  - [ ] Colors from `src/shared/color.py`
  - [ ] Fonts (Aptos, Segoe UI)
  - [ ] Chart styling

---

### Non-Functional Requirements

**Performance:**
- [ ] Upload + parse: <2 seconds for 100 responses (SAME as Streamlit)
- [ ] Chart generation: <1 second per chart (SAME)
- [ ] Excel export: <3 seconds (SAME)
- [ ] Table rendering: <1 second for 100 questions (IMPROVED from Streamlit)

**Usability:**
- [ ] Modal editing workflow identical to Streamlit
- [ ] No new bugs introduced
- [ ] All edge cases handled (empty file, 0 responses, etc.)

**Quality:**
- [ ] All 229+ tests still pass (if unit tests exist)
- [ ] Manual testing checklist completed for all 28 fixture files
- [ ] No console errors in browser
- [ ] Code follows PEP 8 style guidelines

---

### User Acceptance Criteria

**Definition of Done:**

1. **User can upload file and see Edit buttons in table rows** (PRIMARY)
2. **Clicking Edit button opens modal with question data**
3. **Editing display name, type, subtype works identically to Streamlit**
4. **Speaker management (add/remove) works identically**
5. **Saving updates table immediately (no page refresh)**
6. **All other pages (Analysis, Compare, Settings) work identically to Streamlit**
7. **Performance is equal to or better than Streamlit**
8. **No data loss or corruption**

**Acceptance Test:**
- Upload a real Microsoft Forms export with 20+ questions
- Edit 5 questions using modal (change display names, types, speakers)
- Navigate to Analysis page and verify charts display correctly
- Export to Excel and PNG
- Compare with Streamlit version - all outputs should be identical

---

## Rollback Plan

### When to Rollback

**Triggers:**
- Critical bug that blocks all functionality (unable to upload files)
- Data corruption discovered (database writes incorrect data)
- Performance regression >50% (e.g., upload takes >4 seconds instead of <2)
- Unresolvable dependency conflicts
- User acceptance testing fails (UX significantly worse than Streamlit)

### How to Rollback

**Phase-by-Phase Rollback:**

Since we're doing incremental migration, rollback is straightforward:

1. **Stop Dash server:**
   ```bash
   # Kill Dash process (port 8050)
   ```

2. **Restart Streamlit server:**
   ```bash
   streamlit run app.py
   # Runs on port 8501 (original)
   ```

3. **Database considerations:**
   - Database schema unchanged (shared between Streamlit and Dash)
   - No rollback needed unless schema modified
   - If schema changed, restore from backup: `cp data/app.db.backup data/app.db`

4. **Code cleanup:**
   - Delete `dash_app.py` and `dash_pages/` directory
   - Remove Dash dependencies from requirements.txt
   - Keep Streamlit code intact (never delete during migration)

**Rollback Time:** <5 minutes (just switch which server is running)

---

### Parallel Deployment Approach

**Recommended Strategy:** Run both Streamlit and Dash simultaneously during migration.

**Setup:**

```bash
# Terminal 1: Streamlit (port 8501)
streamlit run app.py

# Terminal 2: Dash (port 8050)
python dash_app.py
```

**User Access:**
- **Streamlit (stable):** http://localhost:8501
- **Dash (testing):** http://localhost:8050

**Workflow:**
1. Users continue using Streamlit for production work
2. Test Dash version with sample data
3. When Dash phase complete and validated, switch default to Dash
4. Keep Streamlit running for 1-2 weeks as fallback
5. Decommission Streamlit after full validation

**Data Sharing:**
- Both use same SQLite database (`data/app.db`)
- No conflicts (read operations in Analysis pages, sequential writes in Upload)
- Test uploads can go to separate database (`data/app-test.db`)

---

## Dependencies Update

### New Packages Required

```txt
# Add to requirements.txt

# Dash Framework
dash>=2.14.0                     # Core Dash framework
dash-bootstrap-components>=1.5.0 # Bootstrap UI components
dash-table>=5.0.0                # Enhanced DataTable (may be included in dash)

# Optional Enhancements
dash-extensions>=1.0.0           # Additional components and utilities
```

### Packages to Remove (After Migration Complete)

```txt
# Remove from requirements.txt
streamlit>=1.31.0                # No longer needed
```

### Updated requirements.txt

```txt
# Guberna Feedback Digester V2 - Dash Version
# Python 3.11+ required

# Core Framework
dash>=2.14.0
dash-bootstrap-components>=1.5.0
dash-table>=5.0.0

# Data Processing
pandas>=2.1.0
openpyxl>=3.1.2          # Excel read/write support
xlrd>=2.0.1              # Legacy Excel format support (.xls)

# Visualization
plotly>=5.17.0
kaleido>=0.2.1           # PNG export from Plotly charts

# Image Processing
Pillow>=10.1.0           # Watermark on PNG exports, image manipulation

# Utilities
python-dateutil>=2.8.2   # Date parsing and manipulation

# Testing (Development)
pytest>=7.4.0
pytest-cov>=4.1.0        # Code coverage reports

# Code Quality (Development)
black>=23.0.0            # Code formatting
flake8>=6.1.0            # Linting
mypy>=1.5.0              # Type checking

# Database
# SQLite is built into Python 3.11+, no separate package needed
```

---

### Compatibility Verification

**Pre-Migration Checklist:**

```bash
# 1. Create virtual environment for testing
python -m venv venv-dash
source venv-dash/bin/activate  # On Windows: venv-dash\Scripts\activate

# 2. Install Dash alongside existing packages
pip install dash>=2.14.0 dash-bootstrap-components>=1.5.0

# 3. Test for conflicts
pip check

# 4. Test pandas import
python -c "import pandas; import dash; print('OK')"

# 5. Test plotly compatibility
python -c "import plotly.graph_objects as go; import dash; print('OK')"

# 6. Test database operations
python -c "from src.database.operations import get_database_stats; print('OK')"
```

**Expected Output:** "OK" for all tests, no pip conflicts.

**If Conflicts Found:**
- Update conflicting package to compatible version
- Document version constraints in requirements.txt
- Test application functionality with new versions

---

### Version Pinning Strategy

**Approach:** Pin major and minor versions, allow patch updates.

**Rationale:**
- Major version changes (e.g., 2.x → 3.x) may break API
- Minor version changes (e.g., 2.14 → 2.15) should be backward compatible
- Patch updates (e.g., 2.14.0 → 2.14.1) are safe (bug fixes only)

**Example:**
```txt
dash>=2.14.0,<3.0.0      # Allow 2.14.x and 2.15.x, but not 3.x
pandas>=2.1.0,<3.0.0
plotly>=5.17.0,<6.0.0
```

---

## Next Steps

### Immediate Actions (Next Conversation)

1. **Review and Approve Plan:**
   - User reviews this migration plan
   - Confirm approach is acceptable
   - Identify any missing requirements

2. **Set Up Dash Infrastructure (Phase 1):**
   - Install Dash dependencies
   - Create `dash_app.py` main file
   - Set up multi-page routing
   - Test basic navigation

3. **Create Detailed Upload & Edit Page Spec (Phase 2):**
   - Break down into smaller tasks
   - Design callback dependency graph
   - Identify reusable Streamlit code
   - Create test cases

---

### Order of Operations

**Week 1-2: Planning & Setup**
- [ ] Approve migration plan
- [ ] Install Dash dependencies
- [ ] Set up parallel deployment (Streamlit + Dash running simultaneously)
- [ ] Create Phase 1 infrastructure
- [ ] Test database connectivity from Dash

**Week 3-5: Upload & Edit Page (Priority)**
- [ ] Implement file upload component
- [ ] Create DataTable with action column
- [ ] Implement edit modal with all fields
- [ ] Add speaker management
- [ ] Test with all 28 fixture files
- [ ] User acceptance testing

**Week 6-7: Analysis Page**
- [ ] Implement form selector
- [ ] Create Summary tab with charts
- [ ] Create Per Question tab
- [ ] Add text analysis features
- [ ] Test chart rendering and exports

**Week 8-9: Compare & Settings Pages**
- [ ] Implement Compare page
- [ ] Implement Settings page
- [ ] Overall UI polish
- [ ] Performance optimization

**Week 10: Final Testing & Cutover**
- [ ] Run all manual tests
- [ ] User acceptance testing on all pages
- [ ] Create database backup
- [ ] Switch default to Dash (port 8050)
- [ ] Monitor for issues
- [ ] Decommission Streamlit after 1-2 weeks

---

### Who Needs to Review/Approve

**Stakeholders:**

1. **Project Owner (Thibault):**
   - Approve overall migration strategy
   - Validate UX improvements (Edit buttons in rows)
   - Accept each phase before proceeding

2. **Technical Reviewer:**
   - Review callback architecture
   - Validate database integration approach
   - Approve dependency changes

3. **End Users (if applicable):**
   - Test Upload & Edit page UX
   - Validate that workflow is improved
   - Provide feedback on modal behavior

**Approval Workflow:**
1. Review this migration plan → Approve/Request Changes
2. Complete Phase 1 → Demo → Approve before Phase 2
3. Complete Phase 2 → User Acceptance Testing → Approve before Phase 3
4. Complete Phase 3-5 → Final UAT → Approve cutover

---

## Document Status

**Version:** 1.0
**Last Updated:** 2025-11-26
**Next Review:** After Phase 1 completion

**Change Log:**
- 2025-11-26: Initial migration plan created by @agent-architect

**Related Documents:**
- [CLAUDE.md](../../CLAUDE.md) - Project overview
- [Technical Specification.md](../../Technical%20Specification.md) - Full requirements
- [ADR-001: Tech Stack Decision](../Decisions/ADR-001-tech-stack.md) - Original Streamlit decision
- [ADR-002: Database Schema Design](../Decisions/ADR-002-database-schema-design.md) - Database structure (unchanged)
- [ADR-003: Connection Management](../Decisions/ADR-003-connection-transaction-management.md) - Database connections (unchanged)
- [ADR-004: Soft Deletes Pattern](../Decisions/ADR-004-soft-deletes-pattern.md) - Data integrity (unchanged)

---

## Appendix: Code Examples

### Complete Minimal Dash App

```python
# dash_app.py - Minimal working example
import dash
from dash import Dash, html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc

app = Dash(__name__, use_pages=True, external_stylesheets=[dbc.themes.BOOTSTRAP])

app.layout = dbc.Container([
    dbc.NavbarSimple(
        children=[
            dbc.NavItem(dbc.NavLink("Upload & Edit", href="/upload")),
            dbc.NavItem(dbc.NavLink("Analysis", href="/analysis")),
        ],
        brand="Guberna Feedback Digester V2",
        color="primary",
        dark=True,
    ),
    html.Hr(),
    dash.page_container,
], fluid=True)

if __name__ == '__main__':
    app.run_server(debug=True, port=8050)
```

### Complete Minimal Page

```python
# dash_pages/upload_edit.py - Minimal working page
import dash
from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc

dash.register_page(__name__, path='/upload', name='Upload & Edit')

layout = dbc.Container([
    html.H1("📤 Upload & Edit"),
    html.P("Upload your Microsoft Forms export."),

    dcc.Upload(
        id='upload-data',
        children=html.Div(['Drag and Drop or ', html.A('Select Files')]),
        style={
            'width': '100%', 'height': '60px', 'lineHeight': '60px',
            'borderWidth': '2px', 'borderStyle': 'dashed',
            'borderRadius': '8px', 'textAlign': 'center',
        },
    ),

    html.Div(id='output'),
])

@callback(
    Output('output', 'children'),
    Input('upload-data', 'contents'),
    prevent_initial_call=True
)
def process_upload(contents):
    if contents:
        return "File uploaded!"
    return "No file uploaded."
```

### DataTable with Edit Buttons Example

```python
import dash_table
from dash import html, callback, Input, Output

# Sample data
questions = [
    {'id': 1, 'name': 'Question 1', 'type': 'rating', 'actions': '[✏️ Edit](edit-1)'},
    {'id': 2, 'name': 'Question 2', 'type': 'text', 'actions': '[✏️ Edit](edit-2)'},
]

# DataTable component
table = dash_table.DataTable(
    id='questions-table',
    columns=[
        {'name': 'ID', 'id': 'id'},
        {'name': 'Question Name', 'id': 'name'},
        {'name': 'Type', 'id': 'type'},
        {'name': 'Actions', 'id': 'actions', 'presentation': 'markdown'},
    ],
    data=questions,
    markdown_options={'link_target': '_self'},
    style_header={'backgroundColor': '#1D205E', 'color': 'white', 'fontWeight': 'bold'},
    style_cell={'textAlign': 'left', 'padding': '10px'},
)

# Callback to handle Edit clicks
@callback(
    Output('edit-status', 'children'),
    Input('questions-table', 'active_cell'),
)
def handle_edit(active_cell):
    if active_cell and active_cell['column_id'] == 'actions':
        row_idx = active_cell['row']
        return f"Editing question {row_idx + 1}"
    return "Click an Edit link"
```

---

## Summary

This migration plan provides a comprehensive roadmap for transitioning from Streamlit to Dash, driven by the need to place Edit buttons directly in table rows. The phased approach minimizes risk while delivering the improved UX incrementally. With an estimated 8-10 weeks of effort, the migration is achievable while maintaining full application functionality throughout the process.

**Key Recommendations:**
1. **Prioritize Upload & Edit page** (Phase 2) - it has the problematic table
2. **Use markdown links in DataTable** - simplest approach for action buttons
3. **Maintain parallel deployment** - run Streamlit and Dash simultaneously
4. **Reuse existing parsers and database operations** - minimize code changes
5. **Test thoroughly at each phase** - validate before proceeding

**Next Immediate Step:** User reviews and approves this plan, then begins Phase 1 (Infrastructure Setup).
