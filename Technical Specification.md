# Technical Specification - Guberna Feedback Digester V2

## 🎯 Project Overview

A web application that analyzes feedback collected from Microsoft Forms after events. Automatically synthesizes participant responses into:
- Satisfaction scores and statistical analysis
- Visual charts and data breakdowns
- Word frequency analysis for open text responses
- Professional reports exportable to Excel and PNG

---

## 🛠️ Technical Stack

### Core Technologies
- **Language:** Python 3.11+
- **Framework:** Streamlit (web app)
- **Excel Parsing:** pandas + openpyxl
- **Data Visualization:** Plotly
- **Database:** SQLite
- **Export:** pandas (Excel), plotly (PNG charts)

### Why These Choices?
- **Streamlit:** Rapid development, built-in UI components, perfect for data apps
- **pandas:** Industry standard for data manipulation, native Excel support
- **Plotly:** Interactive charts, PNG export, Streamlit integration
- **SQLite:** File-based, no server needed, sufficient for scale

---

## 📊 Scale & Performance

### Data Volume
- **Responses per event:** ~100
- **Questions per form:** 5-25
- **Total data points:** ~2,500 per event
- **Processing model:** Batch processing (not real-time)

### Performance Requirements
- Upload + parse: <2 seconds
- Chart generation: <1 second per chart
- Excel export: <3 seconds

**Conclusion:** No performance optimization needed at this scale.

---

## 🧭 Application Structure

### Navigation (Streamlit Multi-page)
```
Sidebar Navigation:
├── 📤 Upload & Edit
├── 📊 Analysis Dashboard
├── 🔍 Compare Forms
└── ⚙️ Settings
```

### Page Details

#### 1. Upload & Edit (Main Entry Point)
**Purpose:** Upload Excel file and edit data before analysis

**Workflow:**
1. User uploads .xlsx/.csv file
2. App auto-parses questions and speakers
3. User sees editable tables:
   - **Questions table:** Edit display names
   - **Speaker tags table:** Edit detected speakers
   - **Responses table:** View only (can delete entire responses)
4. Save to database
5. Navigate to Analysis

**Components:**
- File uploader
- Editable dataframe (st.data_editor)
- Column info tooltips
- Save button

---

#### 2. Analysis Dashboard
**Purpose:** View analysis results with multiple views

**Tabs:**
- **Summary:** All questions with stats + charts in one view
- **Separate Question Overview:** Drill down into individual questions

**Summary Tab Content:**
For each question, display:
- Question text (display name)
- Question type (auto-detected)
- Speaker name(s) (if applicable, else "None")
- Statistics (avg, %, distribution)
- Visual chart (inline)
- Export buttons (PNG, data)

For **text questions**, additionally show:
- Total response count
- Word frequency table (top 20 keywords)
- Search box to filter responses by keyword
- List of all responses (truncated with "show more")

**Separate Question Overview:**
- Filter/search questions by name, type, or speaker
- Detailed view of single question with full statistics
- For text questions: Full responses list with search/filter

---

#### 3. Compare Forms
**Purpose:** Compare same questions across multiple events

**Workflow:**
1. Select 2+ uploaded forms from database
2. App matches questions by **exact text match**
3. Show side-by-side comparison table
4. Generate trend charts

**Question Matching Logic:**
- Exact text match after user edits question names
- User edits question display names in Upload & Edit page to normalize across forms
- Example: "Hoe tevreden bent u?" → User renames to "Satisfaction" in both forms
- App matches questions with identical display names

**Display:**
- Table: Question | Form A Result | Form B Result | Δ Change
- Line chart showing trends over time (if 3+ forms)
- Side-by-side bar charts for visual comparison

---

#### 4. Settings
**Purpose:** App configuration

**Options:**
- Default color schemes
- Export preferences
- Database management (backup/restore)

---

## 🗄️ Database Schema (SQLite)

### Tables

#### `forms`
```sql
CREATE TABLE forms (
    id INTEGER PRIMARY KEY,
    filename TEXT NOT NULL,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    event_name TEXT,
    event_date DATE,
    total_responses INTEGER
);
```

#### `questions`
```sql
CREATE TABLE questions (
    id INTEGER PRIMARY KEY,
    form_id INTEGER REFERENCES forms(id),
    original_text TEXT NOT NULL,
    display_name TEXT,
    question_type TEXT, -- 'rating', 'text', 'yes_no', 'likert', etc.
    column_index INTEGER,
    has_speaker BOOLEAN DEFAULT FALSE,
    UNIQUE(form_id, original_text)
);
```

