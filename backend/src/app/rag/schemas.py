from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ParsedDocument:
    content: str
    source_path: str
    source_hash: str
    page_number: int | None = None
    section: str | None = None

@dataclass(frozen=True, slots=True)
class Chunk:
    chunk_id: str
    content: str
    source_path: str
    source_hash: str
    section_index: int
    chunk_index: int
    token_count: int
    page_number: int | None = None
    section: str | None = None

@dataclass(frozen=True, slots=True)
class SearchResult:
    chunk_id: str
    content: str
    source_path: str
    score: float
    page_number: int | None = None
    section: str | None = None
    rerank_score: float | None = None
    score_type: str = "cosine"

@dataclass(frozen=True, slots=True)
class SparseEmbeddingVector:
    indices: tuple[int, ...]
    values: tuple[float, ...]



@dataclass(frozen=True, slots=True)
class Citation:
    citation_id: str
    chunk_id: str
    source_path: str
    page_number: int | None = None
    section: str | None = None


@dataclass(frozen=True, slots=True)
class RAGContext:
    text: str
    citations: tuple[Citation, ...]

@dataclass(frozen=True, slots=True)
class RAGAnswer:
    answer: str
    citations: tuple[Citation, ...]