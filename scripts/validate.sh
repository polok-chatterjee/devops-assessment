#!/usr/bin/env bash
# Local validation: lint, tests, IaC format/validate, compose config. Skips tools that are not installed.
set -euo pipefail
cd "$(dirname "$0")/.."
(cd application && flake8 . && pytest --cov=app --cov-fail-under=85 -q)
if command -v terraform >/dev/null; then
  (cd infrastructure/terraform && terraform fmt -check -recursive && terraform init -backend=false && terraform validate)
else echo "SKIP terraform (not installed)"; fi
if command -v docker >/dev/null; then
  GRAFANA_ADMIN_PASSWORD=x docker compose -f docker/docker-compose.yml config -q
  docker build -f docker/Dockerfile -t taskflow:local .
else echo "SKIP docker (not installed)"; fi
