import time
from typing import Generator, List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
from sqlalchemy.orm import Session

from app.core.logger import setup_logger
from app.db import SessionLocal, init_db
from app.messaging import publish_ad
from app.metrics import (
    api_ads_total,
    api_index_events_total,
    api_requests_total,
    api_search_latency_seconds,
)
from app.qdrant_client import ensure_collection, get_client
from app.repository import get_stats, log_search
from app.schemas import AdCreate, SearchResponse, StatsResponse
from app.services.search import make_ad_response, search_ads

logger = setup_logger(__name__)

app = FastAPI(title="Semantic Search Service")
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def on_startup() -> None:
    logger.info("Initializing database and vector collection")
    init_db()
    ensure_collection()


@app.get("/health")
def health() -> dict:
    api_requests_total.labels(endpoint="/health", method="GET").inc()
    return {"status": "ok"}


@app.post("/index")
def index_ad(ad: AdCreate) -> dict:
    api_requests_total.labels(endpoint="/index", method="POST").inc()
    try:
        publish_ad(ad.model_dump())
        api_index_events_total.inc()
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Failed to publish message: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to publish message") from exc
    return {"status": "queued"}


@app.get("/search", response_model=SearchResponse)
def search(q: str, limit: int = 5, db: Session = Depends(get_db)) -> SearchResponse:
    api_requests_total.labels(endpoint="/search", method="GET").inc()
    start = time.time()
    try:
        client = get_client()
        ensure_collection()
        hits = search_ads(client, q, limit=limit)
        results = [make_ad_response(hit) for _, hit in hits]
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("Search failed: %s", exc)
        raise HTTPException(status_code=500, detail="Search failed") from exc
    finally:
        duration = time.time() - start
        api_search_latency_seconds.observe(duration)
        log_search(db, q, results_count=len(hits) if "hits" in locals() else 0, latency_ms=duration * 1000)
        ads_total, _ = get_stats(db)
        api_ads_total.set(ads_total)

    return SearchResponse(query=q, results=results)


@app.get("/stats", response_model=StatsResponse)
def stats(db: Session = Depends(get_db)) -> StatsResponse:
    api_requests_total.labels(endpoint="/stats", method="GET").inc()
    ads_total, search_logs = get_stats(db)
    api_ads_total.set(ads_total)
    return StatsResponse(ads_total=ads_total, search_logs=search_logs)

