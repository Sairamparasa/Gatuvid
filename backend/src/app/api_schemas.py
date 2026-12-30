from pydantic import BaseModel, ConfigDict


class CitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    citation_id: str
    chunk_id: str
    source_path: str
    page_number: int | None = None
    section: str | None = None