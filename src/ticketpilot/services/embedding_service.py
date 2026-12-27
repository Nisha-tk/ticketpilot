# Caches the model so it loads only once per process
from functools import lru_cache

# Local embedding library and model settings
from fastembed import TextEmbedding

from ticketpilot.core.constants import Embedding


# Loads the embedding model on first use
@lru_cache
def get_model() -> TextEmbedding:
    return TextEmbedding(model_name=Embedding.MODEL_NAME)


# Converts a ticket's title and description into a vector
def embed_ticket(title: str, description: str) -> list[float]:
    text = f"{title}\n{description}"
    vector = next(iter(get_model().embed([text])))
    return vector.tolist()



# Converts many texts into vectors in one go
def embed_texts(texts: list[str]) -> list[list[float]]:
    return [vector.tolist() for vector in get_model().embed(texts)]