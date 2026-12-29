"""Create a PDF report of the analysis with ReportLab."""

from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.graphics.shapes import Drawing, Rect, String, Wedge
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from modules.analysis import Analysis
from modules.charts import BRAND_COLOR, STATUS_COLORS, TEXT_COLOR, TRACK_COLOR
from modules.job_summary import summarize_job
from modules.skill_analyzer import MATCHED, MISSING

MARGIN = 20 * mm
PADDING = 6  # ReportLab adds this space inside the margins
PAGE_WIDTH = A4[0] - 2 * (MARGIN + PADDING)
GRAY = HexColor("#5B6B73")
LINE_COLOR = HexColor("#D5DEDD")

BODY = ParagraphStyle(
    "Body", fontName="Helvetica", fontSize=10, leading=14, textColor=TEXT_COLOR
)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=8.5, leading=12, textColor=GRAY)
CENTERED = ParagraphStyle("Centered", parent=BODY, alignment=TA_CENTER)
TITLE = ParagraphStyle(
    "Title", parent=BODY, fontName="Helvetica-Bold", fontSize=22, leading=28
)
HEADING = ParagraphStyle(
    "Heading",
    parent=BODY,
    fontName="Helvetica-Bold",
    fontSize=14,
    leading=18,
    spaceBefore=16,
    spaceAfter=6,
    keepWithNext=True,
)


def create_report(
    results: Analysis, job_text: str, job_title: str = "", created: date | None = None
) -> bytes:
    """Return the report as the content of a PDF file."""
    story = [
        *_make_header(job_title, created or date.today()),
        *_make_scores(results),
        *_make_job_summary(job_text),
        *_make_skills(results),
        *_make_keywords(results.keywords),
        *_make_sections(results.sections),
        *_make_recommendations(results.recommendations),
    ]
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        title="SmartCV resume report",
        author="SmartCV",
    )
    document.build(story, onFirstPage=_draw_footer, onLaterPages=_draw_footer)
    return buffer.getvalue()


# --- Parts of the report ---


def _make_header(job_title: str, created: date) -> list:
    subtitle = f"Created on {created.day} {created:%B %Y}"
    if job_title:
        subtitle = f"Job: {_clean(job_title)}<br/>{subtitle}"
    return [
        Paragraph("SmartCV resume report", TITLE),
        Paragraph(subtitle, BODY),
        Spacer(1, 12),
    ]


def _make_scores(results: Analysis) -> list:
    if results.skill_coverage is None:
        coverage = Paragraph("No known skills were found in the job.", CENTERED)
    else:
        coverage = _draw_ring(results.skill_coverage)

    table = Table(
        [
            [_draw_ring(results.match_score), coverage],
            [
                Paragraph("<b>Match score</b><br/>Similarity of the texts", CENTERED),
                Paragraph(
                    "<b>Skill coverage</b><br/>Job skills found in the resume", CENTERED
                ),
            ],
        ],
        colWidths=[PAGE_WIDTH / 2] * 2,
    )
    table.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
            ]
        )
    )
    return [
        table,
        Spacer(1, 8),
        Paragraph(
            "The match score is an estimate of text similarity. It is not the chance "
            "of being hired.",
            SMALL,
        ),
    ]


def _make_job_summary(job_text: str) -> list:
    sentences = summarize_job(job_text)
    if not sentences:
        return []
    return [
        Paragraph("Job description summary", HEADING),
        _make_list([_clean(sentence) for sentence in sentences]),
        Paragraph("These sentences are quoted from the job description.", SMALL),
    ]


def _make_skills(results: Analysis) -> list:
    if results.skill_categories.empty:
        return []

    story = [
        Paragraph("Job skills", HEADING),
        _draw_category_bars(results.skill_categories),
    ]
    for status in (MATCHED, MISSING):
        skills = results.skills[results.skills["Status"] == status]
        lines = [f"<b>{status} skills ({len(skills)})</b>"]
        for category, rows in skills.groupby("Category", sort=False):
            lines.append(f"{_clean(category)}: {_clean(', '.join(rows['Skill']))}")
        if skills.empty:
            lines.append("None")
        story.append(KeepTogether([Spacer(1, 6), Paragraph("<br/>".join(lines), BODY)]))
    return story


