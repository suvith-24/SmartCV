"""Tests for reading resumes. All files are created in memory."""

from io import BytesIO

import docx
import pymupdf
import pytest

from modules.resume_parser import ResumeError, clean_text, count_words, extract_text


def make_pdf(pages: list[str], **save_options) -> bytes:
    document = pymupdf.open()
    for text in pages:
        document.new_page().insert_text((72, 72), text)
    return document.tobytes(**save_options)


def make_docx(document) -> bytes:
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_reads_every_pdf_page():
    text = extract_text("resume.pdf", make_pdf(["Python developer", "Education"]))

    assert "Python developer" in text
    assert "Education" in text


def test_file_extension_can_be_upper_case():
    assert extract_text("RESUME.PDF", make_pdf(["Python"])) == "Python"


def test_reads_docx_header_paragraphs_and_tables_in_order():
    document = docx.Document()
    document.sections[0].header.paragraphs[0].text = "Alex Morgan"
    document.add_paragraph("Skills")
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Python"
    table.cell(0, 1).text = "SQL"
    document.add_paragraph("Education")

    text = extract_text("resume.docx", make_docx(document))

    assert text.splitlines() == ["Alex Morgan", "Skills", "Python", "SQL", "Education"]


def test_merged_docx_cells_are_read_once():
    document = docx.Document()
    table = document.add_table(rows=2, cols=2)
    table.cell(0, 0).merge(table.cell(1, 1)).text = "Python"

    assert extract_text("resume.docx", make_docx(document)) == "Python"


@pytest.mark.parametrize(
    ("file_name", "data", "message"),
    [
        ("resume.txt", b"Python", "not supported"),
        ("resume.pdf", b"", "empty"),
        ("resume.pdf", b"not a real PDF", "could not be read"),
        ("resume.docx", b"not a real DOCX", "could not be read"),
        ("scan.pdf", make_pdf([""]), "No text was found"),
        ("blank.docx", make_docx(docx.Document()), "No text was found"),
        (
            "locked.pdf",
            make_pdf(
                ["Python"],
                encryption=pymupdf.PDF_ENCRYPT_AES_256,
                user_pw="test",
                owner_pw="test",
            ),
            "password protected",
        ),
    ],
)
def test_unusable_files_give_a_clear_message(file_name, data, message):
    with pytest.raises(ResumeError, match=message):
        extract_text(file_name, data)


def test_clean_text_tidies_spacing_but_keeps_lines():
    assert (
        clean_text("  Pro\ufb01le \t text\n\n\n\nSkills ") == "Profile text\n\nSkills"
    )


def test_count_words_ignores_symbols():
    assert count_words("Python • SQL - C++") == 3
