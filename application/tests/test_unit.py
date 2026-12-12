import json
import logging

from app import JsonFormatter


def test_json_formatter_outputs_valid_json():
    rec = logging.LogRecord("t", logging.INFO, "f", 1, "hello", None, None)
    rec.extra_fields = {"k": "v"}
    out = json.loads(JsonFormatter().format(rec))
    assert out["msg"] == "hello" and out["k"] == "v" and out["level"] == "INFO"


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.get_json()["status"] == "ok"


def test_create_task_validation(client):
    assert client.post("/api/tasks", json={}).status_code == 400
    assert client.post("/api/tasks", json={"title": "  "}).status_code == 400
    assert client.post("/api/tasks", data="notjson").status_code == 400


def test_unknown_route_and_method(client):
    assert client.get("/nope").status_code == 404
    assert client.delete("/health").status_code == 405


def test_request_id_propagated(client):
    r = client.get("/health", headers={"X-Request-ID": "abc"})
    assert r.headers["X-Request-ID"] == "abc"
