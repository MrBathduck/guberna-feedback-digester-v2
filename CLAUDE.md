# Guberna Feedback Digester V2

## Documentation System

**ADRs:** `docs/decisions/*.md` - One decision per file, immutable after creation
**Index:** `docs/decisions/INDEX.md` - All decisions categorized

**Session Start:**
- Read CLAUDE.md → Read docs/decisions/INDEX.md → Show last 5 commits

**Creating ADRs:**
- Use @agent-adr-writer
- Update INDEX.md after creation

**Superseding:** Create new ADR → Update INDEX.md → Mark old as superseded

---

## Recent Decisions
(Update weekly with latest 3-5 ADRs)

**ADR-001: Tech Stack Decision (2025-11-25)**
- Python 3.11+, Streamlit, pandas, Plotly, SQLite
- <2 sec upload, <1 sec chart, <3 sec export validated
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

**Status:** Phase 2 (Data Ingestion) nearly complete

**Completed:**
- Excel/CSV parser with pandas
- Question type detector (11 types including participant_metadata)
- Upload & Edit page with editable tables
- Manual speaker tagging UI
- Empty speaker handling
- Multi-language support (Dutch/French/English)

**Next:** Phase 3: Analysis & Visualization (Charts, statistics, Analysis Dashboard)

**See:** [Technical Specification.md](Technical%20Specification.md) for complete requirements

---

## Project Patterns & Conventions

### Code Style
- Python: PEP 8
- Functions: snake_case
- Classes: PascalCase
- Max line length: 100 characters

### File Organization
- Pages: `pages/*.py` (Streamlit multi-page)
- Database: `src/database/` (schema, connection, operations)
- Charts: `src/charts/` (Plotly generation)
- Parsers: `src/parsers/` (Excel, question detection, speaker parsing)

### File Creation Rules
**CRITICAL:** Follow these rules when creating files:
- NEVER proactively create documentation files (*.md) or README files
- ONLY create documentation if explicitly requested by user
- ALWAYS prefer editing existing files over creating new ones
- Documentation files MUST go in `Docs/` folder (never in root)
- Tests MUST go in `tests/` subdirectories (never in root)

### Error Handling
- Use try/except for file operations
- Log errors to console (Streamlit displays them)
- Show user-friendly messages in UI
- NEVER crash - always recover gracefully

### Data Integrity
- NEVER edit raw response values
- Mark deletions (soft delete with is_deleted flags)
- Store edit history in database
- Validate all user inputs

### Testing
- Manual testing in Streamlit UI (MVP)
- Unit tests for parsers and validators
- Test with real Microsoft Forms exports from `tests/fixtures/`

### Test Organization
**CRITICAL:** All test files MUST be in `tests/` directory (never in root)

**Structure:**
```
tests/
├── unit/           # Isolated function tests
├── integration/    # Multi-component workflows
├── fixtures/       # Test data (28 Excel files)
└── archive/        # Deprecated tests
```

**Naming:** `test_<module>.py` with `def test_<functionality>()`

**Import Pattern for Subdirectory Tests:**
```python
# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))
```

**Before Committing:**
- All tests in `tests/` subdirectories
- No test files in project root
- Tests run successfully
- Imports work correctly

### Chart Colors (GUBERNA Brand)
**CRITICAL:** Always use colors from `src/shared/color.py`

**Likert Scale:**
- Zwak: #FF6B6B (negative)
- Minder goed: #F39C12 (warning)
- Goed: #DAC579 (neutral)
- Zeer goed: #0092BD (positive)
- Uitstekend: #02AE66 (positive)

**Binary:**
- Ja/Positive: #0092BD (teal)
- Neen/Negative: #8D4199 (purple)

**Apply branding:**
```python
from src.shared.color import apply_guberna_style_to_plotly
fig = apply_guberna_style_to_plotly(fig, title="Chart Title")
```

### Database
- SQLite (file-based, no concurrent writes)
- Singleton connection manager with thread-local storage
- Context manager for automatic commit/rollback
- Soft delete pattern (is_deleted, is_excluded flags)
- JSON storage for raw responses

**See:** ADR-002 (Schema), ADR-003 (Connection), ADR-004 (Soft Deletes)

---

## Known Issues (Active)
Keep this list SHORT - only current/active issues. Delete when resolved.

**Critical:**
- (Production-breaking issues)

**Non-Critical:**
- (Minor bugs)

**Technical Debt:**
- (Refactoring tasks)

### Issue Management Rules
- Brief one-line descriptions only
- Use checkboxes `- [ ]` for tracking
- DELETE when resolved (git tracks history)
- Link to `docs/issues/ISSUE-XXX.md` for complex investigations
- NO resolved issues (remove immediately)
- NO long explanations (max 15 items)

### When Issues Are Resolved
**CRITICAL:** Only delete issues after user verification and acceptance.

**Workflow:**
1. Fix implemented → Mark with `- [x]`
2. User tests and verifies → User confirms
3. User accepts → DELETE from list + Git commit

**Complex bugs:** Create `docs/issues/ISSUE-XXX.md` with root cause analysis

**Bugs requiring architecture changes:** Create ADR documenting decision

---

## Project Constraints

**Performance:**
- Upload + parse: <2 seconds for 100 responses
- Chart generation: <1 second per chart
- Excel export: <3 seconds

**Technical:**
- Python 3.11+ required
- Windows deployment (initially)
- SQLite database (no concurrent writes)
- Offline operation (no internet required)

