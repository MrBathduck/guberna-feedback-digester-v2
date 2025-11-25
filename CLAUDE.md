# Guberna Feedback Digester V2

## Documentation System

### How We Track Decisions & Progress

**Architecture Decision Records (ADRs)**
- Location: `docs/decisions/`
- One file per major decision (~50 lines each)
- Immutable after creation (never edit, create new if changed)
- Naming: `ADR-XXX-decision-name.md`

**ADR Index**
- Location: `docs/decisions/INDEX.md`
- Categorized list of all decisions
- Shows which ADRs are active vs superseded
- Read this to find relevant decisions

**Session Start Command:**
```
Read CLAUDE.md, then read docs/decisions/INDEX.md,
then show last 5 git commits
```

**When Starting Specific Work:**
```
Read CLAUDE.md, find relevant ADRs in docs/decisions/INDEX.md
for [topic], then read those ADRs
```

**Creating New ADRs:**
```
@agent-adr-writer: Document decision about [topic]
Then update docs/decisions/INDEX.md
```

**When Decisions Change:**
- Create new superseding ADR
- Update INDEX.md to mark old one as superseded
- Update "Recent Decisions" section below

---

## Recent Decisions
(Update this section weekly with latest 3-5 ADRs)

**ADR-001: Tech Stack Decision (2025-11-25)**
- Decision: Python 3.11+, Streamlit, pandas, Plotly, SQLite
- Rationale: Streamlit optimized for data analysis workflows, enables 6-week MVP
- Performance validated: <2 sec upload, <1 sec chart, <3 sec export
- See: [Docs/Decisions/ADR-001-tech-stack.md](Docs/Decisions/ADR-001-tech-stack.md)

---

## Project Overview

**Guberna Feedback Digester V2** - Web application for analyzing Microsoft Forms event feedback.

**Purpose:**
- Parse Excel/CSV exports from Microsoft Forms
- Auto-detect question types and speaker names
- Generate visual analytics (charts, statistics)
- Export professional reports

**Tech Stack:**
- Python 3.11+ with Streamlit
- pandas for data processing
- Plotly for charts
- SQLite for storage

**Key Features:**
- Edit question names and speaker tags
- Multi-page interface (Upload, Analysis, Compare)
- Export to Excel and PNG
- Compare feedback across multiple events

**Scale:** ~100 responses per event, 5-25 questions per form

---

## How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

App opens at `http://localhost:8501`

---

## Current Focus

**Status:** Architecture design phase

**Next Steps:**
1. Create database schema (SQLite)
2. Design page structure and components
3. Implement Excel parser
4. Build Upload & Edit page

**See:** [Technical Specification.md](Technical%20Specification.md) for complete requirements

---

## Project Patterns & Conventions

### Code Style
- Python: PEP 8
- Functions: snake_case
- Classes: PascalCase
- Max line length: 100 characters

### File Organization
- One page per Streamlit page file
- Utilities in `src/` subdirectories
- Database operations in `src/database/`
- Chart generation in `src/charts/`

### Error Handling
- Use try/except for file operations
- Log errors to console (Streamlit shows them)
- Show user-friendly error messages in UI
- Never crash - always recover gracefully

