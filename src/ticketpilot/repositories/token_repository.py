# Logged-out tokens, kept in Redis until they expire
from redis import Redis

from ticketpilot.core.config import settings

redis = Redis.from_url(settings.redis_url)


# Blocks a token
def block(jti: str, seconds: int) -> None:
    redis.setex(f"blocked:{jti}", seconds, 1)


# Checks whether a token was logged out
def is_blocked(jti: str) -> bool:
    return redis.exists(f"blocked:{jti}") == 1