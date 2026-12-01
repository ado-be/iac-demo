from app import add, app


def test_add():
    assert add(2, 3) == 5


def test_health():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_index_has_message():
    client = app.test_client()
    data = client.get("/").get_json()
    assert "message" in data
