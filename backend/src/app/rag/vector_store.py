from functools import lru_cache
from qdrant_client import models

from .embedding import EMBEDDING_DIMENSION
from qdrant_client import QdrantClient

from ..config import settings

COLLECTION_NAME = "heliovolt_chunks_v1"

def ensure_collection() -> None:
    client = get_qdrant_client()

    if client.collection_exists(COLLECTION_NAME):
        config = client.get_collection(
            COLLECTION_NAME
        ).config.params.vectors

        if (
            not isinstance(config, models.VectorParams)
            or config.size != EMBEDDING_DIMENSION
            or config.distance != models.Distance.COSINE
        ):
            raise RuntimeError("Incompatible collection configuration")

        return

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=EMBEDDING_DIMENSION,
            distance=models.Distance.COSINE,
        ),
    )
    
@lru_cache(maxsize=1)
def get_qdrant_client() -> QdrantClient:
    config = settings()

    return QdrantClient(
        url=config.qdrant_url,
        api_key=config.qdrant_api_key.get_secret_value(),
        timeout=10,
    )

HYBRID_COLLECTION_NAME = "heliovolt_chunks_v2"
DENSE_VECTOR_NAME = "dense"
SPARSE_VECTOR_NAME = "bm25"


def ensure_hybrid_collection(client: QdrantClient) -> None:
    if not client.collection_exists(HYBRID_COLLECTION_NAME):
        client.create_collection(
            collection_name=HYBRID_COLLECTION_NAME,
            vectors_config={
                DENSE_VECTOR_NAME: models.VectorParams(
                    size=EMBEDDING_DIMENSION,
                    distance=models.Distance.COSINE,
                )
            },
            sparse_vectors_config={
                SPARSE_VECTOR_NAME: models.SparseVectorParams(
                    modifier=models.Modifier.IDF,
                )
            },
        )

    params = client.get_collection(
        HYBRID_COLLECTION_NAME
    ).config.params

    if not isinstance(params.vectors, dict):
        raise RuntimeError("Named vectors required")

    dense = params.vectors.get(DENSE_VECTOR_NAME)
    sparse = (params.sparse_vectors or {}).get(SPARSE_VECTOR_NAME)

    if (
        dense is None
        or dense.size != EMBEDDING_DIMENSION
        or dense.distance != models.Distance.COSINE
        or sparse is None
        or sparse.modifier != models.Modifier.IDF
    ):
        raise RuntimeError("Incompatible hybrid collection")