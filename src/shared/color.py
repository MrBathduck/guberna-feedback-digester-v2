"""
GUBERNA Brand Color Palette

Official colors from GUBERNA branding guidelines.
Use these colors consistently across all charts, visualizations, and UI elements.
"""

# =============================================================================
# GUBERNA BRAND COLORS
# =============================================================================

GUBERNA_COLORS = {
    # Primary Colors
    'white': '#FFFFFF',           # Backgrounds, text on dark
    'navy_blue': '#1D205E',       # Primary brand color, titles
    'cream': '#F9F6F2',           # Secondary background, alternating sections

    # Accent Colors
    'deep_blue': '#30368C',       # Accent color, highlights
    'bright_blue': '#003499',     # Links, interactive elements
    'gold': '#DAC579',            # Accent, highlights, icons

    # Status & Data Colors
    'green': '#02AE66',           # Success states, positive metrics
    'teal': '#0092BD',            # Charts, data visualization
    'purple': '#8D4199',          # Charts, data visualization

    # Chart data colors (for ratings, gauges, etc.)
    'red': '#E74C3C',             # Low ratings, errors, detractors
    'orange': '#F39C12',          # Medium ratings, warnings, passives
    'yellow': '#F1C40F',          # Neutral, middle values
    'gray': '#95A5A6',            # Disabled, neutral elements
}


# =============================================================================
# CHART COLOR PALETTES
# =============================================================================

# Primary palette for multi-series charts (ordered by preference)
GUBERNA_PALETTE = [
    '#0092BD',  # Teal
    '#8D4199',  # Purple
    '#003499',  # Bright Blue
    '#02AE66',  # Green
    '#DAC579',  # Gold
    '#30368C',  # Deep Blue
]

# Extended palette for charts with many series (10+ series)
GUBERNA_CHART_COLORS = [
    '#0092BD',  # Teal
    '#8D4199',  # Purple
    '#003499',  # Bright Blue
    '#02AE66',  # Green
    '#DAC579',  # Gold
    '#30368C',  # Deep Blue
    '#FF6B6B',  # Coral (supplementary)
    '#4ECDC4',  # Turquoise (supplementary)
    '#95E1D3',  # Mint (supplementary)
    '#F38181',  # Pink (supplementary)
]

# Sentiment colors (for NPS, ratings, etc.)
GUBERNA_SENTIMENT = {
    'positive': '#02AE66',    # Green
    'neutral': '#DAC579',     # Gold
    'negative': '#FF6B6B',    # Coral/Red
}

# Status colors (for UI elements)
GUBERNA_STATUS = {
    'success': '#02AE66',     # Green
    'warning': '#DAC579',     # Gold
    'error': '#FF6B6B',       # Coral/Red
    'info': '#0092BD',        # Teal
}

# Likert scale colors (5-point scale: Zwak → Uitstekend)
# Used for stacked bar charts with rating categories
GUBERNA_LIKERT_SCALE = {
    'zwak': '#FF6B6B',         # Coral/Red (negative)
    'minder_goed': '#F39C12',  # Orange (warning)
    'goed': '#DAC579',         # Gold (neutral)
    'zeer_goed': '#0092BD',    # Teal (positive)
    'uitstekend': '#02AE66',   # Green (very positive)
}


# =============================================================================
# TYPOGRAPHY
# =============================================================================

