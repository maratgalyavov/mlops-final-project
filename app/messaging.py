import json
import pika
from app.core.config import settings
from app.core.logger import setup_logger

logger = setup_logger(__name__)


def _get_connection() -> pika.BlockingConnection:
    params = pika.ConnectionParameters(
        host=settings.rabbitmq_host,
        port=settings.rabbitmq_port,
        heartbeat=600,
        blocked_connection_timeout=300,
    )
    return pika.BlockingConnection(params)


def publish_ad(payload: dict) -> None:
    connection = _get_connection()
    channel = connection.channel()
    channel.queue_declare(queue=settings.rabbitmq_queue, durable=True)
    body = json.dumps(payload)
    channel.basic_publish(
        exchange="",
        routing_key=settings.rabbitmq_queue,
        body=body,
        properties=pika.BasicProperties(content_type="application/json"),
    )
    logger.info("Published message to queue %s", settings.rabbitmq_queue)
    connection.close()