#### `speakers`
```sql
CREATE TABLE speakers (
    id INTEGER PRIMARY KEY,
    question_id INTEGER REFERENCES questions(id),
    speaker_name TEXT NOT NULL,
    speaker_order INTEGER DEFAULT 1, -- Position if multiple speakers (A & B & C)
    UNIQUE(question_id, speaker_name)
);

-- Example data for "(Francis Boels & Sofie Boddez)":
-- Row 1: question_id=1, speaker_name='Francis Boels', speaker_order=1
-- Row 2: question_id=1, speaker_name='Sofie Boddez', speaker_order=2
```

#### `responses`
```sql
CREATE TABLE responses (
    id INTEGER PRIMARY KEY,
    form_id INTEGER REFERENCES forms(id),
    response_index INTEGER, -- row number in original Excel
    is_excluded BOOLEAN DEFAULT FALSE, -- for deleted responses
    raw_data JSON -- store entire row as JSON
);
```

#### `question_matches`
```sql
CREATE TABLE question_matches (
    id INTEGER PRIMARY KEY,
    question_id_1 INTEGER REFERENCES questions(id),
    question_id_2 INTEGER REFERENCES questions(id),
    match_method TEXT, -- 'exact', 'manual', 'fuzzy'
    confidence FLOAT,
    UNIQUE(question_id_1, question_id_2)
);
```

---

## 📥 Data Processing Pipeline

### Step 1: Upload & Parse
```python
1. Read Excel/CSV with pandas
2. Extract column names (question text)
3. Detect question types:
   - Rating: numeric 1-5, 1-10
   - Yes/No: boolean or "Yes"/"No" values
   - Likert: predefined categories (5-point scale)
   - Text: string values (short/long)
   - NPS: numeric 0-10 with keyword detection
   - Multi-Select: semicolon-separated values
   - Date: multiple date formats
   - Choice: categorical with limited options
   - Metadata: system columns (completion time, language)
   - Participant Metadata: respondent info (name, email, company, phone, language)
4. Parse speaker names from question text:
   - Pattern: "Session Title (Speaker Name)"
   - Extract via regex
   - Store separately
5. Store raw data + metadata in database
```

### Step 2: Edit & Validate
```python
1. Present editable tables to user
2. User edits:
   - Question display names
   - Speaker tags (add/remove/correct)
   - Mark responses for exclusion
3. Validate:
   - No empty display names
   - Speaker names format consistent
4. Update database
```

### Step 3: Analysis
```python
1. Query database for form data
2. For each question:
   - Calculate stats (mean, median, mode, %)
   - Generate appropriate chart
   - Extract top quotes (for text questions)
3. Aggregate results
4. Cache generated charts
```

### Step 4: Export
```python
1. Excel export (3 sheet types):

   Sheet 1 - Summary:
   | Question | Type | Speaker | Avg/% | Count | Top Answer |

   Sheet 2+ - Per Question:
   - Question name as sheet name (truncated to 31 chars)
   - Rating distribution table
   - Raw responses for text questions

   Sheet N - Per Speaker (if speakers exist):
   - Speaker name as sheet name
   - All questions for that speaker
   - Aggregated statistics

2. PNG export:
   - Export to timestamped folder structure
   - Individual charts via plotly.write_image()
   - Batch export all charts option

3. Export folder structure:
   exports/
   ├── EventName_2025-01-24_143052/
   │   ├── summary.xlsx
   │   ├── charts/
   │   │   ├── q1_satisfaction.png
   │   │   └── q2_speaker_rating.png
   │   └── metadata.json
```

---

## 🎨 UI/UX Requirements

### General Principles
- **Minimalist:** No heavy borders, content separated by spacing
- **Readable:** Soft fonts, light backgrounds, no clutter
- **Color-coded:** Consistent color schemes across charts
- **Responsive:** Works on desktop (tablet optional, no mobile)
- **Speaker-aware:** Speaker names visually distinct from session titles

### Column Information Tooltips
Every table column header must include:
- Hover tooltip explaining what the column contains
- Example value format
- Editable indicator (✏️ icon if editable)

**Example:**
```
| Display Name ✏️ ⓘ | Question Type ⓘ | Speaker ✏️ ⓘ |
```

