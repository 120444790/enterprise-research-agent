from redis.asyncio import Redis, from_url

from app.core.config import Settings

def create_redis(settings: Settings) -> Redis:
    return from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
        max_connections=20,
        socket_connect_timeout=5,
        socket_timeout=5,
        health_check_interval=30,
    )
