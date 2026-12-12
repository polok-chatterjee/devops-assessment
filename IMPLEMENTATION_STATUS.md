# Implementation status (inspection of delivered ZIP, before Ubuntu implementation)

## Verified in the generating sandbox (not on your machine yet)
flake8 clean; pytest 8 passed, 97% coverage; gunicorn + smoke_test passed; OpenTofu fmt; YAML parse; Mermaid render.

## Defects found on inspection (fixed in revised ZIP)
| # | Defect | Fix |
|---|---|---|
| 1 | Compose `read_only: true` + gunicorn needs writable temp dir -> container would likely fail to start | `tmpfs: /tmp` in Compose; `--worker-tmp-dir /dev/shm` in Dockerfile (also covers ECS `readonlyRootFilesystem`) |
| 2 | 2 gunicorn workers: in-memory task store and Prometheus counters are per-process -> inconsistent GET results and metrics | `--workers 1 --threads 4`; real fix = RDS + prometheus multiprocess mode (future work) |
| 3 | RDS `performance_insights_enabled = true` unsupported on db.t4g.micro -> apply would likely fail | set false |
| 4 | Script exec bits lost / stray `.terraform` dir in ZIP | `chmod +x scripts/*.sh`; dir removed |

## Report claims vs code (to correct in report update)
| Claim | Reality |
|---|---|
| DB credentials injected into container | Injected by Terraform design, but app never reads DB; RDS unused by code |
| Prometheus alerts work | Rules written; thresholds untested; never loaded |
| Grafana dashboard provisioned | JSON/provisioning never loaded |
| CI pipeline | Never run on GitHub; pip-audit/Trivy results unknown |
| Terraform | Unvalidated; possible provider-schema errors |
| Docker image/Compose | Never built/run; defects 1-2 found by inspection |
| Report figure counts (8 tests, 97%) | True in sandbox; re-verify on your machine |

## Needs installing/config on Ubuntu
python3-venv, git, Docker Engine + compose plugin, Terraform (HashiCorp apt repo), GitHub account + SSH key/PAT, `GRAFANA_ADMIN_PASSWORD` env var.

## Cannot be tested locally
AWS deployment (needs account, costs money), ECS circuit breaker behaviour, CloudWatch alarms, Budgets, Secrets Manager injection, OIDC deploy job.

## Evidence checklist (all pending)
pytest output; git log graph; docker build; docker ps; Prometheus targets page; Grafana dashboard; Actions green run; terraform validate; terraform plan (needs fake/real creds; plan needs credentials or `-refresh=false` with mock).
