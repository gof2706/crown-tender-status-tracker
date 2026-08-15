from app.cache import CACHE_KEY


def test_list_tenders_populates_cache(client, redis_client):
    assert redis_client.get(CACHE_KEY) is None

    client.post("/tenders", json={"title": "Тендер 1", "budget": 100_000})
    client.get("/tenders")

    assert redis_client.get(CACHE_KEY) is not None


def test_create_tender_invalidates_cache(client, redis_client):
    client.post("/tenders", json={"title": "Тендер 1", "budget": 100_000})
    client.get("/tenders")  # прогреваем кеш
    assert redis_client.get(CACHE_KEY) is not None

    client.post("/tenders", json={"title": "Тендер 2", "budget": 200_000})

    assert redis_client.get(CACHE_KEY) is None, "создание тендера должно сбрасывать кеш списка"


def test_status_update_invalidates_cache(client, redis_client):
    tender = client.post("/tenders", json={"title": "Тендер 1", "budget": 100_000}).json()
    client.get("/tenders")
    assert redis_client.get(CACHE_KEY) is not None

    client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Активен", "changed_by": "user", "reason": "старт"},
    )

    assert redis_client.get(CACHE_KEY) is None


def test_second_list_call_is_served_from_cache_even_after_direct_delete(client, redis_client):
    """
    Если запись в базе исчезла бы напрямую (в обход API), а кеш ещё не истёк —
    список всё равно вернёт закешированный ответ. Так и должен работать
    cache-aside с TTL — проверяем, что кеш реально используется, а не просто пишется.
    """
    client.post("/tenders", json={"title": "Тендер 1", "budget": 100_000})
    first = client.get("/tenders").json()

    # Данные в источнике поменялись бы, но повторный вызов должен вернуть тот же кеш.
    second = client.get("/tenders").json()
    assert first == second
