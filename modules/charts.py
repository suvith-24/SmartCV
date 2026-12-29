"""Plotly charts used in the app."""

import pandas as pd
import plotly.graph_objects as go

BRAND_COLOR = "#0F766E"
TRACK_COLOR = "#CFE5E2"  # a lighter shade of the brand color
# These two colors are easy to tell apart, also for color-blind people.
STATUS_COLORS = {"Matched": "#008573", "Missing": "#B45309"}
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


def create_category_chart(counts: pd.DataFrame) -> go.Figure:
    """Draw the matched and missing skills in each category as stacked bars.

    `counts` has one row for each category and one column for each status.
    """
    figure = go.Figure()
    for status, color in STATUS_COLORS.items():
        values = counts[status]
        figure.add_bar(
            name=status,
            x=values,
            y=counts.index,
            orientation="h",
            marker={"color": color, "line": {"color": "white", "width": 2}},
            text=[value or "" for value in values],  # no label on empty bars
            textposition="inside",
            insidetextanchor="middle",
            textangle=0,
            textfont={"color": "white", "size": 15},
            hovertemplate=f"%{{y}}<br>{status}: %{{x}}<extra></extra>",
        )
    _style_bar_chart(figure, row_count=len(counts), row_height=48)
    return figure


def create_keyword_chart(keywords: pd.DataFrame) -> go.Figure:
    """Draw how often each keyword appears in the job description.

    The color shows whether the keyword also appears in the resume.
    """
    figure = go.Figure()
    for name, color, is_group in [
        ("In your resume", STATUS_COLORS["Matched"], keywords["In resume"] > 0),
        ("Missing", STATUS_COLORS["Missing"], keywords["In resume"] == 0),
    ]:
        rows = keywords[is_group]
        figure.add_bar(
            name=name,
            x=rows["In job description"],
            y=rows["Keyword"],
            orientation="h",
            marker_color=color,
            text=rows["In job description"],
            textposition="outside",
            cliponaxis=False,
            customdata=rows["In resume"],
            hovertemplate=(
                "%{y}<br>In job description: %{x}"
                "<br>In your resume: %{customdata}<extra></extra>"
            ),
        )
    _style_bar_chart(figure, row_count=len(keywords), row_height=36)
    # Keep the ranking. Otherwise Plotly would group the bars by color.
    figure.update_yaxes(categoryorder="array", categoryarray=keywords["Keyword"])
    return figure


def _style_bar_chart(figure: go.Figure, row_count: int, row_height: int) -> None:
    """Give horizontal bar charts the same simple look."""
    figure.update_layout(
        barmode="stack",
        bargap=0.4,
        height=90 + row_height * row_count,
        margin={"l": 5, "r": 25, "t": 5, "b": 5},
        font={"family": FONT, "size": 15, "color": TEXT_COLOR},
        showlegend=True,
        legend={
            "orientation": "h",
            "x": 0,
            "y": 1.02,
            "yanchor": "bottom",
            "traceorder": "normal",
            "itemclick": False,
            "itemdoubleclick": False,
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    # The numbers are printed on the bars, so the axis is not needed.
    figure.update_xaxes(visible=False, fixedrange=True)
    figure.update_yaxes(
        autorange="reversed", automargin=True, ticksuffix="  ", fixedrange=True
    )