Hover on ⓘ shows:
- **Display Name:** The name shown in reports (editable)
- **Question Type:** Auto-detected type (rating, text, yes/no, etc.)
- **Speaker:** Speaker name extracted from question text (editable)

---

## 📊 Chart Specifications

**CRITICAL:** All charts must use GUBERNA brand colors from `src/Shared/Color.py`

### 1. Stacked Bar Charts (Likert/Rating Questions)
**Visual:**
- Horizontal bars, 100% width
- Segments: Zwak | Minder goed | Goed | Zeer goed | Uitstekend

**Colors (GUBERNA brand):**
- Zwak: #FF6B6B (negative - coral/red)
- Minder goed: #F39C12 (warning - orange)
- Goed: #DAC579 (neutral - gold)
- Zeer goed: #0092BD (positive - teal)
- Uitstekend: #02AE66 (positive - green)

**Implementation:**
```python
import plotly.graph_objects as go
from src.Shared.Color import apply_guberna_style_to_plotly

fig = go.Figure(data=[go.Bar(..., barmode='stack')])
fig = apply_guberna_style_to_plotly(fig, title="Question Title")
```

---

### 2. Donut Charts (Yes/No, Binary Questions)
**Visual:**
- Circular donut, clean minimal
- Percentages on segments
- Legend with counts

**Colors (GUBERNA brand):**
- Ja/Positive: #0092BD (teal)
- Neen/Negative: #8D4199 (purple)

**Implementation:**
```python
fig = go.Pie(..., hole=0.4, colors=[GUBERNA_COLORS['teal'], GUBERNA_COLORS['purple']])
fig = apply_guberna_style_to_plotly(fig)
```

---

### 3. Text Response Display
**Visual:**
- No chart
- Total count: "7 Antwoorden"
- Word frequency table (top 20 keywords)
- Search box for filtering
- List of responses, truncated with ellipses
- Quote style in grey boxes

**Implementation:**
- Word frequency: `collections.Counter` on words
- Search: Filter responses containing keyword
- Display: Streamlit `st.dataframe` with search `st.text_input`

---

## 🔄 Data Flow

```
User uploads Excel
     ↓
Parse with pandas → Store raw data in SQLite
     ↓
Present editable tables (questions, speakers, responses)
     ↓
User edits → Update database
     ↓
Navigate to Analysis Dashboard
     ↓
Query database → Generate charts with Plotly
     ↓
Display in Streamlit tabs
     ↓
User exports → Generate Excel/PNG files
```

---

## 🚀 MVP Features (Version 1)

### Must Have
- ✅ Upload single Excel/CSV file
- ✅ Auto-parse questions (12 types supported)
- ✅ Auto-detect speaker names from question text
- ✅ Edit question display names
- ✅ Edit speaker tags
- ✅ Delete entire responses (mark as excluded)
- ✅ Generate analysis dashboard with Summary tab
- ✅ Export results to Excel
- ✅ Export charts to PNG
- ✅ Store data in SQLite

### Nice to Have (Not MVP)
- ⏳ Fuzzy question matching
- ⏳ Historical trends over 5+ events
- ⏳ Data quality indicators

---

## 🔮 Future Enhancements (Post-MVP)

### Version 2
- **Custom Chart Maker:**
  - Select multiple questions to display on one chart
  - Auto-detect speaker comparison opportunities
  - Example: Compare "Speaker X", "Speaker Y", "Q&A" side-by-side
  - Save custom chart configurations
- Advanced filtering and cross-tabulation
- Batch upload multiple forms

### Version 3
- AI-powered theme extraction (LLM integration)
- PowerPoint export with branded templates
- Multi-language support (FR/NL/EN)
- User authentication for multi-user deployments

---

## ⚠️ Constraints & Limitations

### Performance
- Designed for <100 responses per event
- >500 responses may slow chart generation
- No real-time processing

### Technical
- Windows deployment only (initially)
- Requires Python 3.11+
- SQLite limitations: no concurrent writes

### Business
- Word frequency analysis only (no AI theme extraction in MVP)
- Exact text matching for question comparison (user manually normalizes question names)
- No user authentication (single user app)

### File Upload
- Maximum file size: 200MB (Streamlit default)
- Sufficient for typical use case (~100 responses, 25 questions)

### Privacy
- No automated anonymization features in MVP
- User manually marks responses for exclusion if needed
- Local database only (no cloud sync)

---

