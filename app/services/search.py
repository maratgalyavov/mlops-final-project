from typing import List, Tuple
from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

from app.core.config import settings
from app.model import embed_text
from app.schemas import AdCreate, AdResponse


def index_ad(
    client: QdrantClient, ad_id: int, ad: AdCreate, vector: List[float]
) -> qmodels.UpdateResult:
    payload = {
        "ad_id": ad_id,
        "title": ad.title,
        "description": ad.description,
        "category": ad.category,
        "price": ad.price,
    }
    point = qmodels.PointStruct(id=ad_id, vector=vector, payload=payload)
    return client.upsert(collection_name=settings.qdrant_collection, points=[point])


def search_ads(client: QdrantClient, query: str, limit: int = 5) -> List[Tuple[float, dict]]:
    vector = embed_text(query)
    hits = client.search(
        collection_name=settings.qdrant_collection,
        query_vector=vector,
        limit=limit,
        with_payload=True,
        with_vectors=False,
    )
    results: List[Tuple[float, dict]] = []
    for hit in hits:
        payload = hit.payload or {}
        payload["score"] = hit.score
        results.append((hit.score, payload))
    return results


def make_ad_response(hit: dict) -> AdResponse:
    return AdResponse(
        id=hit.get("ad_id", 0),
        title=hit.get("title", ""),
        description=hit.get("description", ""),
        category=hit.get("category"),
        price=hit.get("price"),
        score=hit.get("score"),
    )

