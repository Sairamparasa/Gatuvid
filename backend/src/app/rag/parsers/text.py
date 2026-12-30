from pathlib import Path

from ..schemas import ParsedDocument


def parse_text(
    path: Path,
    source_path: str,
    source_hash: str,
) -> list[ParsedDocument]:
    content = path.read_text(encoding="utf-8-sig")

    if not content.strip():
        raise ValueError(f"Empty document: {source_path}")

    return [
        ParsedDocument(
            content=content,
            source_path=source_path,
            source_hash=source_hash,
        )
    ]