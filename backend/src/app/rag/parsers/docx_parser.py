from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

from ..schemas import ParsedDocument


def extract_table(table: Table) -> str:
    return "\n".join(
        " | ".join(
            " ".join(cell.text.split())
            for cell in row.cells
        )
        for row in table.rows
    )


def parse_docx(
    path: Path,
    source_path: str,
    source_hash: str,
) -> list[ParsedDocument]:
    document = Document(path)

    documents: list[ParsedDocument] = []
    content: list[str] = []
    section: str | None = None
    title: str | None = None

    def save_section() -> None:
        if not content:
            return

        parts = [title, section, *content]

        documents.append(
            ParsedDocument(
                content="\n\n".join(
                    part for part in parts if part
                ),
                source_path=source_path,
                source_hash=source_hash,
                section=section,
            )
        )

        content.clear()

    for block in document.iter_inner_content():
        if isinstance(block, Paragraph):
            text = block.text.strip()

            if not text:
                continue

            style = block.style.name if block.style else ""

            if style == "Title":
                title = text

            elif style.startswith("Heading"):
                save_section()
                section = text

            else:
                content.append(text)

        elif isinstance(block, Table):
            table_text = extract_table(block)

            if table_text.strip(" |\n"):
                content.append(table_text)

    save_section()

    if not documents:
        raise ValueError(f"Empty DOCX: {source_path}")

    return documents