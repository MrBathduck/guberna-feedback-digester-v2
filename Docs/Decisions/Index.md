# Architecture Decision Records Index

**Last Updated:** 2025-11-26

This index tracks all architecture decisions made for the Guberna Feedback Digester V2 project. ADRs are immutable once created. If a decision changes, create a new superseding ADR.

---

## How to Use This Index

**When starting work:**
1. Read [Claude.md](../../Claude.md) for project overview
2. Read this INDEX.md to understand all architectural decisions
3. Read specific ADRs relevant to your current task

**When creating new ADR:**
1. Invoke `@agent-adr-writer` with decision details
2. Agent creates ADR-XXX file in this directory
3. **Manually update this INDEX.md** with new entry
4. Update "Active Decisions" section with categorized link
5. Update "All Decisions" section with chronological entry
6. Update "Recent Decisions" in Claude.md

**When superseding an ADR:**
1. Create new ADR documenting the change
2. Move old ADR from "Active" to "Superseded" section
3. Add reference: ~~ADR-001~~ → See ADR-005
4. Update Claude.md "Recent Decisions"

---

## Quick Reference

**Project Status:** Phase 2 (Data Ingestion) nearly complete - Phase 3 (Analysis) next
**Total ADRs:** 4
**Active ADRs:** 4
**Superseded ADRs:** 0

**Next ADR Number:** ADR-005

---

## Active Decisions (Current)

### Technical Stack & Infrastructure
- **[ADR-001: Tech Stack Decision](ADR-001-tech-stack.md)** (2025-11-25)
  Streamlit for rapid MVP development, validated <2 sec performance

### Data Processing & Analysis
*No ADRs yet*

### UI/UX & Visualization
*No ADRs yet*

### Database & Storage
- **[ADR-002: Database Schema Design](ADR-002-database-schema-design.md)** (2025-11-25)
  5-table normalized schema with JSON for variable Microsoft Forms columns

- **[ADR-003: Connection & Transaction Management](ADR-003-connection-transaction-management.md)** (2025-11-25)
  Thread-safe singleton pattern with context manager for Streamlit async

- **[ADR-004: Soft Deletes Pattern](ADR-004-soft-deletes-pattern.md)** (2025-11-25)
  Boolean flags (is_deleted, is_excluded) for audit trail and reversible deletions

---

## Superseded Decisions (Historical)

*None yet*

---

## All Decisions (Chronological)

1. **[ADR-001: Tech Stack Decision](ADR-001-tech-stack.md)** (2025-11-25)
   - Status: Accepted
   - Decision: Python 3.11+ with Streamlit, pandas, Plotly, SQLite
   - Context: Single-user desktop app for Microsoft Forms feedback analysis
   - Impact: Foundation for entire project architecture

2. **[ADR-002: Database Schema Design](ADR-002-database-schema-design.md)** (2025-11-25)
   - Status: Accepted
   - Decision: 5-table normalized schema with JSON storage for raw responses
   - Context: Handle variable Microsoft Forms columns, preserve audit trail
   - Impact: Foundation for all data storage and retrieval (Phase 1-4)

3. **[ADR-003: Connection & Transaction Management](ADR-003-connection-transaction-management.md)** (2025-11-25)
   - Status: Accepted
   - Decision: Singleton + thread-local storage + context manager pattern
   - Context: Thread-safe SQLite access in Streamlit async environment
   - Impact: All database operations use this pattern

4. **[ADR-004: Soft Deletes Pattern](ADR-004-soft-deletes-pattern.md)** (2025-11-25)
   - Status: Accepted
   - Decision: Default to soft deletes using boolean flags
   - Context: Data integrity, audit trail, reversible deletions
   - Impact: All "delete" operations mark records, never DROP


