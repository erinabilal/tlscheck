"""Tests the API with fake checker results, so no internet is needed."""
import json
import os

import pytest
from fastapi.testclient import TestClient

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = {r["host"]: r for r in json.load(open(os.path.join(HERE, "sample_results.json")))}


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TLSCHECK_DB", str(tmp_path / "test.db"))
    monkeypatch.setenv("DISABLE_SCHEDULER", "1")
    monkeypatch.delenv("WEBHOOK_URL", raising=False)

    def fake_check(host, port=443):
        r = dict(SAMPLES.get(host, SAMPLES["healthy.example.com"]))
        r["host"], r["port"] = host, port
        return r

    monkeypatch.setattr("backend.scheduler.check_service", fake_check)
    from backend.database import init_db
    from backend.main import app

    init_db()
    return TestClient(app)


def test_add_and_list(client):
    r = client.post("/services", json={"host": "healthy.example.com"})
    assert r.status_code == 201
    services = client.get("/services").json()
    assert len(services) == 1 and services[0]["host"] == "healthy.example.com"
    assert services[0]["status"] == "healthy"  # background first check already ran


def test_host_is_cleaned(client):
    r = client.post("/services", json={"host": "  HTTPS://Healthy.Example.com/path "})
    assert r.json()["host"] == "healthy.example.com"


def test_duplicate_is_409(client):
    client.post("/services", json={"host": "healthy.example.com"})
    assert client.post("/services", json={"host": "healthy.example.com"}).status_code == 409


def test_bad_input_is_422(client):
    assert client.post("/services", json={"host": ""}).status_code == 422
    assert client.post("/services", json={"host": "a.com", "port": 99999}).status_code == 422


def test_check_now_and_history(client):
    sid = client.post("/services", json={"host": "expired.example.com"}).json()["id"]
    r = client.post(f"/services/{sid}/check").json()
    assert r["status"] == "critical" and "expired" in r["issues"]
    assert len(client.get(f"/services/{sid}/history").json()) == 2
    assert client.get(f"/services/{sid}/latest").json()["status"] == "critical"


def test_alert_created_once_when_threshold_crossed(client):
    sid = client.post("/services", json={"host": "expiring.example.com"}).json()["id"]
    assert len(client.get("/alerts").json()) == 1  # first check crossed the 14-day line
    client.post(f"/services/{sid}/check")          # same days again: no new alert
    assert len(client.get("/alerts").json()) == 1
    alert_id = client.get("/alerts").json()[0]["id"]
    client.post(f"/alerts/{alert_id}/dismiss")
    assert client.get("/alerts").json() == []


def test_delete(client):
    sid = client.post("/services", json={"host": "healthy.example.com"}).json()["id"]
    assert client.delete(f"/services/{sid}").status_code == 200
    assert client.get("/services").json() == []
    assert client.delete(f"/services/{sid}").status_code == 404


def test_unknown_service_404(client):
    assert client.get("/services/999").status_code == 404
    assert client.post("/services/999/check").status_code == 404
    assert client.get("/services/999/history").status_code == 404


def test_frontend_served_and_api_wins(client):
    assert "TLSCHECK" in client.get("/").text
    assert client.get("/services").headers["content-type"].startswith("application/json")


def test_health_get_and_head(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.head("/health").status_code == 200


def test_seed_services_only_when_env_set_and_db_empty(client, monkeypatch):
    from backend.main import seed_services

    assert seed_services() is False                      # env not set
    monkeypatch.setenv("SEED_HOSTS", "healthy.example.com, expired.example.com:8443,")
    assert seed_services() is True
    hosts = {(s["host"], s["port"]) for s in client.get("/services").json()}
    assert hosts == {("healthy.example.com", 443), ("expired.example.com", 8443)}
    assert seed_services() is False                      # already has data
