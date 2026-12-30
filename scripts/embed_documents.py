import json
from dataclasses import asdict
from time import perf_counter

from backend.src.app.rag.embedding import (
    embed_passages,
    EMBEDDING_DIMENSION,
)
from backend.src.app.rag.tokenization import EMBEDDING_MODEL
from backend.src.app.rag.schemas import Chunk

from .io_utils import write_json_atomic
from .profile_documents import RAW_DIR


PROCESSED_DIR = RAW_DIR.parent / "processed"
INPUT_PATH = PROCESSED_DIR / "chunks.json"
OUTPUT_PATH = PROCESSED_DIR / "embedded_chunks.json"


def main() -> None:
    start = perf_counter()

    data = json.loads(INPUT_PATH.read_text(encoding="utf-8"))

    if data["schema_version"] != 1:
        raise ValueError("Unsupported chunk schema")

    if data["tokenizer_model"] != EMBEDDING_MODEL:
        raise ValueError("Model mismatch")

    chunks = [Chunk(**record) for record in data["chunks"]]

    if not chunks:
        raise RuntimeError("No chunks available")

    vectors = embed_passages(
        [chunk.content for chunk in chunks]
    )

    records = [
        {**asdict(chunk), "embedding": vector}
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]

    write_json_atomic(
        OUTPUT_PATH,
        {
            "schema_version": 1,
            "embedding_model": EMBEDDING_MODEL,
            "embedding_dimension": EMBEDDING_DIMENSION,
            "total_embeddings": len(records),
            "deferred_sources": data["deferred_sources"],
            "chunks": records,
        },
    )

    print(f"Total embeddings: {len(records)}")
    print(f"Dimensions: {EMBEDDING_DIMENSION}")
    print(f"Duration: {perf_counter() - start:.2f}s")
    print(f"Saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()