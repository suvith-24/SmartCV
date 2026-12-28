"""Plotly charts used in the app."""

import plotly.graph_objects as go

BRAND_COLOR = "#0F766E"
TRACK_COLOR = "#CFE5E2"  # a lighter shade of the brand color
TEXT_COLOR = "#1B2B34"
FONT = "Source Sans, sans-serif"  # the font Streamlit uses


def create_score_ring(score: float) -> go.Figure:
    """Draw a percentage from 0 to 100 as a circular progress indicator."""
    figure = go.Figure(
        go.Pie(
            values=[score, 100 - score],
            hole=0.8,
            sort=False,
            direction="clockwise",
            marker_colors=[BRAND_COLOR, TRACK_COLOR],
            textinfo="none",
            hoverinfo="skip",  # the value is already printed in the middle
        )
    )
    figure.add_annotation(
        text=f"<b>{score:.0f}%</b>",
        showarrow=False,
        font={"size": 48, "color": TEXT_COLOR, "family": FONT},
    )
    figure.update_layout(
        showlegend=False,
        height=230,
        margin={"l": 5, "r": 5, "t": 5, "b": 5},
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return figure
