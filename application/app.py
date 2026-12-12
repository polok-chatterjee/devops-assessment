"""TaskFlow API - minimal SaaS-style service used to demonstrate the DevOps pipeline."""
import json
import logging
import os
import sys
import time
import uuid

from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

VERSION = os.getenv("APP_VERSION", "dev")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "msg": record.getMessage(),
            "version": VERSION,
        }
        payload.update(getattr(record, "extra_fields", {}))
        return json.dumps(payload)


def _configure_logging():
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    log = logging.getLogger("taskflow")
    log.handlers = [handler]
    log.setLevel(os.getenv("LOG_LEVEL", "INFO"))
    log.propagate = False
    return log


REQUEST_COUNT = Counter("http_requests_total", "HTTP requests", ["method", "endpoint", "status"])
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds", "Request latency", ["endpoint"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5),
)
TASKS_CREATED = Counter("tasks_created_total", "Tasks created")


def create_app():
    app = Flask(__name__)
    log = _configure_logging()
    store = {}  # in-memory; production would use RDS (see infrastructure/terraform)

    @app.before_request
    def _start():
        g.start = time.perf_counter()
        g.request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))

    @app.after_request
    def _finish(resp):
        elapsed = time.perf_counter() - g.start
        endpoint = request.url_rule.rule if request.url_rule else "unmatched"
        REQUEST_COUNT.labels(request.method, endpoint, resp.status_code).inc()
        REQUEST_LATENCY.labels(endpoint).observe(elapsed)
        resp.headers["X-Request-ID"] = g.request_id
        if endpoint not in ("/metrics", "/health"):
            log.info("request", extra={"extra_fields": {
                "request_id": g.request_id, "method": request.method, "path": request.path,
                "status": resp.status_code, "duration_ms": round(elapsed * 1000, 2)}})
        return resp

    @app.get("/health")
    def health():
        return jsonify(status="ok", version=VERSION)

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    @app.get("/api/tasks")
    def list_tasks():
        return jsonify(list(store.values()))

    @app.post("/api/tasks")
    def create_task():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not str(data.get("title", "")).strip():
            return jsonify(error="'title' is required"), 400
        task = {"id": str(uuid.uuid4()), "title": data["title"].strip(), "done": False}
        store[task["id"]] = task
        TASKS_CREATED.inc()
        return jsonify(task), 201

    @app.get("/api/tasks/<task_id>")
    def get_task(task_id):
        task = store.get(task_id)
        if task is None:
            return jsonify(error="not found"), 404
        return jsonify(task)

    @app.post("/api/tasks/<task_id>/complete")
    def complete_task(task_id):
        task = store.get(task_id)
        if task is None:
            return jsonify(error="not found"), 404
        task["done"] = True
        return jsonify(task)

    @app.errorhandler(404)
    def _404(_e):
        return jsonify(error="not found"), 404

    @app.errorhandler(405)
    def _405(_e):
        return jsonify(error="method not allowed"), 405

    @app.errorhandler(Exception)
    def _500(e):
        log.error("unhandled", extra={"extra_fields": {"error": repr(e)}})
        return jsonify(error="internal error"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
