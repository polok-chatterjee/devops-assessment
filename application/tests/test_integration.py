def test_task_lifecycle(client):
    r = client.post("/api/tasks", json={"title": "write report"})
    assert r.status_code == 201
    tid = r.get_json()["id"]
    assert client.get(f"/api/tasks/{tid}").get_json()["done"] is False
    assert client.post(f"/api/tasks/{tid}/complete").get_json()["done"] is True
    assert len(client.get("/api/tasks").get_json()) == 1


def test_missing_task(client):
    assert client.get("/api/tasks/x").status_code == 404
    assert client.post("/api/tasks/x/complete").status_code == 404


def test_metrics_reflect_traffic(client):
    client.post("/api/tasks", json={"title": "a"})
    body = client.get("/metrics").get_data(as_text=True)
    assert "http_requests_total" in body
    assert "tasks_created_total" in body
    assert "http_request_duration_seconds_bucket" in body
