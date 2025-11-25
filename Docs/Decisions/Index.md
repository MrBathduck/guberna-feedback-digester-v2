# Architecture Decision Records Index

**Last Updated:** 2025-11-25

This index tracks all architecture decisions made for the Guberna Feedback Digester V2 project. ADRs are immutable once created. If a decision changes, create a new superseding ADR.

---

## Active Decisions (Current)

### Technical Stack & Infrastructure
- **[ADR-001: Tech Stack Decision](ADR-001-tech-stack.md)** (2025-11-25)
  - Python 3.11+, Streamlit, pandas, Plotly, SQLite
  - Decision: Use Streamlit for rapid MVP development (6 weeks)
  - Rationale: Purpose-built for data analysis, <2 sec performance validated

### Data Processing & Analysis
*No ADRs yet*

### UI/UX & Visualization
*No ADRs yet*

### Database & Storage
*No ADRs yet*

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

**Project Status:** Architecture design complete, ready for Phase 1 implementation
**Total ADRs:** 1
**Active ADRs:** 1
**Superseded ADRs:** 0

**Next ADR Number:** ADR-002
