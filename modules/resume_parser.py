"""Read resume text from PDF and DOCX files and check that it is usable."""

import re
import unicodedata
from io import BytesIO
from pathlib import Path

import docx
import pymupdf

SUPPORTED_TYPES = ["pdf", "docx"]
MIN_RESUME_WORDS = 30
MIN_JOB_WORDS = 20


class ResumeError(Exception):
    """A problem with a resume, described in words the user can act on."""


def extract_text(file_name: str, data: bytes) -> str:
    """Return the text of an uploaded resume.

    Raises ResumeError if the file is unsupported, empty or unreadable.
    """
    extension = Path(file_name).suffix.lower().lstrip(".")
    if extension not in SUPPORTED_TYPES:
        raise ResumeError("This file type is not supported. Upload a PDF or DOCX file.")
    if not data:
        raise ResumeError("This file is empty. Choose another file.")

    try:
        text = _read_pdf(data) if extension == "pdf" else _read_docx(data)
    except ResumeError:
        raise
    except Exception as error:
        # Damaged files can fail in many different ways inside the libraries.
        raise ResumeError(
            "This file could not be read. It may be damaged. "
            "Save it again, or paste the text instead."
        ) from error

    text = clean_text(text)
    if not text:
        raise ResumeError(
            "No text was found. The file may be a scanned image. "
            "Paste the text instead."
        )
    return text


def clean_text(text: str) -> str:
    """Tidy up characters and spacing, but keep the line breaks.

    Line breaks are kept because they help to find resume sections later.
    """
    # NFKC turns special characters, such as the joined "ﬁ", into plain letters.
    text = unicodedata.normalize("NFKC", text).replace("\x00", "")
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def count_words(text: str) -> int:
    """Count the words in a text. Symbols on their own are not counted."""
    return sum(any(char.isalnum() for char in word) for word in text.split())


def _read_pdf(data: bytes) -> str:
    """Read the text of every page in a PDF."""
    with pymupdf.open(stream=data, filetype="pdf") as document:
        if document.needs_pass:
            raise ResumeError(
                "This PDF is password protected. Remove the password, "
                "or paste the text instead."
            )
        return "\n".join(page.get_text() for page in document)


def _read_docx(data: bytes) -> str:
    """Read page headers, paragraphs and tables from a Word document."""
    document = docx.Document(BytesIO(data))
    lines = []

    # Contact details are often placed in the page header.
    for section in document.sections:
        if not section.header.is_linked_to_previous:
            lines.extend(_read_blocks(section.header))

    lines.extend(_read_blocks(document))
    return "\n".join(lines)


def _read_blocks(container) -> list[str]:
    """Read paragraphs and tables in the order in which they appear."""
    lines = []
    for block in container.iter_inner_content():
        if hasattr(block, "rows"):  # a table
            seen_cells = set()  # merged cells are returned more than once
            for row in block.rows:
                for cell in row.cells:
                    if cell._tc not in seen_cells:
                        seen_cells.add(cell._tc)
                        lines.extend(_read_blocks(cell))
        else:  # a paragraph
            lines.append(block.text)
    return lines
