from pathlib import Path

from markdown_it import MarkdownIt

from ..schemas import ParsedDocument


def parse_markdown(
    path: Path,
    source_path: str,
    source_hash: str,
) -> list[ParsedDocument]:
    content = path.read_text(encoding="utf-8-sig")

    if not content.strip():
        raise ValueError(f"Empty Markdown: {source_path}")

    lines = content.splitlines()
    tokens = MarkdownIt().parse(content)

    documents: list[ParsedDocument] = []
    stack: list[tuple[int, str]] = []
    start = 0

    def save_section(end: int) -> None:
        body = "\n".join(lines[start:end]).strip()

        if not body:
            return

        section = " > ".join(name for _, name in stack)

        documents.append(
            ParsedDocument(
                content=f"{section}\n\n{body}" if section else body,
                source_path=source_path,
                source_hash=source_hash,
                section=section or None,
            )
        )

    for index, token in enumerate(tokens):
        if (
            token.type != "heading_open"
            or token.map is None
            or token.level != 0
        ):
            continue

        save_section(token.map[0])

        level = int(token.tag[1:])
        heading = tokens[index + 1].content

        while stack and stack[-1][0] >= level:
            stack.pop()

        stack.append((level, heading))

        start = token.map[1]

    save_section(len(lines))

    if not documents:
        raise ValueError(f"No section content: {source_path}")

    return documents