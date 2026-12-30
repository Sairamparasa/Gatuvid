from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ParserOptions:
    csv_group_by: str | None = None
    json_record_key: str | None = None