# TaskFlow DevOps Assessment (Scenario B)
Fictional SaaS start-up "TaskFlow Ltd" (all company figures are assumptions). Flask API + CI/CD + Docker + Terraform (AWS ECS Fargate/ALB/RDS) + Prometheus/Grafana.

| Path | Content |
|---|---|
| application/ | Flask app, tests (pytest, 97% coverage) |
| docker/ | Dockerfile (multi-stage, non-root), Compose (app+Prometheus+Grafana) |
| .github/workflows/ci.yml | lint, test+coverage gate, pip-audit, build, Trivy, smoke test |
| infrastructure/terraform/ | network, ecs (ECR/ALB/Fargate/IAM/autoscaling), rds, monitoring (CloudWatch/SNS/Budgets) |
| monitoring/ | Prometheus config + SLO alerts, Grafana provisioning + dashboard |
| diagrams/ | Mermaid sources + PNG/SVG |
| documentation/ | deployment, git workflow, validation summary, compliance checklist |
| report/ | report source |

Quick start: `cd application && pip install -r requirements-dev.txt && pytest`. Full local stack and AWS steps: `documentation/deployment.md`. Validation status: `documentation/validation-summary.md`.
