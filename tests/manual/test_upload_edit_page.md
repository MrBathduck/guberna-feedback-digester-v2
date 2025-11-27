# Manual Test Guide: Upload & Edit Page

## Overview
This guide provides step-by-step instructions for manually testing the Upload & Edit page in Streamlit.

## Prerequisites
- Streamlit app running (`streamlit run app.py`)
- Test fixtures available in `tests/fixtures/`
- Database initialized (`data/app.db`)

## Test Scenarios

### Test 1: Happy Path - Valid Excel Upload

**Steps:**
1. Navigate to **Upload & Edit** page
2. Click file uploader
3. Select `AI for Boards - 18 September 2025(1-7).xlsx`
4. Wait for processing

**Expected Results:**
- ✅ Success message: "File processed successfully"
- ✅ File metadata displayed (7 responses, 24 questions)
- ✅ Questions table shows 24 rows
- ✅ Display names are editable
- ✅ Speakers table shows 2 speakers
- ✅ Response preview shows first 5 rows
- ✅ Save button is enabled

**Continue:**
5. Edit a display name (double-click cell)
6. Click "Save to Database"

**Expected Results:**
- ✅ Success message: "Data has been saved to database!"
- ✅ "Upload Another File" button appears
- ✅ Link to Analysis page appears

---

### Test 2: Invalid File Upload - Empty File

**Steps:**
1. Create empty Excel file
2. Upload to Upload & Edit page

**Expected Results:**
- ❌ Validation error: "File is empty (0 bytes)"
- ❌ Questions table NOT shown
- ❌ Save button NOT shown

---

### Test 3: Invalid File Upload - Wrong Format

**Steps:**
1. Try to upload `.txt` or `.pdf` file

**Expected Results:**
- ❌ File uploader rejects file (grayed out)
- ℹ️ Only `.xlsx` and `.csv` accepted

---

### Test 4: Large Dataset Upload

**Steps:**
1. Upload `Board Effectiveness Najaar 2025 Dag 1(1-22).xlsx`
2. Wait for processing

**Expected Results:**
- ✅ File processed successfully
- ✅ Questions table shows 22+ questions
- ✅ No performance issues (< 2 seconds)
- ✅ All auto-detections complete

---

### Test 5: Edit Display Names

**Steps:**
1. Upload any valid file
2. Double-click "Display Name" cell
3. Edit text
4. Press Enter

**Expected Results:**
- ✅ Cell updates immediately
- ✅ New value persists in session state
- ✅ Can edit multiple cells

---

### Test 6: Edit Speaker Names

**Steps:**
1. Upload file with speakers (e.g., "Board Effectiveness" files)
2. Navigate to Speakers table
3. Edit speaker name
4. Press Enter

**Expected Results:**
- ✅ Speaker name updates
- ✅ Changes persist
- ✅ Can edit multiple speakers

---

### Test 7: Upload Another File

**Steps:**
1. Upload file and save to database
2. Click "Upload Another File"

**Expected Results:**
- ✅ Page resets
- ✅ File uploader is empty
- ✅ Tables are cleared
- ✅ Ready for new upload

---

### Test 8: Session State Persistence

**Steps:**
1. Upload file
2. Edit display names
3. Click browser back button
4. Click browser forward button

**Expected Results:**
- ✅ Edits are still visible
- ✅ No data loss
- ✅ File metadata still displayed

---

### Test 9: Low Confidence Warnings

**Steps:**
1. Upload file with ambiguous questions
2. Scroll to "Low Confidence Detections" expander

**Expected Results:**
- ⚠️ Warning displayed if confidence < 0.7
- ℹ️ List shows which questions have low confidence
- ℹ️ User can review and manually correct

---

### Test 10: Data Quality Warnings

**Steps:**
1. Upload file with missing values

**Expected Results:**
- ⚠️ Warnings displayed for:
  - Small datasets (< 10 responses)
  - High missing values (> 50%)
  - Empty columns
- ℹ️ Warnings are informational only (don't block save)

---

## Performance Benchmarks

| Action | Target | Status |
|--------|--------|--------|
| File upload (100 responses) | < 2 seconds | ✅ |
| Question detection | < 1 second | ✅ |
| Speaker extraction | < 0.5 seconds | ✅ |
| Database save | < 3 seconds | ✅ |
| UI responsiveness | No lag | ✅ |

---

## Known Issues

None currently.

---

## Test Completion Checklist

- [ ] Test 1: Happy Path - Valid Excel Upload
- [ ] Test 2: Invalid File Upload - Empty File
- [ ] Test 3: Invalid File Upload - Wrong Format
- [ ] Test 4: Large Dataset Upload
- [ ] Test 5: Edit Display Names
- [ ] Test 6: Edit Speaker Names
- [ ] Test 7: Upload Another File
- [ ] Test 8: Session State Persistence
- [ ] Test 9: Low Confidence Warnings
- [ ] Test 10: Data Quality Warnings

---

## Notes

- All tests should be run in a clean environment (fresh database)
- Use test fixtures from `tests/fixtures/`
- Report any unexpected behavior as issues
- Performance benchmarks may vary based on system specs

---

**Last Updated:** 2025-11-25
**Test Fixtures Location:** `tests/fixtures/`
**Integration Test:** `tests/integration/test_upload_edit_workflow.py`