**Business:**
- Single-user application (no authentication)
- Manual data analysis (no AI/LLM in MVP)
- Local data storage only

**Branding:**
- MUST use GUBERNA brand colors from `src/shared/color.py`
- All exports must be professional quality

---

## Implementation Specifications

### Question Type Detection
**Auto-Detection Rules:**
- Rating (1-5, 1-10): Numeric values only
- Yes/No: Binary values (Ja/Nee, Yes/No, True/False)
- Likert: Predefined categories (5 levels: Zwak → Uitstekend)
- NPS: 0-10 values + "recommend" in question text
- Multi-Select/Ranking: Semicolon-separated values
- Date: Multiple date formats (ISO, European, US)
- Choice: Categorical with limited options (<10 unique values)
- Text (Short/Long): Based on average character length
- Metadata: System columns (completion time, language)
- Participant Metadata: Respondent info (name, email, company, phone, language)
  - Multi-language patterns (Dutch/French/English)
  - Detection priority: participant_metadata → form_metadata → feedback questions
  - Filtered from questions table in Upload page UI

**Fallback:** Default to "text" type + show warning + provide manual dropdown

**Full Specifications:** See Technical Specification.md §4.1

### Speaker Name Parsing
**Auto-Detection:**
- **Pattern:** `^(.+?)\s*\(([^)]+)\)$` - Splits session from speakers
- **Multiple Speakers:** Split on " & ", ", ", " en ", " and "
- **Edge Cases:** No parentheses → No speakers

**Manual Tagging:**
- UI in Upload & Edit page allows manual speaker assignment to any question
- Dropdown to select question + text input for speaker name
- Validation: no empty names, duplicate detection
- Seamless integration with auto-detected speakers

**Full Specifications:** See Technical Specification.md §4.2

### Text Analysis
**Word Frequency:** Top 20 words, stop words de-emphasized
**Search:** Case-insensitive substring match
**NO Sentiment Analysis** in MVP

**Full Specifications:** See Technical Specification.md §4.3

### Export Format
**Excel:** Multi-sheet (Summary, Per Question, Per Speaker)
**PNG:** 1200x800px with GUBERNA logo (top-left)
**Folder:** `exports/EventName_YYYY-MM-DD_HHMMSS/`

**Full Specifications:** See Technical Specification.md §5

### Compare Forms Feature
**Matching:** Questions with identical display names
**Display:** Side-by-side charts with Δ change indicators
**Trend Analysis:** Line chart for 3+ forms over time

**Full Specifications:** See Technical Specification.md §6

---

## Development Workflow

### Before Starting New Feature
1. Read CLAUDE.md (this file)
2. Read Technical Specification.md
3. Check `docs/decisions/INDEX.md` for relevant ADRs
4. Review last 5 git commits: `git log --oneline -5`

### During Development
1. Use TodoWrite tool to track tasks
2. Follow code style guidelines (PEP 8, snake_case)
3. Test with real Microsoft Forms exports
4. Apply GUBERNA branding to all charts

### Before Committing
1. Run manual testing checklist (see Technical Specification.md §Testing)
2. Ensure all charts use `src/shared/color.py`
3. Test edge cases (empty file, 0 responses, special characters)
4. Verify exports work correctly

---

## Available Agents

**Usage:** `@agent-name: [Describe the task]`

| Agent | Purpose | When to Use | Does NOT Do |
|-------|---------|-------------|-------------|
| **@agent-architect** | Design solutions, analyze requirements | Architecture decisions, feature design | Write code, create files |
| **@agent-developer** | Implement specifications with tests | After design complete, building features | Make design decisions |
| **@agent-adr-writer** | Create ADR documents | After architecture decisions made | Make decisions (only documents) |
| **@agent-debugger** | Investigate bugs systematically | Complex bugs, root cause analysis | Implement fixes |
| **@agent-quality-reviewer** | Review code for issues | Before merging, security checks | Fix issues (creates reports) |
| **@agent-technical-writer** | Create documentation | User guides, API docs, README | - |

**Workflows:**
- **New Feature:** architect → developer → quality-reviewer → adr-writer
- **Bug Fix:** debugger → developer → quality-reviewer
- **Architecture Change:** architect → adr-writer → developer → technical-writer

**Details:** See `Claude Config/agents/*.md`

---

## Available Commands

### /plan-execution

**Purpose:** Execute implementation plans through incremental delegation and quality assurance

**When to Use:**
- Multi-phase implementations
- Complex features requiring agent coordination
- When rigorous QA needed

**How It Works:**
1. Breaks plan into 5-20 line increments
2. Delegates to specialized agents
3. Validates each increment
4. Runs tests after each phase
5. Documents deviations

**Example:** `/plan-execution Execute Phase 2 from Architecture-Design.md`

**Key Features:**
- ✅ Incremental delegation (one task at a time)
- ✅ Rigorous testing (100% pass required)
- ✅ Error handling protocol (@agent-debugger for complex issues)
- ✅ Quality assurance (@agent-quality-reviewer final review)

**When to Use vs Direct Agent:**
- Use /plan-execution: Multi-phase, interdependent tasks, QA needed
- Use direct @agent-*: Single focused task, quick iteration

**Details:** See `Claude Config/commands/plan-execution.md`

---

## Notes

**Update constraints when they change.** If change requires architecture decision, create an ADR.
