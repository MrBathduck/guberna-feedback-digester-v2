"""
Compare Forms Page - Guberna Feedback Digester V2

This page handles:
- Selecting multiple forms for comparison
- Matching questions across forms
- Side-by-side comparison
- Trend analysis (3+ forms)

Status: Phase 1 - Empty shell (ready for Phase 4 implementation)
"""

import streamlit as st


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="Compare Forms - Guberna Feedback Digester V2",
    page_icon="🔍",
    layout="wide",
)


# =============================================================================
# PAGE HEADER
# =============================================================================

st.title("🔍 Compare Forms")

st.markdown("""
Compare feedback across multiple events to track trends and improvements.

**What this page does:**
1. Select 2+ forms for comparison
2. Match questions by exact display name
3. Show side-by-side comparison tables
4. Generate trend charts (for 3+ forms)
5. Calculate delta (Δ) changes

**How Question Matching Works:**
- Forms are matched by **exact display name** match
- Normalize question names in Upload & Edit page first
- Example: "Hoe tevreden bent u?" → "Satisfaction" in both forms

---
""")


# =============================================================================
# PLACEHOLDER CONTENT (Phase 4 Implementation)
# =============================================================================

st.info("🚧 **Phase 1: Foundation Complete**")

st.markdown("""
This page will be implemented in **Phase 4: Export & Comparison**.

**Planned Features:**
- ✅ Multi-select form picker
- ✅ Question matching by display name
- ✅ Comparison table with Δ changes
- ✅ Side-by-side bar charts
- ✅ Trend line charts (3+ forms)
- ✅ Word frequency comparison (text questions)

**Implementation Timeline:**
- Phase 4 (Week 5): Comparison logic and charts
""")


# =============================================================================
# TEMP PLACEHOLDER UI
# =============================================================================

st.subheader("Select Forms to Compare")
st.write("📁 Multi-select form picker will appear here in Phase 4")

st.subheader("Matched Questions")
st.write("📋 Comparison table will appear here")

st.subheader("Trend Charts")
st.write("📈 Trend visualization will appear here (for 3+ forms)")


# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")
st.caption("Phase 1 Complete | Ready for Phase 4 Implementation")
