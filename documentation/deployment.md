# Deployment guide (NOT executed in this project)

Status: Terraform formatted with OpenTofu 1.8.5 `fmt`. `validate`, `plan`, `apply` were NOT run (provider registry unreachable; no AWS credentials).

## Run locally
```
export GRAFANA_ADMIN_PASSWORD='choose-one'
docker compose -f docker/docker-compose.yml up --build
scripts/smoke_test.sh http://localhost:8000
```
App :8000, Prometheus :9090, Grafana :3000 (dashboard "TaskFlow Service").

## Deploy to AWS (manual actions)
1. Create S3 bucket + DynamoDB lock table for state; uncomment `backend "s3"` in versions.tf; `terraform init -backend-config=...`.
2. `terraform apply -target=module.ecs.aws_ecr_repository.app`, then push the first image (tag `v0.1.0`).
3. `cp example.tfvars terraform.tfvars`, set image URI and alert email, run `terraform plan`, review, then `terraform apply`.
4. Confirm the SNS email subscription. Activate cost-allocation tags (Project, Environment, Owner) in Billing.
5. Add an ACM certificate and HTTPS listener before real traffic (not included).
6. Activate CI deployment: create a GitHub OIDC IAM role and enable the commented `deploy` job in `.github/workflows/ci.yml`.

## Known gaps
HTTP-only listener; app uses an in-memory store (RDS provisioned, not wired in code); Prometheus/Grafana run locally only (AWS side uses CloudWatch); Terraform Fargate tasks have no Prometheus scraper.