### Data Integrity
- Never edit raw response values
- Mark deletions (don't actually delete)
- Store edit history in database
- Validate all user inputs

### Testing
- Manual testing in Streamlit UI (MVP)
- Unit tests for parsers and validators
- Test with real Microsoft Forms exports

### Chart Colors (GUBERNA Brand)
**CRITICAL:** Always use colors from `src/Shared/Color.py`

**Likert Scale:**
- Zwak: #FF6B6B (negative - coral/red)
- Minder goed: #F39C12 (warning - orange)
- Goed: #DAC579 (neutral - gold)
- Zeer goed: #0092BD (positive - teal)
- Uitstekend: #02AE66 (positive - green)

**Binary:**
- Ja/Positive: #0092BD (teal)
- Neen/Negative: #8D4199 (purple)

**Apply branding to all charts:**
```python
from src.Shared.Color import apply_guberna_style_to_plotly
fig = apply_guberna_style_to_plotly(fig, title="Chart Title")
```

### Database
- SQLite for simplicity
- Use pandas to_sql() for bulk inserts
- Store raw data as JSON in `responses.raw_data`
- Never store passwords or sensitive data

## Known Issues (Active)
Keep this list SHORT - only current/active issues. Delete when resolved.

**Critical:**
- (Production-breaking issues go here)

**Non-Critical:**
- (Minor bugs and improvements go here)

**Technical Debt:**
- (Refactoring and cleanup tasks go here)

### Issue Management Rules
- ✅ Brief one-line descriptions only
- ✅ Use checkboxes `- [ ]` for tracking
- ✅ DELETE when resolved (git tracks history)
- ✅ Link to `docs/issues/ISSUE-XXX.md` for complex investigations
- ❌ NO resolved issues (remove them immediately)
- ❌ NO long explanations (keep it under 15 items total)

### When Issues Are Resolved
**CRITICAL RULE: Only delete issues after user verification and acceptance.**

Workflow:
1. Fix implemented → Mark with ✅ but keep in list
2. User tests and verifies → User confirms resolution
3. User accepts fix → DELETE from list + Git commit

**Simple bugs:**
- Fix → Mark as `- [x]` (completed but not verified)
- User verifies → Delete from list → Git commit documents the fix

**Complex bugs:**
- Fix → Mark as `- [x]`
- Create `docs/issues/ISSUE-XXX-description.md` with investigation details
- User verifies → Mark doc as RESOLVED → Delete from Known Issues

**Bugs requiring architecture changes:**
- Create ADR documenting the decision
- Fix implemented → Mark as `- [x]`
- User verifies → Delete from Known Issues

### Complex Bug Investigation Template
For bugs requiring deep investigation by @agent-debugger:
- Create: `docs/issues/ISSUE-XXX-description.md`
- Include: Root cause, investigation process, fix applied, related ADRs
- Mark as RESOLVED when fixed
- Keep file for future reference

---

## Project Constraints
Permanent constraints that affect design decisions.

**Performance:**
- Upload + parse: <2 seconds for 100 responses
- Chart generation: <1 second per chart
- Excel export: <3 seconds
- Designed for <100 responses per event
- Support 5-25 questions per form

**Technical:**
- Python 3.11+ required
- Windows deployment (initially)
- SQLite database (no concurrent writes)
- Maximum file upload: 200MB
- Offline operation (no internet required)
- Desktop web browser only (no mobile optimization)

**Business:**
- Single-user application (no authentication needed)
- Manual data analysis workflows (no AI/LLM in MVP)
- Local data storage only (no cloud sync)
- User responsible for data privacy/GDPR compliance

**Branding:**
- MUST use GUBERNA brand colors from `src/Shared/Color.py`
- All exports must be professional quality
- Charts must match Microsoft Forms visual style

**Update these when constraints change. If change requires architecture decision, create an ADR.**

---

## Question Type Detection Rules

### Automatic Detection Logic

**Rating Questions (1-5 or 1-10):**
- Column contains only numeric values
- Values within range 1-5 or 1-10 (or 0-10 for NPS)
- No text mixed in

**Yes/No Questions:**
- Column contains only: "Yes"/"No", "Ja"/"Nee", TRUE/FALSE, or similar binary values
- Case-insensitive detection

**Likert Scale:**
- Column contains predefined categories:
  - Dutch: "Zwak", "Minder goed", "Goed", "Zeer goed", "Uitstekend"
  - Dutch alt: "Helemaal niet akkoord", "Niet akkoord", "Neutraal", "Akkoord", "Helemaal akkoord"
  - English: "Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"

**Multi-Select Questions:**
- Column contains semicolon-separated values
- Example: "Option A; Option B; Option D"

**Ranking Questions:**
- Column contains semicolon-separated values in ordered list
- Left = Rank 1, Right = Last rank
- Example: "Option B; Option A; Option D"

**Text Questions:**
- Column contains string values that don't match above patterns
- Short text: <200 characters average
- Long text: >200 characters average

**NPS (Net Promoter Score):**
- Numeric values 0-10 only
- Question text contains "recommend" or "NPS" (case-insensitive)

### Fallback Logic
If auto-detection fails or is uncertain:
1. **Default to "text" type** (safest fallback)
2. Show warning in Upload & Edit page: "⚠️ Auto-detection uncertain for this question"
3. **Provide dropdown per question** to manually select type from:
   - Rating (1-5)
   - Rating (1-10)
   - Yes/No
   - Likert Scale
   - Multi-Select
   - Ranking
   - Text (short)
   - Text (long)
   - NPS (0-10)
4. User can change type even if auto-detection succeeded
5. Save user's manual selection to database for future reference

---

## Speaker Name Parsing Rules

### Detection Pattern
```regex
^(.+?)\s*\(([^)]+)\)$
```

**Examples:**
- "Sustainability Reporting (Francis Boels & Sofie Boddez)"
  - Session: "Sustainability Reporting"
  - Speakers: ["Francis Boels", "Sofie Boddez"]

- "Praktijkgetuigenis auditcomité (Philip Maeyaert)"
  - Session: "Praktijkgetuigenis auditcomité"
  - Speakers: ["Philip Maeyaert"]

- "De kwaliteit van het debat"
  - Session: "De kwaliteit van het debat"
  - Speakers: [] (no speakers)

### Multiple Speaker Parsing
Split on: " & " or ", " or " en " or " and "
- "A & B" → ["A", "B"]
- "A, B & C" → ["A", "B", "C"]
- "A en B" → ["A", "B"] (Dutch)

### Edge Cases
- No parentheses → No speakers (mark as "None")
- Empty parentheses "()" → No speakers
- Special characters in names → Keep as-is
- User can always manually edit after parsing

---

## Text Analysis Specifications

### Word Frequency Analysis
**For all text questions:**
1. Combine all responses into single corpus
2. Tokenize words (split on whitespace and punctuation)
3. Convert to lowercase
4. Remove stop words (common words with little meaning):
   - **Dutch stop words**: "de", "het", "een", "en", "van", "te", "op", "is", "dat", "in", "voor", "met", "zijn", "niet", "ook", "er", "die", "wat", "maar", "hij", "heeft", "was", "aan", "om", "had", "nog"
   - **English stop words**: "the", "a", "an", "and", "of", "to", "in", "is", "it", "for", "on", "with", "as", "at", "be", "this", "that", "by", "from", "or", "which", "but", "have", "has", "was", "were"
   - **Note**: These are kept in the word frequency count but displayed in grey/lighter color to show they appear but aren't meaningful
5. Count frequency using `collections.Counter`
6. Display top 20 most frequent words with counts
7. Stop words are shown but visually de-emphasized (lighter text color)

**Display Format:**
```
Word Frequency (Top 20):
content: 15 mentions
great: 12 mentions
speakers: 10 mentions
venue: 8 mentions
...
```

### Search Functionality
- Case-insensitive substring match
- Filter responses containing search keyword
- Highlight keyword in results (if possible in Streamlit)
- Show count: "7 responses containing 'content'"

### No Sentiment Analysis
- MVP does not include sentiment scoring
- No positive/negative classification
- Future feature: Add in V3

---

## Export Specifications

### Excel Export Structure

**Sheet 1 - Summary:**
| Question | Type | Speaker(s) | Avg/% | Response Count | Top Answer |
|----------|------|------------|-------|----------------|------------|
| How satisfied? | Rating | None | 4.2/5 | 87 | 5 |
| Speaker quality | Likert | John Doe | 85% positive | 87 | Uitstekend |

**Sheet 2+ - Per Question Details:**
- Sheet name: Truncated question text (max 31 chars due to Excel limit)
- For Rating/Likert:
  - Distribution table with counts and percentages
- For Text:
  - Word frequency table
  - Full list of responses

**Sheet N - Per Speaker Summary:**
- Sheet name: Speaker name
- All questions for that speaker
- Aggregate statistics

### PNG Export
- Resolution: 1200x800px (high quality for presentations)
- Format: PNG with transparent background
- Filename: `q{number}_{question_name_slug}.png`
- Include GUBERNA logo: **Top-left corner** (watermark style, semi-transparent)
- Logo file: `assets/guberna_logo.png` (placeholder - will be provided later)

### Export Folder Structure
```
exports/
└── EventName_2025-01-24_143052/
    ├── summary.xlsx
    ├── charts/
    │   ├── q1_satisfaction.png
    │   ├── q2_speaker_rating.png
    │   └── q3_venue_quality.png
    └── metadata.json  # Contains: event name, export date, form details
```

### Metadata JSON Format
```json
{
  "event_name": "Board Effectiveness - Dutch - Q1 2025",
  "export_date": "2025-01-24T14:30:52",
  "form_filename": "feedback_responses.xlsx",
  "total_responses": 87,
  "total_questions": 15,
  "course_type": "Board Effectiveness",
  "course_duration": "6-day course",
  "course_language": "Dutch",
  "generated_by": "Guberna Feedback Digester V2"
}
```

**Event Name Extraction:**
- Auto-extracted from Excel filename
- User can edit during upload if needed
- Format detection attempts to parse:
  - Course type (Director Effectiveness, Board Effectiveness, Board Simulation, Masterclasses)
  - Language (Dutch, French, English)
  - Date/quarter information
- Example filename: "Board_Effectiveness_Dutch_Q1_2025.xlsx"

**Course Types Reference:**
- **Director Effectiveness**: 3-day course
- **Board Effectiveness**: 6-day course
- **Board Simulation**: 2-day course with overnight
- **Masterclasses**: 1-day specialized courses
- **Languages**: Dutch, French, English

---

## Compare Forms Feature

### How Question Matching Works
1. User uploads multiple forms to database
2. User normalizes question display names in Upload & Edit page
3. Example:
   - Form A: "Hoe tevreden bent u?" → User renames to "Satisfaction"
   - Form B: "Hoe tevreden was u?" → User renames to "Satisfaction"
4. Compare page matches questions with **identical display names**

### Comparison Display
**For Rating Questions:**
- Side-by-side bar charts
- Δ Change indicator (↑ +0.3 or ↓ -0.2)
- Statistical comparison table

**For Text Questions:**
- Word frequency comparison
- New keywords appearing in Form B
- Keywords no longer mentioned

**For Trend Analysis (3+ forms):**
- Line chart showing trend over time
- X-axis: Event dates
- Y-axis: Average score or % positive

---

## Development Workflow

### Before Starting New Feature
1. Read [Claude.md](Claude.md) (this file)
2. Read [Technical Specification.md](Technical%20Specification.md)
3. Check `docs/decisions/INDEX.md` for relevant ADRs
4. Review last 5 git commits: `git log --oneline -5`

### During Development
1. Use TodoWrite tool to track tasks
2. Follow code style guidelines (PEP 8, snake_case)
3. Test with real Microsoft Forms exports
4. Apply GUBERNA branding to all charts

### Before Committing
1. Run manual testing checklist (see Technical Specification.md §Testing)
2. Ensure all charts use `src/Shared/Color.py`
3. Test with edge cases (empty file, 0 responses, special characters)
4. Verify exports work correctly

### Agent Coordination
- **@agent-architect**: Designs solution, creates ADRs
- **@agent-developer**: Implements code following specs
- **@agent-debugger**: Investigates bugs systematically
- **@agent-quality-reviewer**: Reviews for critical issues
- **@agent-adr-writer**: Documents architecture decisions

**Update these when constraints change. If change requires architecture decision, create an ADR.**
