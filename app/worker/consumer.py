import json
import time
import pika
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logger import setup_logger
from app.db import SessionLocal, init_db
from app.messaging import publish_ad  # noqa: F401  # kept for symmetry in services
from app.model import embed_text
from app.qdrant_client import ensure_collection, get_client
from app.repository import create_ad
from app.schemas import AdCreate
from app.services.search import index_ad

logger = setup_logger(__name__)


def process_message(session: Session, body: bytes) -> None:
    data = json.loads(body.decode("utf-8"))
    ad = AdCreate(**data)
    logger.info("Indexing ad: %s", ad.title)
    db_ad = create_ad(session, ad)
    vector = embed_text(f"{ad.title}. {ad.description}")
    client = get_client()
    ensure_collection()
    index_ad(client, db_ad.id, ad, vector)
    logger.info("Ad %s indexed (id=%s)", ad.title, db_ad.id)


def main() -> None:
    init_db()
    ensure_collection()

    params = pika.ConnectionParameters(
        host=settings.rabbitmq_host,
        port=settings.rabbitmq_port,
        heartbeat=600,
        blocked_connection_timeout=300,
    )
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue=settings.rabbitmq_queue, durable=True)
    logger.info("Worker started, waiting for messages...")

    session = SessionLocal()

    def callback(ch, method, properties, body):
        start = time.time()
        try:
            process_message(session, body)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as exc:  # pylint: disable=broad-except
            logger.exception("Failed to process message: %s", exc)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        finally:
            duration = time.time() - start
            logger.info("Processed message in %.2fs", duration)

    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue=settings.rabbitmq_queue, on_message_callback=callback)
    channel.start_consuming()


if __name__ == "__main__":
    main()

