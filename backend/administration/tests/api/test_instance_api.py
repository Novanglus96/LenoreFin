import pytest


@pytest.mark.django_db
@pytest.mark.api
def test_instance_is_public_and_defaults(api_client, monkeypatch):
    monkeypatch.delenv("INSTANCE_NAME", raising=False)
    monkeypatch.delenv("INSTANCE_COLOR", raising=False)

    response = api_client.get("/administration/instance/")

    assert response.status_code == 200
    assert response.json() == {"name": "", "color": "#06966A"}


@pytest.mark.django_db
@pytest.mark.api
def test_instance_reads_env(api_client, monkeypatch):
    monkeypatch.setenv("INSTANCE_NAME", "  Mom  ")
    monkeypatch.setenv("INSTANCE_COLOR", "#C2185B")

    response = api_client.get("/administration/instance/")

    assert response.json() == {"name": "Mom", "color": "#C2185B"}


@pytest.mark.django_db
@pytest.mark.api
@pytest.mark.parametrize("bad", ["red", "#12345", "C2185B", "#GGGGGG", "url(x)"])
def test_instance_rejects_invalid_color(api_client, monkeypatch, bad):
    monkeypatch.setenv("INSTANCE_COLOR", bad)

    response = api_client.get("/administration/instance/")

    assert response.json()["color"] == "#06966A"
