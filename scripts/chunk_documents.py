import json
from collections import Counter

from backend.src.app.rag.chunking import chunk_document
from backend.src.app.rag.schemas import Chunk, ParsedDocument

from .profile_documents import RAW_DIR
from dataclasses import asdict

from .io_utils import write_json_atomic
from backend.src.app.rag.chunking import CHUNK_SIZE, CHUNK_OVERLAP
from backend.src.app.rag.tokenization import EMBEDDING_MODEL

CORPUS_PATH = RAW_DIR.parent / "processed" / "parsed_corpus.json"
OUTPUT_PATH = CORPUS_PATH.parent / "chunks.json"

def main() -> None:
    corpus = json.loads(
        CORPUS_PATH.read_text(encoding="utf-8")
    )

    if corpus["schema_version"] != 1:
        raise ValueError("Unsupported corpus version")

    documents = [
        ParsedDocument(**record)
        for record in corpus["documents"]
    ]

    chunks: list[Chunk] = []
    section_counts: Counter[str] = Counter()
    split_sections = 0

    for document in documents:
        section_index = section_counts[document.source_path]

        result = chunk_document(document, section_index)

        if len(result) > 1:
            split_sections += 1

        chunks.extend(result)
        section_counts[document.source_path] += 1

    if not chunks:
        raise RuntimeError("No chunks generated")

    if len({chunk.chunk_id for chunk in chunks}) != len(chunks):
        raise RuntimeError("Duplicate chunk IDs detected")

    counts = [chunk.token_count for chunk in chunks]

    print("Chunking Report")
    print(f"Parsed sections: {len(documents)}")
    print(f"Sections split: {split_sections}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Minimum tokens: {min(counts)}")
    print(f"Maximum tokens: {max(counts)}")
    print(f"Average tokens: {sum(counts) / len(counts):.2f}")

    for chunk in chunks:
        if chunk.source_path == "02_hr/employee_handbook.txt":
            print(f"\nChunk {chunk.chunk_index}")
            print(f"Tokens: {chunk.token_count}")
            print(chunk.content)

    write_json_atomic(
    OUTPUT_PATH,
    {
        "schema_version": 1,
        "tokenizer_model": EMBEDDING_MODEL,
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "total_chunks": len(chunks),
        "deferred_sources": corpus["deferred_sources"],
        "chunks": [asdict(chunk) for chunk in chunks],
    },
)

print(f"Chunks saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()