## 🔒 Data Integrity Rules

### Edit Restrictions
**Allowed:**
- ✅ Edit question display names
- ✅ Edit speaker tags
- ✅ Delete entire responses (mark as excluded)

**Forbidden:**
- ❌ Edit individual answer values
- ❌ Delete questions (can hide in display)
- ❌ Modify timestamps or metadata

**Reason:** Preserve data integrity and audit trail

---

## 📁 Project Structure

```
guberna-feedback-digester-v2/
├── app.py                      # Main Streamlit entry point
├── pages/
│   ├── 1_Upload_Edit.py
│   ├── 2_Analysis.py
│   ├── 3_Compare.py
│   └── 4_Settings.py
├── src/
│   ├── database/
│   │   ├── models.py           # SQLite schema
│   │   └── queries.py          # Database operations
│   ├── parsers/
│   │   ├── excel_parser.py     # Excel/CSV parsing
│   │   └── question_detector.py # Question type detection
│   ├── charts/
│   │   ├── stacked_bar.py
│   │   ├── donut.py
│   │   └── text_display.py
│   ├── exporters/
│   │   ├── excel_export.py
│   │   └── png_export.py
│   └── utils/
│       ├── speaker_parser.py   # Extract speaker names
│       └── validators.py       # Data validation
├── data/
│   └── app.db                  # SQLite database
├── uploads/                    # Temporary Excel storage
├── exports/                    # Generated exports
├── tests/
├── docs/
│   ├── decisions/
│   │   ├── INDEX.md
│   │   └── ADR-001-tech-stack.md
│   └── issues/
├── requirements.txt
├── Claude.md
├── Information file.md
└── Technical Specification.md
```

---

## 🎯 Success Criteria

### Functional
- ✅ Upload and parse Microsoft Forms exports successfully
- ✅ Auto-detect all 11 question types with >90% accuracy (including participant_metadata)
- ✅ Parse speaker names with manual correction capability
- ✅ Multi-language support (Dutch/French/English) for metadata detection
- ✅ Manual speaker tagging UI for questions without auto-detected speakers
- ✅ Generate accurate charts matching design specifications
- ✅ Export clean Excel reports

### Non-Functional
- ✅ Load time <2 seconds for 100 responses
- ✅ Intuitive UI requiring <5 minutes to learn
- ✅ Zero data loss (audit trail for all edits)
- ✅ Offline operation (no internet required)

### User Satisfaction
- ✅ Reduces manual analysis time from hours to minutes
- ✅ Produces professional reports ready for stakeholders
- ✅ Works for both technical and non-technical users

---

## 📚 Reference Documents

- **Project Requirements:** [Information file.md](Information%20file.md)
- **Development Guidelines:** [Claude.md](Claude.md)
- **Architecture Decisions:** docs/decisions/INDEX.md
- **Microsoft Forms Question Types:** See Information file.md §🧾

---

## 👤 Target Users

**Primary:** Thibault (project creator)
- Technical knowledge: Intermediate ("vibe coder")
- Use case: Post-event feedback analysis
- Frequency: Multiple times per month

**Secondary:** Non-technical colleagues
- Technical knowledge: Basic (can use web apps)
- Use case: View reports, basic filtering
- Frequency: Occasional

**Implication:** UI must be self-explanatory with tooltips and help text.

---

---

## 🧪 Testing Strategy

### Manual Testing Checklist

**Before Each Commit:**
- [ ] Upload sample Excel file - succeeds
- [ ] Edit question name - saves correctly
- [ ] Edit speaker tag - saves correctly
- [ ] Navigate between pages - no crashes
- [ ] Generate charts - displays correctly with GUBERNA colors
- [ ] Export Excel - file downloads

**Before Showing to Others:**
- [ ] Upload real Microsoft Forms export
- [ ] All question types detected correctly (rating, text, yes/no, likert, multi-select, participant_metadata)
- [ ] Participant metadata (name, email, company) filtered from questions table
- [ ] Speaker names parsed correctly from "(Name & Name)" pattern
- [ ] Manual speaker tagging works for all questions
- [ ] Multiple speakers split into separate records
- [ ] Charts match GUBERNA brand design (colors, fonts)
- [ ] Excel export opens without errors
- [ ] Test with 100+ responses - no lag (<2 seconds load)
- [ ] Word frequency table shows top 20 keywords
- [ ] Search functionality filters responses correctly

