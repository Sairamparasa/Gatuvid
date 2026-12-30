from pathlib import Path

from ..config import ParserOptions
from ..schemas import ParsedDocument
from .text import parse_text
from .markdown_parser import parse_markdown
from .csv_parser import parse_csv
from .json_parser import parse_json
from .docx_parser import parse_docx
from .pdf_parser import parse_pdf


def parse_document(
    path: Path,
    source_path: str,
    source_hash: str,
    options: ParserOptions | None = None,
) -> list[ParsedDocument]:
    options = options or ParserOptions()
    extension = path.suffix.lower()

    args = (path, source_path, source_hash)

    match extension:
        case ".txt":
            return parse_text(*args)

        case ".md":
            return parse_markdown(*args)

        case ".csv":
            return parse_csv(
                *args,
                group_by=options.csv_group_by,
            )

        case ".json":
            return parse_json(
                *args,
                record_key=options.json_record_key,
            )

        case ".docx":
            return parse_docx(*args)

        case ".pdf":
            return parse_pdf(*args)

        case _:
            raise ValueError(
                f"Unsupported file format: {extension}"
            )