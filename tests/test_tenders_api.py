def _create_tender(client, title="Поставка оборудования", budget=1_000_000):
    resp = client.post("/tenders", json={"title": title, "budget": budget})
    assert resp.status_code == 201
    return resp.json()


def test_create_tender_starts_in_draft_with_history_entry(client):
    tender = _create_tender(client)
    assert tender["status"] == "Черновик"
    assert tender["budget"] == 1_000_000.0

    history = client.get(f"/tenders/{tender['id']}/history").json()
    assert len(history) == 1
    assert history[0]["old_status"] is None
    assert history[0]["new_status"] == "Черновик"


def test_get_tender_by_id(client):
    created = _create_tender(client)
    resp = client.get(f"/tenders/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_nonexistent_tender_returns_404(client):
    resp = client.get("/tenders/999999")
    assert resp.status_code == 404


def test_list_tenders(client):
    _create_tender(client, title="Тендер 1")
    _create_tender(client, title="Тендер 2")
    resp = client.get("/tenders")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_valid_transition_draft_to_active(client):
    tender = _create_tender(client)
    resp = client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Активен", "changed_by": "Иван Петров", "reason": "Торги открыты"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "Активен"

    history = client.get(f"/tenders/{tender['id']}/history").json()
    assert len(history) == 2
    assert history[1]["old_status"] == "Черновик"
    assert history[1]["new_status"] == "Активен"
    assert history[1]["changed_by"] == "Иван Петров"
    assert history[1]["reason"] == "Торги открыты"


def test_full_lifecycle_draft_active_won(client):
    tender = _create_tender(client)
    client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Активен", "changed_by": "user", "reason": "старт торгов"},
    )
    resp = client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Выигран", "changed_by": "user", "reason": "наша заявка лучшая"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "Выигран"


def test_invalid_transition_draft_to_won_is_rejected(client):
    """Нельзя перепрыгнуть через 'Активен' сразу в 'Выигран'."""
    tender = _create_tender(client)
    resp = client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Выигран", "changed_by": "user", "reason": "попытка обхода"},
    )
    assert resp.status_code == 409

    # тендер не должен был поменять статус
    assert client.get(f"/tenders/{tender['id']}").json()["status"] == "Черновик"


def test_terminal_status_has_no_further_transitions(client):
    """Из 'Выигран' нельзя перейти никуда, даже обратно в 'Активен'."""
    tender = _create_tender(client)
    client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Активен", "changed_by": "user", "reason": "старт"},
    )
    client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Выигран", "changed_by": "user", "reason": "победа"},
    )
    resp = client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Активен", "changed_by": "user", "reason": "передумали"},
    )
    assert resp.status_code == 409


def test_status_update_requires_reason(client):
    """reason обязателен — попытка изменить статус без причины отклоняется на уровне валидации."""
    tender = _create_tender(client)
    resp = client.patch(
        f"/tenders/{tender['id']}/status",
        json={"new_status": "Активен", "changed_by": "user", "reason": ""},
    )
    assert resp.status_code == 422


def test_status_update_for_nonexistent_tender_returns_404(client):
    resp = client.patch(
        "/tenders/999999/status",
        json={"new_status": "Активен", "changed_by": "user", "reason": "test"},
    )
    assert resp.status_code == 404
