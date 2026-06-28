import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    PayloadSchemaType,
)

load_dotenv()

COLLECTION = "documents"
VECTOR_SIZE = 384 

_client: QdrantClient | None = None


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(
            url=os.getenv("QDRANT_URL"),
            api_key=os.getenv("QDRANT_API_KEY", ""),
        )
    return _client


def ensure_collection() -> None:
    try:
        client = get_client()
        if not client.collection_exists(COLLECTION):
            client.create_collection(
                collection_name=COLLECTION,
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
            )
        client.create_payload_index(
            collection_name=COLLECTION,
            field_name="user_id",
            field_schema=PayloadSchemaType.KEYWORD,
        )
    except Exception as e:
        print(f"Warning: Failed to initialize Qdrant collection: {e}")
        print("Application will start anyway, but vector search operations may fail")


def upsert_point(event_id: str, vector: list[float], payload: dict) -> None:
    get_client().upsert(
        collection_name=COLLECTION,
        points=[PointStruct(id=event_id, vector=vector, payload=payload)],
    )


def search_points(vector: list[float], limit: int = 10) -> list:
    response = get_client().query_points(
        collection_name=COLLECTION,
        query=vector,
        limit=limit,
    )
    return response.points


def scroll_user_points(user_id: str) -> list[list[float]]:
    results, _ = get_client().scroll(
        collection_name=COLLECTION,
        scroll_filter=Filter(
            must=[FieldCondition(key="user_id", match=MatchValue(value=user_id))]
        ),
        with_vectors=True,
        limit=1000,
    )
    return [point.vector for point in results if point.vector is not None]
