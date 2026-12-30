from uuid import NAMESPACE_URL, uuid5

from qdrant_client import models

from backend.src.app.rag.embedding import validate_vector
from backend.src.app.rag.sparse_embeddings import embed_sparse_passages
from backend.src.app.rag.vector_store import (
    DENSE_VECTOR_NAME,
    SPARSE_VECTOR_NAME,
)

import json

from scripts.profile_documents import RAW_DIR

from backend.src.app.rag.tokenization import EMBEDDING_MODEL
from backend.src.app.rag.embedding import EMBEDDING_DIMENSION
from backend.src.app.rag.vector_store import (
    HYBRID_COLLECTION_NAME,
    ensure_hybrid_collection,
    get_qdrant_client,
)


BATCH_SIZE = 32


def build_hybrid_points(records: list[dict]) -> list[models.PointStruct]:
    sparse_vectors = embed_sparse_passages(
        [record["content"] for record in records]
    )

    points = []

    for record, sparse in zip(records, sparse_vectors, strict=True):
        vectors = {
            DENSE_VECTOR_NAME: validate_vector(record["embedding"])
        }

        if sparse.indices:
            vectors[SPARSE_VECTOR_NAME] = models.SparseVector(
                indices=list(sparse.indices),
                values=list(sparse.values),
            )

        points.append(
            models.PointStruct(
                id=str(uuid5(NAMESPACE_URL, record["chunk_id"])),
                vector=vectors,
                payload={
                    key: value
                    for key, value in record.items()
                    if key != "embedding"
                },
            )
        )

    return points




def main() -> None:
    path = RAW_DIR.parent / "processed/embedded_chunks.json"
    data = json.loads(path.read_text(encoding="utf-8"))

    if (
        data["schema_version"] != 1
        or data["embedding_model"] != EMBEDDING_MODEL
        or data["embedding_dimension"] != EMBEDDING_DIMENSION
    ):
        raise ValueError("Incompatible embedding artifact")

    records = data["chunks"]

    if not records or len(records) != data["total_embeddings"]:
        raise ValueError("Invalid embedding count")

    if len({r["chunk_id"] for r in records}) != len(records):
        raise ValueError("Duplicate chunk IDs")

    client = get_qdrant_client()
    ensure_hybrid_collection(client)

    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]

        client.upsert(
            collection_name=HYBRID_COLLECTION_NAME,
            points=build_hybrid_points(batch),
            wait=True,
        )

        print(f"Indexed {start + len(batch)}/{len(records)}")

    count = client.count(
        collection_name=HYBRID_COLLECTION_NAME,
        exact=True,
    ).count

    if count != len(records):
        raise RuntimeError("Collection count mismatch")

    print(f"Hybrid collection ready: {count} points")


if __name__ == "__main__":
    main()