**Edge Cases (Test Once):**
- [ ] Upload CSV instead of Excel
- [ ] Upload file with 0 responses
- [ ] Upload file with only text questions
- [ ] Upload file with no speakers
- [ ] Delete all responses - handles gracefully
- [ ] Multiple speakers in one question (3+ speakers)
- [ ] Question name with special characters
- [ ] Very long open text responses (500+ words)
- [ ] Semicolon-separated multi-select questions
- [ ] Ranking questions (ordered list)

### Unit Tests (For Critical Functions)

```python
# tests/test_speaker_parser.py
def test_single_speaker():
    assert parse_speakers("Topic (John Doe)") == ["John Doe"]

def test_multiple_speakers():
    assert parse_speakers("Topic (A & B)") == ["A", "B"]
    assert parse_speakers("Topic (A & B & C)") == ["A", "B", "C"]

def test_no_speakers():
    assert parse_speakers("Topic") == []

# tests/test_question_detector.py
def test_rating_detection():
    assert detect_type([1, 2, 3, 4, 5]) == "rating"

def test_yes_no_detection():
    assert detect_type(["Yes", "No", "Yes"]) == "yes_no"

# tests/test_word_frequency.py
def test_word_frequency():
    responses = ["Great content", "Content was good", "Loved it"]
    freq = get_word_frequency(responses, top_n=3)
    assert freq[0][0] == "content"  # Most common word
```

**Recommendation:** Manual checklist for MVP. Add unit tests for parsers and validators after MVP is working.

---

## ⚠️ Error Messages Reference

### File Upload Errors
- **File format not supported:** "Please upload an Excel (.xlsx) or CSV (.csv) file."
- **File too large:** "File size exceeds 200MB limit. Please export a smaller dataset."
- **Empty file:** "The file contains no data. Please check your export and try again."
- **No questions detected:** "Could not detect any questions in this file. Please ensure the first row contains column headers."

### Parsing Errors
- **Invalid data type:** "Question '{question_name}' contains mixed data types. Please check the original form."
- **Missing required columns:** "Expected column '{column_name}' not found in file."

### Database Errors
- **Save failed:** "Could not save changes to database. Please try again."
- **Duplicate form:** "A form with this filename has already been uploaded."
- **Connection error:** "Database connection failed. Please restart the application."

### Export Errors
- **Export failed:** "Could not generate export file. Please check disk space and permissions."
- **Chart generation failed:** "Could not generate chart for question '{question_name}'. Skipping..."
- **Folder creation failed:** "Could not create export folder. Please check write permissions."

### Validation Errors
- **Empty question name:** "Question display name cannot be empty."
- **Invalid speaker name:** "Speaker name contains invalid characters."
- **No responses selected:** "Please select at least one response to analyze."

**User Experience Guidelines:**
- Always show user-friendly message (avoid technical jargon)
- Provide actionable next steps ("Please try...", "Check...")
- Log technical details to console for debugging
- Never crash - always recover gracefully with error message

---

## 📋 Multi-Select & Ranking Question Handling

### Multi-Select Questions
**Format in Excel:** "Option A; Option B; Option D"

**Parsing:**
```python
# Split by semicolon
selected_options = response.split(';')
# Trim whitespace
selected_options = [opt.strip() for opt in selected_options]
```

**Display:**
- Frequency table: How many times each option was selected
- Percentage: % of respondents who selected each option
- Example:
  ```
  Option A: 45 (50%)
  Option B: 67 (75%)
  Option C: 12 (13%)
  Option D: 34 (38%)
  ```

### Ranking Questions
**Format in Excel:** "Option B; Option A; Option D" (left = rank 1)

**Parsing:**
```python
# Split and preserve order
ranked_options = response.split(';')
# Position 0 = rank 1, position 1 = rank 2, etc.
```

**Display:**
- Weighted scoring: Rank 1 = 5 pts, Rank 2 = 4 pts, etc.
- Average rank per option
- Example:
  ```
  Option A: Avg rank 2.3 (often ranked 2nd)
  Option B: Avg rank 1.8 (often ranked 1st)
  Option D: Avg rank 3.1 (often ranked 3rd)
  ```

---

## 🏁 Ready for Architecture Design

This specification is complete and ready for @agent-architect to:
1. Design database schema (detailed)
2. Design page component hierarchy
3. Design data flow diagrams
4. Create implementation plan for @agent-developer
5. Document architecture decisions in ADRs
