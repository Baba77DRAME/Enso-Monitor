def test_root_status_200(client):
    response = client.get("/")
    assert response.status_code == 200


def test_root_contains_message(client):
    response = client.get("/")
    data = response.json()
    assert "message" in data
    assert "ENSO Monitor API" in data["message"]


def test_root_contains_version(client):
    response = client.get("/")
    data = response.json()
    assert "version" in data


def test_root_contains_docs_link(client):
    response = client.get("/")
    data = response.json()
    assert data["docs"] == "/docs"


def test_health_status_200(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_health_returns_ok(client):
    response = client.get("/health")
    data = response.json()
    assert data["status"] == "ok"


def test_health_returns_service_name(client):
    response = client.get("/health")
    data = response.json()
    assert "service" in data