def _make_keywords(keywords: pd.DataFrame) -> list:
    if keywords.empty:
        return []

    rows = [[Paragraph(f"<b>{name}</b>", BODY) for name in keywords.columns]]
    for keyword, in_job, in_resume, status in keywords.itertuples(index=False):
        color = STATUS_COLORS["Missing" if in_resume == 0 else "Matched"]
        label = f'<font color="{color}"><b>{status}</b></font>'
        cells = [_clean(keyword), str(in_job), str(in_resume), label]
        rows.append([Paragraph(cell, BODY) for cell in cells])

    shares = (0.4, 0.25, 0.18, 0.17)
    table = Table(rows, colWidths=[PAGE_WIDTH * share for share in shares])
    table.setStyle(
        TableStyle(
            [
                ("LINEBELOW", (0, 0), (-1, -1), 0.5, LINE_COLOR),
                ("BACKGROUND", (0, 0), (-1, 0), HexColor("#F1F5F4")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    note = "The numbers show how often each keyword appears."
    return [
        KeepTogether(
            [
                Paragraph("Main job keywords", HEADING),
                table,
                Spacer(1, 4),
                Paragraph(note, SMALL),
            ]
        )
    ]


def _make_sections(sections: dict[str, bool]) -> list:
    found = [name for name, is_found in sections.items() if is_found]
    missing = [name for name, is_found in sections.items() if not is_found]
    text = (
        f"<b>Found:</b> {', '.join(found) or 'None'}<br/>"
        f"<b>Not found:</b> {', '.join(missing) or 'None'}"
    )
    return [
        KeepTogether([Paragraph("Resume sections", HEADING), Paragraph(text, BODY)])
    ]


def _make_recommendations(recommendations: list) -> list:
    story = [
        Paragraph("How to improve your resume", HEADING),
        Paragraph(
            "Only add skills, keywords and experience that you genuinely have.", BODY
        ),
        Spacer(1, 6),
    ]
    if not recommendations:
        story.append(Paragraph("SmartCV has no suggestions for this resume.", BODY))
    items = [
        f"<b>{_clean(item.title)}</b> ({item.priority.lower()})<br/>"
        f"{_clean(item.advice)}"
        for item in recommendations
    ]
    if items:
        story.append(_make_list(items))
    return story


# --- Drawings and helpers ---


def _draw_ring(score: float) -> Drawing:
    """Draw a percentage as a circular progress indicator."""
    size, center, radius, hole = 110, 55, 52, 41
    drawing = Drawing(size, size)
    # Angles start at the right. 90 degrees is the top of the circle.
    drawing.add(_make_arc(center, radius, hole, -270, 90, TRACK_COLOR))
    if score > 0:
        start = 90 - 360 * score / 100
        drawing.add(_make_arc(center, radius, hole, start, 90, BRAND_COLOR))
    drawing.add(
        String(
            center,
            center - 8,
            f"{score:.0f}%",
            fontName="Helvetica-Bold",
            fontSize=22,
            fillColor=HexColor(TEXT_COLOR),
            textAnchor="middle",
        )
    )
    return drawing


def _make_arc(center, radius, hole, start, end, color) -> Wedge:
    return Wedge(
        center,
        center,
        radius,
        start,
        end,
        radius1=hole,
        annular=(end - start == 360),
        fillColor=HexColor(color),
        strokeColor=None,
    )


def _draw_category_bars(counts: pd.DataFrame) -> Drawing:
    """Draw the matched and missing skills in each category as stacked bars."""
    row_height, bar_height, label_width = 20, 13, 145
    height = row_height * (len(counts) + 1)
    drawing = Drawing(PAGE_WIDTH, height)
    unit = (PAGE_WIDTH - label_width) / counts.sum(axis=1).max()

    x = label_width
    for status, color in STATUS_COLORS.items():
        y = height - 12
        drawing.add(Rect(x, y, 8, 8, fillColor=HexColor(color), strokeColor=None))
        drawing.add(String(x + 12, y + 1, status, fontSize=9, fillColor=GRAY))
        x += 70

    for row, (category, values) in enumerate(counts.iterrows()):
        y = height - row_height * (row + 2) + 4
        name = _to_supported_text(str(category))
        drawing.add(
            String(
                label_width - 8,
                y + 3,
                name,
                fontSize=9.5,
                fillColor=HexColor(TEXT_COLOR),
                textAnchor="end",
            )
        )
        x = label_width
        for status, color in STATUS_COLORS.items():
            width = unit * values[status]
            if width == 0:
                continue
            fill = HexColor(color)
            drawing.add(
                Rect(x, y, width, bar_height, fillColor=fill, strokeColor=white)
            )
            drawing.add(
                String(
                    x + width / 2,
                    y + 3,
                    str(values[status]),
                    fontName="Helvetica-Bold",
                    fontSize=9,
                    fillColor=white,
                    textAnchor="middle",
                )
            )
            x += width
    return drawing


def _make_list(items: list[str]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, BODY), spaceAfter=5) for item in items],
        bulletType="bullet",
        start="•",
        leftIndent=12,
        bulletColor=HexColor(BRAND_COLOR),
    )


def _draw_footer(canvas, document) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GRAY)
    canvas.drawString(MARGIN + PADDING, 11 * mm, "Created locally with SmartCV")
    right = A4[0] - MARGIN - PADDING
    canvas.drawRightString(right, 11 * mm, f"Page {document.page}")
    canvas.restoreState()


def _to_supported_text(text: str) -> str:
    """Replace characters that the standard PDF fonts cannot show with "?"."""
    return text.encode("cp1252", errors="replace").decode("cp1252")


def _clean(text: str) -> str:
    """Prepare text for a Paragraph, which reads < and & as formatting."""
    return escape(_to_supported_text(text))
