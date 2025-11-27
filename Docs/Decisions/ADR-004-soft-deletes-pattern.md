# ADR-004: Soft Deletes Pattern

**Status:** Accepted
**Date:** 2025-11-25
**Decision Makers:** @agent-architect, @agent-developer
**Supersedes:** None
**Superseded By:** None

---

## Context

Users need the ability to "delete" forms and exclude invalid responses, but data integrity and audit trail are critical requirements for compliance and analysis.

**Requirements:**
- Users can mark forms as deleted (no longer shown in UI)
- Users can exclude invalid/incomplete responses from analysis
- Original data must never be permanently lost (audit trail)
- Deletions must be reversible (user mistakes happen)
- System must track who/what/when/why for exclusions

**Use Cases:**
- **Forms:** User uploaded wrong Excel file, wants to "delete" it
- **Responses:** Incomplete or test responses need exclusion from analysis
- **Compliance:** GDPR may require showing deletion history
- **Recovery:** User accidentally excluded valid response, needs to restore

**Challenges:**
- Hard deletes (DROP/DELETE) lose data permanently
- Backup/restore mechanisms add complexity
- Need to filter deleted records on every query
- Balance between data integrity and query simplicity

---

## Decision

**We will default to soft deletes using boolean flags, with optional hard delete for future compliance needs.**

### Implementation Strategy

**1. Forms Table - Soft Delete Flag**
```sql
forms.is_deleted BOOLEAN DEFAULT FALSE
```
- Marks form as "deleted" without removing data
- Filtered from UI dropdowns and lists
- Historical analysis can still access if needed

**2. Responses Table - Exclusion Flag with Reason**
```sql
responses.is_excluded BOOLEAN DEFAULT FALSE
responses.exclusion_reason TEXT
```
- Marks individual responses as excluded from analysis
- Tracks WHY response was excluded (audit trail)
- UI shows "Excluded" badge, allows un-exclusion

**3. Default Behavior**
- All `delete_*()` functions default to `soft=True`
- Hard delete available via `soft=False` parameter (not exposed in UI)
- All `get_*()` functions filter `is_deleted=FALSE` by default
- Option to include deleted/excluded via parameter

**4. No Hard Deletes in Phase 1**
- UI does not expose hard delete functionality
- Database supports hard delete (for future GDPR compliance)
- Hard delete only accessible via direct SQL (admin/compliance use)

---

## Alternatives Considered

### Alternative 1: Hard Deletes with Backup (REJECTED)

**Approach:** Use DELETE statements, keep daily database backups

**Pros:**
- Simple queries (no filtering needed)
- Smaller database (deleted data not stored)
- Standard SQL DELETE pattern

**Cons:**
- Data loss risk (backup failure, timing issues)
- No individual record recovery (only full restore)
- Backup/restore adds operational complexity
- No audit trail (who deleted what when?)
- Violates data integrity principle

**Verdict:** Rejected - Risk of permanent data loss outweighs query simplicity

---

### Alternative 2: Archive Tables (REJECTED)

**Approach:** Move deleted records to separate `forms_archive`, `responses_archive` tables

**Pros:**
- Clean separation of active vs deleted data
- Queries on active tables don't need filtering
- Archive can have different schema

**Cons:**
- Doubles table count (maintenance burden)
- Moving data between tables is complex
- Foreign key relationships broken on archive
- Cannot un-delete without re-inserting (IDs change)
- Violates single source of truth

**Verdict:** Rejected - Complexity outweighs benefits, boolean flag simpler

---

### Alternative 3: Deleted_At Timestamp (PARTIAL ADOPTION)

**Approach:** Use `deleted_at TIMESTAMP` instead of boolean

**Pros:**
- Tracks when deletion occurred
- NULL means not deleted
- Can query "deleted in last 30 days"

**Cons:**
- More complex filtering (`WHERE deleted_at IS NULL`)
- Boolean is clearer intent (`WHERE is_deleted = FALSE`)
- Timestamp less performant for indexes

**Verdict:** Partially adopted - Use boolean for filtering, add timestamps to audit log (future)

---

## Decision Rationale

**Why Soft Deletes:**
1. **Data Integrity:** Never lose original Microsoft Forms data
2. **Reversible:** User can un-exclude mistakenly excluded responses
3. **Audit Trail:** Complete history of what was excluded and why
4. **Compliance:** GDPR "right to be forgotten" can use hard delete later
5. **Simple Rollback:** Flip flag back to FALSE, no data restoration needed

**Why Boolean Flags:**
1. **Clear Intent:** is_deleted/is_excluded more readable than deleted_at
2. **Performance:** Boolean index faster than NULL checking
3. **Simplicity:** Easier filtering logic in queries

**Why Exclusion Reason:**
1. **Transparency:** Users know why response was excluded
2. **Audit Trail:** Compliance requirement for data modifications
3. **Analysis:** Can report "X responses excluded due to incompleteness"

---

## Consequences

### Benefits

**Data Integrity:**
- Original data never lost (complete audit trail)
- Every uploaded Excel preserved exactly as received
- Historical analysis possible (include deleted data)

**User Experience:**
- Reversible deletions (safety net for mistakes)
- Clear feedback on why responses excluded
- "Undo" functionality without complex restore

**Compliance:**
- GDPR-friendly (can show deletion history)
- Audit trail for data modifications
- Option to add hard delete later if needed

**Development:**
- Simple implementation (boolean flags)
- No backup/restore infrastructure needed
- Helper functions hide filtering complexity

### Tradeoffs

**Query Filtering Overhead:**
- Every SELECT must include `WHERE is_deleted = FALSE`
  - Impact: Extra WHERE clause (~1μs per query)
  - Mitigation: Helper functions (get_form_by_id filters automatically)
  - Acceptable: Negligible at target scale (<100 forms)

