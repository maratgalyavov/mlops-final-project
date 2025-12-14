from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import Ad, SearchLog
from app.schemas import AdCreate


def create_ad(session: Session, ad: AdCreate) -> Ad:
    db_ad = Ad(
        title=ad.title,
        description=ad.description,
        category=ad.category,
        price=ad.price,
    )
    session.add(db_ad)
    session.commit()
    session.refresh(db_ad)
    return db_ad


def log_search(session: Session, query: str, results_count: int, latency_ms: float | None) -> None:
    log = SearchLog(query=query, results_count=results_count, latency_ms=latency_ms)
    session.add(log)
    session.commit()


def get_stats(session: Session) -> tuple[int, int]:
    ads_total = session.scalar(select(func.count(Ad.id))) or 0
    search_logs = session.scalar(select(func.count(SearchLog.id))) or 0
    return ads_total, search_logs

