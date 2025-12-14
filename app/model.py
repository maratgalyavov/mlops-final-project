from functools import lru_cache
from sentence_transformers import SentenceTransformer
from app.core.config import settings
from app.core.logger import setup_logger

logger = setup_logger(__name__)


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    logger.info("Loading model: %s", settings.model_name)
    return SentenceTransformer(settings.model_name)


def embed_text(text: str) -> list[float]:
    model = get_model()
    return model.encode(text, convert_to_numpy=True).tolist()

