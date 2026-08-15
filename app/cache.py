"""
Простой cache-aside для списка тендеров через Redis.

GET /tenders — самый частый и самый дешёвый для кеширования эндпоинт
(список редко меняется относительно частоты чтения). При любой записи
(создание тендера, смена статуса) кеш сбрасывается — это проще и надёжнее,
чем точечная инвалидация конкретных записей, а при небольшом TTL (10 сек)
цена "лишнего" сброса пренебрежимо мала.
"""

import json

import redis

from app.config import settings
from app.schemas import TenderRead

CACHE_KEY = "tenders:list"


def get_cached_tenders(client: redis.Redis) -> list[dict] | None:
    raw = client.get(CACHE_KEY)
    if raw is None:
        return None
    return json.loads(raw)


def set_cached_tenders(client: redis.Redis, tenders: list[TenderRead]) -> None:
    payload = json.dumps([t.model_dump(mode="json") for t in tenders])
    client.set(CACHE_KEY, payload, ex=settings.tenders_list_cache_ttl_seconds)


def invalidate_tenders_cache(client: redis.Redis) -> None:
    client.delete(CACHE_KEY)