GUBERNA_FONTS = {
    'family': 'Aptos, Segoe UI, Helvetica Neue, Arial, sans-serif',
    'title_size': 36,         # Cover slide titles
    'heading_size': 20,       # Section headings
    'body_size': 14,          # Body text
    'body_large': 18,         # Large body text
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def get_guberna_color(color_name: str) -> str:
    """Get a GUBERNA color by name.

    Args:
        color_name: Name of the color (e.g., 'navy_blue', 'teal', 'green')

    Returns:
        Hex color code, or navy_blue as default if not found
    """
    return GUBERNA_COLORS.get(color_name.lower(), GUBERNA_COLORS['navy_blue'])


def apply_guberna_style_to_plotly(fig, title: str = None):
    """Apply GUBERNA branding to a Plotly figure.

    Args:
        fig: Plotly figure object
        title: Optional chart title (uses existing title if not provided)

    Returns:
        Modified figure with GUBERNA styling
    """
    # Update layout with GUBERNA colors and fonts
    fig.update_layout(
        # Typography
        font=dict(
            family=GUBERNA_FONTS['family'],
            size=GUBERNA_FONTS['body_size'],
            color=GUBERNA_COLORS['navy_blue']
        ),
        title_font=dict(
            family=GUBERNA_FONTS['family'],
            size=GUBERNA_FONTS['heading_size'],
            color=GUBERNA_COLORS['navy_blue'],
        ),

        # Colors
        plot_bgcolor=GUBERNA_COLORS['cream'],
        paper_bgcolor=GUBERNA_COLORS['white'],
        colorway=GUBERNA_PALETTE,

        # Grid
        xaxis=dict(
            gridcolor='#E0E0E0',
            zerolinecolor='#CCCCCC'
        ),
        yaxis=dict(
            gridcolor='#E0E0E0',
            zerolinecolor='#CCCCCC'
        )
    )

    # Update title if provided
    if title:
        fig.update_layout(title=title)

    return fig


def get_rating_color(value: float, min_val: float = 1.0, max_val: float = 5.0) -> str:
    """Get color for a rating value using GUBERNA colors.

    Args:
        value: Rating value
        min_val: Minimum possible rating
        max_val: Maximum possible rating

    Returns:
        Hex color code (green for high, gold for medium, coral for low)
    """
    if value >= (max_val - min_val) * 0.7 + min_val:
        return GUBERNA_SENTIMENT['positive']  # High rating
    elif value >= (max_val - min_val) * 0.4 + min_val:
        return GUBERNA_SENTIMENT['neutral']   # Medium rating
    else:
        return GUBERNA_SENTIMENT['negative']  # Low rating


def get_nps_category_color(nps_score: float) -> str:
    """Get color for NPS score category.

    Args:
        nps_score: NPS score (-100 to 100)

    Returns:
        Hex color code based on NPS category
    """
    if nps_score >= 50:
        return GUBERNA_SENTIMENT['positive']  # Excellent
    elif nps_score >= 0:
        return GUBERNA_SENTIMENT['neutral']   # Good
    else:
        return GUBERNA_SENTIMENT['negative']  # Needs improvement


def get_likert_colors() -> list:
    """Get ordered list of colors for 5-point Likert scale.

    Returns ordered colors from negative to positive for stacked bar charts:
    [Zwak, Minder goed, Goed, Zeer goed, Uitstekend]

    Returns:
        List of 5 hex color codes

    Example:
        >>> colors = get_likert_colors()
        >>> # Use in Plotly stacked bar chart
        >>> fig = go.Figure(data=[
        ...     go.Bar(name='Zwak', marker_color=colors[0], ...),
        ...     go.Bar(name='Minder goed', marker_color=colors[1], ...),
        ... ])
    """
    return [
        GUBERNA_LIKERT_SCALE['zwak'],
        GUBERNA_LIKERT_SCALE['minder_goed'],
        GUBERNA_LIKERT_SCALE['goed'],
        GUBERNA_LIKERT_SCALE['zeer_goed'],
        GUBERNA_LIKERT_SCALE['uitstekend'],
    ]


# =============================================================================
# MODULE EXPORTS
# =============================================================================

__all__ = [
    # Color dictionaries
    'GUBERNA_COLORS',
    'GUBERNA_PALETTE',
    'GUBERNA_CHART_COLORS',
    'GUBERNA_SENTIMENT',
    'GUBERNA_STATUS',
    'GUBERNA_LIKERT_SCALE',
    'GUBERNA_FONTS',

    # Helper functions
    'get_guberna_color',
    'apply_guberna_style_to_plotly',
    'get_rating_color',
    'get_nps_category_color',
    'get_likert_colors',
]