# Test Fixtures

This directory contains sample Microsoft Forms export files for testing the Guberna Feedback Digester.

## Test Files

### Basic Tests
- **sample_form_basic.xlsx** - Simple form with 5 questions (Rating, Yes/No, Text)
- **sample_form_full.xlsx** - Complete form with all question types (Rating, Likert, Multi-Select, Ranking, Text, NPS)

### Speaker Tests
- **sample_with_speakers.xlsx** - Questions with speaker names: "Topic (Speaker Name)"
- **sample_multiple_speakers.xlsx** - Questions with multiple speakers: "Topic (A & B & C)"

### Edge Cases
- **edge_case_empty.xlsx** - File with 0 responses (test error handling)
- **edge_case_special_chars.xlsx** - Names with special characters (é, à, ö, ç)
- **edge_case_long_text.xlsx** - Very long open text responses (500+ words)

### Multilingual
- **sample_dutch.xlsx** - Dutch language form (Likert: Zwak, Goed, Uitstekend)
- **sample_french.xlsx** - French language form
- **sample_english.xlsx** - English language form

## File Format Requirements

All test files should:
- Be valid Microsoft Forms exports (.xlsx or .csv)
- Have column headers in first row (question text)
- Each row = one participant response
- Follow standard Forms export structure

## Adding New Test Files

1. Export real feedback form from Microsoft Forms
2. Anonymize any personal data (names, emails)
3. Place in this directory
4. Update this README with description
5. Add to manual testing checklist in Technical Specification.md

## Usage in Tests

```python
import pandas as pd
from pathlib import Path

# Load test fixture
fixtures_dir = Path(__file__).parent / "fixtures"
test_file = fixtures_dir / "sample_form_basic.xlsx"
df = pd.read_excel(test_file)
```
