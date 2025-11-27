"""
Settings Page - Guberna Feedback Digester V2

This page handles:
- App configuration
- Database management (backup/restore)
- Color scheme settings
- Export preferences

Status: Phase 1 - Empty shell (ready for Phase 4 implementation)
"""

import streamlit as st


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="Settings - Guberna Feedback Digester V2",
    page_icon="⚙️",
    layout="wide",
)


# =============================================================================
# PAGE HEADER
# =============================================================================

st.title("⚙️ Settings")

st.markdown("""
Configure application settings and manage your database.

**What this page does:**
1. View and configure app settings
2. Backup and restore database
3. Clear data (with confirmation)
4. View system information

---
""")


# =============================================================================
# PLACEHOLDER CONTENT (Phase 4 Implementation)
# =============================================================================

st.info("🚧 **Phase 1: Foundation Complete**")

st.markdown("""
This page will be implemented in **Phase 4: Export & Comparison**.

**Planned Features:**
- ✅ Database backup/restore
- ✅ Clear all data (with confirmation)
- ✅ Export preferences
- ✅ Default color schemes
- ✅ System information

**Implementation Timeline:**
- Phase 4 (Week 5): Settings and database management
""")


# =============================================================================
# TEMP PLACEHOLDER UI
# =============================================================================

st.subheader("Database Management")
st.write("💾 Backup and restore options will appear here in Phase 4")

st.subheader("Export Settings")
st.write("📤 Export preferences will appear here")

st.subheader("System Information")

# Show basic system info (this can stay in Phase 1)
try:
    from src.database.operations import get_database_stats
    import sys
    from pathlib import Path

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Database:**")
        db_path = Path("data/app.db")
        if db_path.exists():
            size_mb = db_path.stat().st_size / (1024 * 1024)
            st.write(f"- Location: `{db_path}`")
            st.write(f"- Size: {size_mb:.2f} MB")
        else:
            st.write("- Database not initialized")

    with col2:
        st.write("**System:**")
        st.write(f"- Python: {sys.version.split()[0]}")
        st.write(f"- Streamlit: {st.__version__}")

    # Database statistics
    stats = get_database_stats()
    st.write("**Database Statistics:**")
    st.json(stats)

except Exception as e:
    st.error(f"Could not load system information: {e}")


# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")
st.caption("Phase 1 Complete | Ready for Phase 4 Implementation")
