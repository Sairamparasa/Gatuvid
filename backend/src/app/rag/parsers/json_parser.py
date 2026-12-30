import json
from pathlib import Path

from ..schemas import ParsedDocument


def parse_json(
    path: Path,
    source_path: str,
    source_hash: str,
    *,
    record_key: str | None = None,
) -> list[ParsedDocument]:
    data = json.loads(
        path.read_text(encoding="utf-8-sig")
    )

    if not isinstance(data, (dict, list)) or not data:
        raise ValueError(f"Invalid or empty JSON: {source_path}")

    context = {}

    if record_key is not None:
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")

        records = data.get(record_key)

        if not isinstance(records, list) or not records:
            raise ValueError(f"Invalid record key: {record_key}")

        context = {
            key: value
            for key, value in data.items()
            if key != record_key
        }

    elif isinstance(data, list):
        records = data

    else:
        records = [data]

    documents = []

    for index, record in enumerate(records):
        if not isinstance(record, dict) or not record:
            raise ValueError(f"Invalid record: {index}")

        payload = (
            {**context, record_key: [record]}
            if record_key
            else record
        )

        documents.append(
            ParsedDocument(
                content=json.dumps(
                    payload,
                    ensure_ascii=False,
                    indent=2,
                ),
                source_path=source_path,
                source_hash=source_hash,
                section=(
                    f"{record_key}[{index}]"
                    if record_key
                    else f"Record {index}"
                ),
            )
        )

    return documents