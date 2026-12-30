from pathlib import Path
from pdfplumber.page import Page
import pdfplumber

from ..schemas import ParsedDocument


def parse_pdf(
    path: Path,
    source_path: str,
    source_hash: str,
) -> list[ParsedDocument]:
    documents: list[ParsedDocument] = []

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            content = extract_page_content(page)


            if not content:
                raise ValueError(
                    f"No extractable text: {source_path}, "
                    f"page {page.page_number}"
                )

            documents.append(
                ParsedDocument(
                    content=content,
                    source_path=source_path,
                    source_hash=source_hash,
                    page_number=page.page_number,
                )
            )

    if not documents:
        raise ValueError(f"Empty PDF: {source_path}")

    return documents

def format_table(rows: list[list[str | None]]) -> str:
    return "\n".join(
        " | ".join(
            " ".join((cell or "").split())
            for cell in row
        )
        for row in rows
    )


def extract_page_content(page: Page) -> str:
    text_page = page
    tables: list[str] = []

    for table in page.find_tables():
        table_text = format_table(table.extract())

        if not table_text.strip(" |\n"):
            continue

        tables.append(table_text)
        text_page = text_page.outside_bbox(table.bbox)

    text = (text_page.extract_text() or "").strip()

    return "\n\n".join(
        part for part in [text, *tables] if part
    )