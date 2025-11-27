"""
Guberna Feedback Digester V2 - Main Application

A web application for analyzing Microsoft Forms event feedback.
Built with Streamlit, pandas, Plotly, and SQLite.

Author: @agent-developer
Date: 2025-11-25
"""

import streamlit as st
from pathlib import Path

# Import database initialization
from src.database import initialize_database, verify_schema


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="Guberna Feedback Digester V2",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =============================================================================
# DATABASE INITIALIZATION
# =============================================================================

def init_app():
    """Initialize the application on first run."""
    # Ensure database exists and is initialized
    db_path = "data/app.db"

    if not Path(db_path).exists():
        st.info("Initializing database for first time...")
        try:
            initialize_database(db_path)
            st.success("Database initialized successfully!")
        except Exception as e:
            st.error(f"Failed to initialize database: {e}")
            st.stop()
    else:
        # Verify schema is complete
        schema_status = verify_schema(db_path)
        missing_tables = [table for table, exists in schema_status.items() if not exists]

        if missing_tables:
            st.warning(f"Database schema incomplete. Missing tables: {missing_tables}")
            st.info("Re-initializing database...")
            try:
                initialize_database(db_path)
                st.success("Database schema updated!")
            except Exception as e:
                st.error(f"Failed to update database: {e}")
                st.stop()


# Initialize app on startup
init_app()


# =============================================================================
# MAIN PAGE CONTENT
# =============================================================================

st.title("📊 Guberna Feedback Digester V2")

st.markdown("""
Welcome to the **Guberna Feedback Digester V2** - your tool for analyzing Microsoft Forms
event feedback with professional visualizations and reports.

### Getting Started

Use the sidebar navigation to access different features:

1. **📤 Upload & Edit** - Upload Excel/CSV files and edit question names
2. **📊 Analysis** - View detailed analytics and charts
3. **🔍 Compare** - Compare feedback across multiple events
4. **⚙️ Settings** - Configure app settings and manage data

### Quick Guide

#### First Time Use:
1. Navigate to **Upload & Edit** page
2. Upload your Microsoft Forms export (Excel or CSV)
3. Review auto-detected questions and speakers
4. Edit display names if needed
5. Navigate to **Analysis** to view results

#### Features:
- ✅ Auto-detect 9 question types (rating, text, yes/no, Likert, etc.)
- ✅ Extract speaker names from question text
- ✅ Generate professional charts with GUBERNA branding
- ✅ Export to Excel and PNG
- ✅ Compare feedback across multiple events
- ✅ Word frequency analysis for text responses

### System Information

**Version:** 1.0.0 (MVP)
**Database:** SQLite (local storage)
**Status:** ✅ Ready
""")

# Show database statistics in expandable section
with st.expander("📊 Database Statistics"):
    try:
        from src.database.operations import get_database_stats

        stats = get_database_stats()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Forms Uploaded", stats.get('forms', 0))
            st.metric("Total Questions", stats.get('questions', 0))

        with col2:
            st.metric("Total Responses", stats.get('responses', 0))
            st.metric("Speakers", stats.get('speakers', 0))

        with col3:
            st.metric("Question Matches", stats.get('question_matches', 0))

    except Exception as e:
        st.error(f"Could not load database statistics: {e}")


# Show helpful tips
st.markdown("""
---

### Tips & Best Practices

**Question Names:**
- Normalize question names across forms to enable comparison
- Use clear, concise display names
- Example: "Hoe tevreden bent u?" → "Satisfaction"

**Speaker Tags:**
- Speakers are auto-extracted from "(Name & Name)" patterns
- You can manually add or edit speakers
- Use consistent speaker names across forms

**Data Quality:**
- Review auto-detected question types before analysis
- Mark incomplete responses as excluded (don't delete)
- Keep original data intact (only edit display names)

**Export:**
- Charts export at 1200x800px (high quality)
- Excel exports include 3 sheets: Summary, Per Question, Per Speaker
- All exports include metadata for reference

---

📚 **Need Help?** Check the documentation in `CLAUDE.md` and `Technical Specification.md`
""")


# Footer
st.markdown("""
---
<div style='text-align: center; color: #666; font-size: 0.9em;'>
    Guberna Feedback Digester V2 | Built with Streamlit, pandas, and Plotly
</div>
""", unsafe_allow_html=True)