**Database Growth:**
- Deleted data still stored (database never shrinks)
  - Impact: ~5-10MB per deleted form (acceptable)
  - Mitigation: Admin can hard delete old forms if needed
  - Benefit: Storage cheap, data integrity expensive

**Developer Discipline:**
- Must remember to filter soft-deleted records
  - Impact: Risk of including deleted data in results
  - Mitigation: All get_* functions filter by default
  - Enforcement: Code review checklist

**Soft Delete Leakage:**
- Foreign key constraints don't prevent "deleting" referenced records
  - Impact: Form marked deleted but questions still exist
  - Mitigation: CASCADE soft delete (mark children as deleted too)
  - Note: Not implemented in Phase 1 (defer to Phase 2)

---

## Implementation

### Phase 1 Deliverables (Completed)

**1. Schema Changes (schema.py)**

```sql
-- forms table
is_deleted BOOLEAN DEFAULT FALSE

-- responses table
is_excluded BOOLEAN DEFAULT FALSE
exclusion_reason TEXT
```

**2. CRUD Operations (operations.py)**

**Delete Form (Soft):**
```python
def delete_form(form_id: int, soft: bool = True):
    if soft:
        # Mark as deleted
        return execute_update(
            "UPDATE forms SET is_deleted = TRUE WHERE id = ?",
            (form_id,)
        )
    else:
        # Hard delete (not exposed in UI)
        return execute_update(
            "DELETE FROM forms WHERE id = ?",
            (form_id,)
        )
```

**Get Forms (Filter Deleted):**
```python
def get_forms(include_deleted: bool = False):
    if include_deleted:
        query = "SELECT * FROM forms"
    else:
        query = "SELECT * FROM forms WHERE is_deleted = FALSE"
    return execute_query(query)
```

**Mark Response Excluded:**
```python
def mark_response_excluded(response_id: int, excluded: bool, reason: str = None):
    return execute_update(
        "UPDATE responses SET is_excluded = ?, exclusion_reason = ? WHERE id = ?",
        (excluded, reason, response_id)
    )
```

**Get Responses (Filter Excluded):**
```python
def get_responses_by_form(form_id: int, include_excluded: bool = False):
    if include_excluded:
        query = "SELECT * FROM responses WHERE form_id = ?"
    else:
        query = "SELECT * FROM responses WHERE form_id = ? AND is_excluded = FALSE"
    return execute_query(query, (form_id,))
```

**3. UI Integration (Phase 2)**
- Upload & Edit page shows "Excluded" badge on responses
- Option to exclude/include individual responses
- Dropdown to provide exclusion reason
- Forms list filters out deleted forms by default

---

## Operational Guidelines

### For Developers

**✅ Correct Pattern:**
```python
# Always filter soft-deleted by default
forms = get_forms()  # Only active forms
responses = get_responses_by_form(form_id)  # Only included responses

# Explicitly include if needed
all_forms = get_forms(include_deleted=True)
all_responses = get_responses_by_form(form_id, include_excluded=True)
```

**❌ Anti-Pattern:**
```python
# Don't query tables directly without filtering
forms = execute_query("SELECT * FROM forms")  # Includes deleted!
```

**✅ Use Helper Functions:**
```python
# Helper functions handle filtering automatically
from src.database.operations import get_forms, get_responses_by_form

forms = get_forms()  # Automatically filters is_deleted=FALSE
```

### For Users (UI)

**Excluding a Response:**
1. Navigate to Upload & Edit page
2. Find response in table
3. Click "Exclude" button
4. Select reason from dropdown:
   - "Incomplete response"
   - "Test submission"
   - "Duplicate"
   - "Invalid data"
   - "Other" (with text input)
5. Response marked excluded, shown with badge

**Un-excluding a Response:**
1. Check "Show excluded responses" checkbox
2. Find excluded response (shown with "Excluded" badge)
3. Click "Include" button
4. Response back in analysis

**"Deleting" a Form:**
1. Navigate to Settings page
2. Select form from list
3. Click "Delete Form" button
4. Confirmation dialog: "Mark as deleted? (Data preserved)"
5. Form hidden from dropdown lists

---

## Related Decisions

**Depends on:**
- **ADR-002** (Database Schema Design) - Schema includes soft delete columns

**Implemented by:**
- src/database/schema.py (is_deleted, is_excluded columns)
- src/database/operations.py (delete_form, mark_response_excluded functions)

**Related to:**
- **ADR-003** (Connection Management) - Transactions ensure atomic soft deletes

---

## Future Considerations

**Phase 2-4 Will Extend This Pattern:**
- Cascade soft deletes (delete form → mark all questions/responses deleted)
- UI for viewing deleted forms (Settings page "Show Deleted" checkbox)
- Bulk exclusion (exclude all responses matching criteria)
- Exclusion statistics in reports ("87 responses, 3 excluded")

**GDPR Compliance (Future):**
- Add hard delete functionality for "right to be forgotten"
- Add deleted_at timestamp for audit trail
- Add deleted_by user tracking (if multi-user)
- Export deletion log for compliance reporting

**Performance Optimization (If Needed):**
- Partial index: `CREATE INDEX idx_active_forms ON forms(id) WHERE is_deleted = FALSE`
- Archive old deleted data to separate database (yearly)
- Vacuum old soft-deleted records (admin function)

---

## Success Criteria (Validated)

✅ Forms can be soft-deleted without data loss
✅ Responses can be excluded with reason tracking
✅ get_forms() automatically filters deleted forms
✅ get_responses_by_form() automatically filters excluded responses
✅ include_deleted and include_excluded parameters work correctly
✅ test_phase1.py confirms soft delete operations work
✅ Database retains all original data (no DELETE without WHERE)
