import json
from uuid import NAMESPACE_URL, uuid5

from qdrant_client import models

from backend.src.app.rag.vector_store import (
    COLLECTION_NAME,
    get_qdrant_client,
    ensure_collection,
)
from backend.src.app.rag.embedding import validate_vector
from backend.src.app.rag.tokenization import EMBEDDING_MODEL

from .profile_documents import RAW_DIR


INPUT_PATH = RAW_DIR.parent / "processed" / "embedded_chunks.json"
BATCH_SIZE = 32


def main() -> None:
    data = json.loads(INPUT_PATH.read_text(encoding="utf-8"))

    if data["embedding_model"] != EMBEDDING_MODEL:
        raise ValueError("Embedding model mismatch")

    points = []

    for record in data["chunks"]:
        point_id = str(uuid5(NAMESPACE_URL, record["chunk_id"]))

        payload = {
            key: value
            for key, value in record.items()
            if key != "embedding"
        }

        points.append(
            models.PointStruct(
                id=point_id,
                vector=validate_vector(record["embedding"]),
                payload=payload,
            )
        )

    if not points:
        raise RuntimeError("No points to index")

    if len({point.id for point in points}) != len(points):
        raise RuntimeError("Duplicate point IDs")

    ensure_collection()
    client = get_qdrant_client()

    for start in range(0, len(points), BATCH_SIZE):
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points[start:start + BATCH_SIZE],
            wait=True,
        )

    count = client.count(
        collection_name=COLLECTION_NAME,
        exact=True,
    ).count

    print(f"Expected points: {len(points)}")
    print(f"Stored points: {count}")

    if count != len(points):
        raise RuntimeError("Unexpected collection point count")


if __name__ == "__main__":
    main()