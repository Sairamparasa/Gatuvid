import csv
from collections import defaultdict
from pathlib import Path

from ..schemas import ParsedDocument


def parse_csv(
    path: Path,
    source_path: str,
    source_hash: str,
    *,
    group_by: str | None = None,
) -> list[ParsedDocument]:
    groups: dict[str, list[str]] = defaultdict(list)

    with path.open(
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.DictReader(file, strict=True)

        if not reader.fieldnames:
            raise ValueError(f"Missing CSV header: {source_path}")

        if group_by and group_by not in reader.fieldnames:
            raise ValueError(f"Missing column: {group_by}")

        for index, row in enumerate(reader, start=1):
            if None in row or None in row.values():
                raise ValueError(f"Malformed row: {index}")

            if not any(value.strip() for value in row.values()):
                continue

            key = row[group_by].strip() if group_by else str(index)

            if not key:
                raise ValueError(f"Missing group value: {index}")

            content = "\n".join(
                f"{column}: {value.strip()}"
                for column, value in row.items()
                if value.strip()
            )

            groups[key].append(content)

    if not groups:
        raise ValueError(f"Empty CSV: {source_path}")

    return [
        ParsedDocument(
            content="\n\n".join(records),
            source_path=source_path,
            source_hash=source_hash,
            section=f"{group_by or 'row'}: {key}",
        )
        for key, records in groups.items()
    ]