::: {custom-style="Title"}
DevOps Delivery Strategy: TaskFlow Ltd
:::

**Award in Introduction to DevOps: Principles and Practices** (Learnkey Institute, MQF/EQF Level 5)

| | |
|---|---|
| Student name | [INSERT YOUR NAME] |
| Student ID | [INSERT] |
| Module | Award in Introduction to DevOps: Principles and Practices |
| Assessment | DevOps Delivery Strategy: Individual Project and Portfolio |
| Chosen scenario | Scenario B: The Growing SaaS Start-up Outgrowing Its Scripts |
| Word count | approx. 4,392 (Parts 1 to 6 including tables; excluding cover, figures, references and appendices) |
| Supporting artefacts | Repository archive `DevOps_Project.zip` (Appendices A to D) |

**Draft status.** Generated as a draft for the student to review, verify and personalise. Company details, baselines and targets are fictional assumptions. Evidence status of every artefact is given in Appendix A. Nothing was deployed to AWS or run on GitHub.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# 1. Current-State Analysis and the Case for DevOps

## 1.1 Scenario and assumptions

This report advises TaskFlow Ltd, a fictional business-to-business task-management SaaS company based on Scenario B of the assessment brief. Every company detail below is an **assumption** made to give the analysis concrete numbers; none is measured data. TaskFlow employs seven engineers and serves roughly 400 customer organisations, and it faces a funding round and team expansion within twelve months. The product runs on hand-configured virtual servers. One senior engineer (the "Keeper") built the production environment and is the only person who understands how it is wired. Releases are made by connecting to servers over SSH and running shell scripts, about once every two weeks. Staging differs from production in operating-system patches and configuration. Incidents occur several times a month, and the monthly cloud bill is rising with no named owner and incomplete tagging.

## 1.2 Delivery problems in DevOps terms

The scenario shows the classic silo pattern. Developers write code and throw it over a wall to the Keeper, who alone can release and operate it. This creates a **handoff** at every change, a single point of failure (a "bus factor" of one), and a feedback loop measured in weeks: a defect introduced on day one is typically discovered by customers after the next fortnightly release. Kim et al. (2016) describe three principles that this arrangement violates: flow of work from development to operations, fast feedback from production back to development, and continual learning. TaskFlow has none of the three. Work queues behind one person, feedback arrives as customer complaints, and incident knowledge stays in one head.

The seven wastes of Lean software development (Poppendieck and Poppendieck, 2006) map directly onto the scenario.

| Waste | How it appears at TaskFlow |
|---|---|
| Partially done work | Code merged but unreleased for up to two weeks, accumulating risk |
| Extra features | Features built without usage telemetry, so value is never verified |
| Relearning | Production wiring rediscovered during each incident because it is undocumented |
| Handoffs | Every release and infrastructure change queues behind the Keeper |
| Delays | Waiting for release windows and for the Keeper's availability |
| Task switching | Developers interrupted by incidents and release support |
| Defects | Frequent failed changes, many caused by environment drift |

These wastes threaten the funding round: investors performing technical due diligence will ask how fast the company can change its product and how safely it recovers, and TaskFlow's honest answer is "slowly, and only if one person is available".

## 1.3 Why DevOps helps: the CALMS lens

CALMS (Culture, Automation, Lean, Measurement, Sharing) was articulated by Humble and Molesky (2011) as a way to assess whether an organisation has adopted DevOps. Applied to TaskFlow:

- **Culture:** replace "the Keeper's servers" with shared ownership of both code and production, supported by blameless post-incident reviews. Westrum's (2004) typology distinguishes pathological, bureaucratic and generative cultures, and the Accelerate research found generative, information-sharing cultures predict better delivery performance (Forsgren, Humble and Kim, 2018). TaskFlow today is closer to a bureaucratic-personal culture in which information is held rather than shared.
- **Automation:** replace manual SSH deployments with a pipeline and infrastructure as code (IaC), removing the dependence on one person's memory.
- **Lean:** limit work in progress through short-lived branches and small batches, attacking the wastes above.
- **Measurement:** adopt the four DORA delivery metrics and service-level objectives so that improvement is evidenced, not asserted.
- **Sharing:** document the system as code, run reviews, and rotate on-call so that knowledge spreads.

CALMS is a diagnostic heuristic, not a maturity model, and can be misread as a shopping list of tools. The Keeper's cooperation is the main cultural risk: a transformation that positions him as the problem will lose the knowledge it most needs, so he is cast as architect of the first Terraform import (Part 6).

## 1.4 Baseline metrics and business case

Forsgren, Humble and Kim (2018) identify four measures of software delivery performance: lead time for changes, deployment frequency, change-failure rate, and time to restore service. Later DORA reports add reliability as a further dimension (DORA, 2023). The table gives TaskFlow's **assumed** baseline and the **proposed** six-month targets; no figure is measured.

| Metric | Assumed baseline | Proposed 6-month target | Proposed measurement source |
|---|---|---|---|
| Lead time (merge to production) | 14 days | under 2 days | PR merge time to ECS deployment event |
| Deployment frequency | once per 2 weeks | at least 3 per week | Tagged releases and ECS deployments |
| Change-failure rate | 30% | under 15% | Deployments needing rollback or hotfix / total |
| Time to restore | 6 hours | under 1 hour | Incident tracker timestamps |
| Tagged share of cloud spend | 40% | over 95% | AWS Cost Explorer by tag |

The business case rests on risk (removing the single point of failure protects revenue and fundability), speed (faster response to customers than larger competitors) and cost (unowned spend addressed by tags and budgets, not by cutting capability). The costs are real: roughly a quarter of reduced feature capacity and a learning curve, phased in Part 6.

# 2. Version Control and Collaborative Workflow

## 2.1 Choice of workflow

Git is the version-control system (Chacon and Straub, 2014), hosted on GitHub so that pull requests, branch protection and GitHub Actions share one identity and permission model. For branching, the recommendation is **trunk-based development with short-lived feature branches** (Hammant, no date). Developers branch from `main`, work for hours or at most two days, open a pull request (PR), and merge back. `main` must always be releasable.

The main alternative, GitFlow-style long-lived branches, was rejected: it reproduces the partially-done-work and delay wastes, and integration problems surface late. Forsgren, Humble and Kim (2018) associate trunk-based practices with higher delivery performance. The trade-off is that incomplete work must hide behind feature flags and a weak test suite lets defects reach `main` quickly; for seven engineers and one service, GitFlow's coordination cost is not justified.

## 2.2 Collaboration controls

- **Pull requests and review:** every change enters `main` through a PR with one approval, spreading knowledge and preventing unreviewed production changes. A proposed four-hour review response norm keeps review from becoming a new bottleneck.
- **Branch protection on `main`:** required checks (`test`, `build-scan`), required review, no force-pushes, linear history, stale approvals dismissed. CODEOWNERS covers `.github/` and `infrastructure/` so the pipeline and infrastructure code are protected too.
- **Commit conventions:** Conventional Commit prefixes (`feat:`, `fix:`, `ci:`) keep history readable and support generated release notes.

## 2.3 Release tagging and traceability

Releases are annotated Semantic Versioning tags (`v1.0.0`). The tag, the container image tag and the ECS task definition revision are linked, and ECR is configured with immutable tags so a tag cannot be silently overwritten (see `infrastructure/terraform/modules/ecs`). The traceability chain is: commit, PR and reviewer, CI run, image tag, ECS deployment. For any production behaviour, an engineer can therefore answer "what changed, who approved it, what tests ran". This chain doubles as compliance evidence.

The supporting repository demonstrates the mechanics: three feature branches, `--no-ff` merges into `main` and an annotated `v1.0.0` tag (Appendix C). That history was generated by the project builder as a demonstration and does not represent historical team work. GitHub branch protection could not be applied because the repository has not been pushed; the settings are documented in `documentation/git-workflow.md`.

# 3. CI/CD Pipeline and Quality Strategy

## 3.1 Pipeline architecture

Figure 1 shows the end-to-end pipeline. A developer pushes a short-lived branch and opens a PR, which triggers GitHub Actions. The workflow (`.github/workflows/ci.yml`) has two jobs. The **test** job runs linting (flake8), the pytest suite with a coverage gate of 85%, and a dependency audit (pip-audit). The **build-scan** job builds the Docker image, scans it with Trivy (failing on high or critical vulnerabilities that have a fix available), and starts the container to smoke-test `/health`. On merge and a version tag, the intended delivery stage pushes the image to ECR and updates the ECS service. Humble and Farley (2010) describe this as a deployment pipeline: a single automated path to production, where every stage gives progressively more confidence and failure stops the line.

![Figure 1: End-to-end CI/CD pipeline. Dashed nodes are designed but not activated.](../diagrams/cicd-pipeline.png){width=100%}

TaskFlow should begin with continuous delivery (a human promotes to production) and automatic deployment to staging, because customer trust is fragile and the test suite is young; full continuous deployment becomes appropriate once the change-failure rate stays below target.

## 3.2 Test strategy and quality gates

The test pyramid (Cohn, 2009; Fowler, 2012) argues for many fast unit tests, fewer integration tests and very few slow end-to-end tests. The sample application follows this shape: unit tests cover log formatting, validation and error handling; integration-style tests drive the Flask application through its HTTP interface (task lifecycle and metrics exposure); and an end-to-end smoke test runs against the built container, with `scripts/smoke_test.sh` for deployed environments. Locally, eight tests pass with 97% line coverage. This was executed and measured; the GitHub-hosted run has not been executed.

Quality gates are explicit stop conditions: clean lint, passing tests, coverage of at least 85%, no known vulnerable dependency, no fixable high or critical image vulnerability, and a passing container health check. Coverage is a weak proxy for quality, so it is only a floor and review checks assertions. Slow or flaky gates push developers to bypass them, so the pipeline is kept to minutes and flaky tests are treated as defects.

## 3.3 Deployment strategy and rollback

Three strategies were considered. Blue-green gives instant rollback but doubles capacity and needs extra tooling on ECS; canary gives the best risk control but needs traffic weighting and automated metric analysis beyond a seven-person team today; **rolling deployment** replaces tasks gradually.

For TaskFlow, rolling deployment is chosen because the service is stateless, a minimum of two tasks is running, and risk is moderate. The service is configured with minimum healthy percent 100 and maximum 200, so new tasks must pass load-balancer health checks before old ones drain, avoiding downtime. Amazon ECS's deployment circuit breaker is enabled with rollback (AWS, no date a): if new tasks repeatedly fail to reach a healthy state, the service automatically reverts to the last steady deployment.

This mechanism has a limit that must be stated plainly: it detects tasks that fail to start or fail health checks, not a release that is healthy yet wrong, such as one that doubles the 5xx rate. Those cases are handled by CloudWatch alarms and the burn-rate alerts in Part 5, with a documented manual rollback: redeploy the previous immutable image tag. Because database rollbacks are harder than code rollbacks, schema changes should follow the expand-and-contract pattern, so that two consecutive application versions can run against the same schema.

## 3.4 Pipeline vulnerabilities and mitigations

A fast pipeline is also an attack surface and a single point of failure. The principal weaknesses and mitigations are:

- **Supply-chain compromise via third-party actions.** The current workflow references actions by version tag; tags can be moved. The mitigation is pinning to commit SHAs and using Dependabot to update them. This hardening is not yet applied and is listed as a known gap.
- **Over-privileged tokens.** The workflow sets `permissions: contents: read`. For deployment, short-lived credentials should be obtained through GitHub's OpenID Connect trust with an AWS IAM role, avoiding stored access keys.
- **Pipeline tampering.** A change to the workflow could disable the gates, so CODEOWNERS review covers `.github/`.
- **Gate noise and single point of failure.** Untrusted gates get ignored, so flaky tests have owners and Trivy uses `ignore-unfixed` (tolerating unfixed vulnerabilities, tracked separately). If GitHub Actions is unavailable, a documented break-glass procedure allows a reviewed manual deployment of an existing tagged image.

# 4. Environments, Infrastructure and Containers

## 4.1 Infrastructure as Code and drift

Infrastructure as Code means defining infrastructure in version-controlled, machine-readable files so that environments are created by executing code, not by clicking or typing commands (Morris, 2020). In the "software-defined data centre" model, networks, load balancers and databases become software artefacts that follow the same PR, review and pipeline path as application code. This matches the lifecycle of infrastructure to the application: a release that needs a new security-group rule carries that rule in the same reviewed change.

Terraform (HashiCorp, no date) was selected because it is declarative and widely documented (Brikman, 2022). Four modules (`network`, `ecs`, `rds`, `monitoring`) are composed by a root configuration, and environments differ only through variables (instance class, Multi-AZ), not undocumented manual changes.

**Configuration drift**, the divergence between declared and actual infrastructure caused by manual changes, is TaskFlow's central infrastructure problem. The strategy has four layers. (1) Remote state with locking in S3 and DynamoDB so there is one source of truth. (2) Restricted console write access, so changes go through code. (3) A scheduled `terraform plan` that alerts when real infrastructure differs from code (proposed). (4) Immutability: containers are replaced, never patched in place. Existing hand-built resources are brought under management gradually using `terraform import`, which is also the mechanism for transferring the Keeper's knowledge into code.

**Status:** the Terraform code was formatted using OpenTofu 1.8.5 (`fmt`). `validate` and `plan` could not be run because the provider registry was unreachable in the build environment, and no infrastructure was deployed. The code has therefore not been shown to be syntactically or semantically correct by a tool, and should be validated before use.

## 4.2 Containers and Docker Compose

Containers package the application and dependencies into an immutable image, so the artefact tested in CI is the one that runs in production. The Dockerfile (Docker, no date) uses a multi-stage build to keep build tooling out of the slim final image, runs as non-root (UID 10001), serves through gunicorn and defines a health check. The Compose file runs the application with Prometheus and Grafana locally (read-only filesystem, all capabilities dropped, Grafana password taken from the environment), giving every engineer a production-shaped stack in one command. Docker was unavailable in the build environment, so the image build and Compose stack were not executed; the application was run under gunicorn directly and the smoke-test script passed.

## 4.3 Orchestration: ECS Fargate versus Kubernetes

Kubernetes is powerful but carries substantial operational weight: cluster upgrades, networking plug-ins, access control and many concepts to learn. For one stateless service run by seven engineers, most of it would go unused while its cost falls on the people who most need to reduce toil. **Amazon ECS on Fargate** was chosen: AWS runs the hosts, tasks are declarative, integration with the load balancer, CloudWatch, IAM and Secrets Manager is native, and autoscaling is a small block (60% CPU target, two to six tasks).

The disadvantages are genuine. Fargate ties the design to AWS, costs more per unit of compute than self-managed instances at steady high utilisation, and offers less control over scheduling. Kubernetes becomes warranted when the company runs many independently deployed services, needs portability across clouds, needs custom scheduling or service-mesh features, or employs a dedicated platform team. Because the application is containerised and the deployment definition is declarative, migration to Kubernetes later is a bounded task rather than a rewrite, which keeps this decision reversible.

## 4.4 Scalability and maintainability

Scalability comes from stateless tasks across two Availability Zones, target-tracking autoscaling and RDS storage autoscaling; the database is the likely first bottleneck (read replicas or caching next, once load is measured). Maintainability comes from small modules, tagged resources and a single way to change anything, at the cost of design time and a Terraform learning curve.

# 5. Observability, Security and Reliability

## 5.1 Observability: metrics, logs and traces

Observability is the ability to understand internal state from external outputs. The design uses all three pillars at differing maturity.

- **Metrics:** the application exposes `/metrics` through the Prometheus client library: request counts by method, route and status, a latency histogram, and a business counter for tasks created. Prometheus scrapes it, and a provisioned Grafana dashboard shows request rate, 5xx ratio, p95 latency and task creation. On AWS, CloudWatch alarms cover load-balancer 5xx counts, unhealthy hosts, ECS CPU and RDS free storage, notifying an SNS topic. A gap exists: Prometheus and Grafana are configured only for the local stack, and a production scraper (for example a managed Prometheus service) is a proposed next step.
- **Logs:** the application emits structured JSON logs to standard output, including a request ID, status and duration, which ECS ships to CloudWatch Logs under the `awslogs` driver with 30-day retention. JSON allows queries such as "all 5xx for request ID X" rather than text searching. Log output was verified by running the application.
- **Traces:** not implemented. Distributed tracing adds little to a single service, but the request ID header is propagated now so that OpenTelemetry tracing can be added when a second service or slow downstream dependency appears.

## 5.2 SLIs, SLOs and error budgets

A service-level indicator (SLI) is a measured property of service behaviour; a service-level objective (SLO) is a target for it (Beyer et al., 2016). Two SLIs are proposed: availability (proportion of requests not returning 5xx) and latency (proportion of requests completing in under 500 ms). The **proposed** SLOs are 99.9% availability and 95% of requests under 500 ms, both over a rolling 30 days. These are proposed targets, not measurements.

A 99.9% availability SLO leaves an error budget of 0.1% of the period, which is 43.2 minutes in 30 days (43,200 minutes × 0.001). The budget turns the speed-versus-stability argument into a policy: while budget remains, the team ships quickly; when it is exhausted, feature releases pause in favour of reliability work. Alerting follows the burn-rate approach in the Site Reliability Workbook (Beyer et al., 2018). The rules in `monitoring/prometheus/alerts.yml` alert on a fast burn of the 5xx ratio and on p95 latency. These rules are a simplified single-window version of the multi-window recommendation, and the thresholds have not been tuned against real traffic.

## 5.3 Security shifted left

Security checks occur where they are cheapest. **Secrets:** no credentials appear in the repository; `.gitignore` excludes `.env` and Terraform variable files; the RDS master password is generated and held by AWS Secrets Manager (`manage_master_user_password`) and injected into the container at start-up through the task execution role, scoped to that one secret. **Scanning:** pip-audit checks dependencies, Trivy scans the image, and ECR scans on push. **Least privilege:** the database accepts traffic only from the application security group, and the application accepts traffic only from the load balancer. **Policy as Code** is *not implemented*; the proposed step is Checkov or Open Policy Agent (Conftest) evaluated against Terraform plans in CI, enforcing rules such as "no public database, all resources tagged, encryption on". **Compliance evidence** is generated as a by-product: approved PRs, pipeline logs and immutable tags form an audit trail without separate paperwork. The cost of shifting left is pipeline time and false-positive triage effort, and scanners only find known issues.

A gap remains: the load balancer listens on HTTP only, so production needs an ACM certificate and HTTPS listener before customer traffic.

## 5.4 Incident management and recovery

Incident response must not depend on the Keeper. The proposal is a shared on-call rotation across all engineers once runbooks exist; severity levels with defined response expectations; an incident commander role separate from the person fixing the fault; and a blameless post-incident review within a few days producing tracked actions, which operationalises the "continual learning" principle (Kim et al., 2016). The metric tracked is time to restore, and the aim is to reduce it by making rollback a routine, rehearsed, one-step action.

**Resilience patterns** include timeouts and retries with exponential backoff and jitter for calls to dependencies, and the circuit-breaker pattern, which stops calling a failing dependency so that failure does not cascade (Nygard, 2018; Fowler, 2014). The sample application has no downstream calls, so these are not implemented in code; they are design requirements once, for example, an email or payment service is integrated. They should be distinguished from the ECS deployment circuit breaker in Part 3, which protects releases rather than runtime calls. Runtime self-healing is provided by ECS replacing failed tasks, load-balancer health checks and autoscaling.

**Backup and disaster recovery.** RDS is configured with encryption, seven days of automated backups (allowing point-in-time restore), deletion protection and a final snapshot. The proposed recovery objectives are a **recovery point objective (RPO) of five minutes or less**, matching point-in-time restore granularity, and a **recovery time objective (RTO) of one hour** for an Availability Zone failure, using Multi-AZ in production (the staging default is single-AZ to save cost). For loss of a whole region, a proposed RTO of four hours relies on rebuilding with Terraform and restoring a cross-region snapshot copy; that copy is not yet configured. Backups that are never restored are untested assumptions, so a quarterly restore drill is proposed.

The trade-offs are explicit: Multi-AZ, extra tasks and cross-region copies cost money, scanning and review cost time, and fast releases consume error budget. The design accepts moderate cost for a two-AZ tier, defers multi-region active-active as disproportionate, and uses the error budget to arbitrate between speed and safety.

# 6. Cloud, Cost and Leading the Change

## 6.1 Cloud architecture and environment management

Figure 2 shows the AWS design: users reach an Application Load Balancer in public subnets; ECS Fargate tasks and the PostgreSQL RDS instance sit in private subnets across two Availability Zones; outbound traffic passes through a NAT gateway; logs and metrics flow to CloudWatch, and alarms and budgets notify through SNS. A proposed improvement is separate AWS accounts for staging and production within AWS Organizations, limiting the blast radius of mistakes and permission errors; this is not implemented.

![Figure 2: AWS architecture implemented in Terraform. Prometheus/Grafana are local only.](../diagrams/aws-architecture.png){width=100%}

## 6.2 FinOps and cost guardrails

FinOps is the practice of bringing financial accountability to cloud spending so that engineering, finance and business teams make informed trade-offs (FinOps Foundation, no date). Its lifecycle of informing, optimising and operating suits TaskFlow's problem of an unowned, rising bill.

- **Inform:** every resource inherits the tags Project, Environment, Owner and CostCentre through the AWS provider's `default_tags`, and cost-allocation tags are activated in billing so spend is attributable. A helper script lists resources missing an Owner tag.
- **Optimise:** the design uses small Fargate tasks (0.25 vCPU, 0.5 GB), a burstable database class and a single NAT gateway, accepting a single-AZ dependency for outbound traffic to save a fixed monthly charge. Staging can be scheduled off outside working hours (proposed). Right-sizing is reviewed monthly against measured utilisation.
- **Operate (guardrails):** an AWS Budget filtered by the Project tag alerts at 80% of actual and 100% of forecast spend; autoscaling has a maximum of six tasks to cap runaway scaling; and a named cost owner (the engineering lead, with a finance partner) reviews a one-page report monthly.

No cost estimate is given. The monthly budget variable (300 USD) is an assumed placeholder, and a real estimate needs the AWS Pricing Calculator. Fixed charges (load balancer, NAT gateway, database) will likely dominate at low traffic, a known weakness for very small workloads.

## 6.3 Automation opportunities and ROI matrix

Automation targets are selected by criteria, not enthusiasm: frequency of the task, time consumed, error and risk reduction, and the effort to automate. The matrix below uses **assumed** values to illustrate the ranking logic; they should be replaced with measured toil data.

| Candidate task | Effort (person-days) | Monthly hours saved (assumed) | Error/risk reduction | Priority |
|---|---|---|---|---|
| Build, test, scan on every PR | 3 | 40 | High | 1 |
| Deployment and rollback | 4 | 24 | High | 2 |
| Environment provisioning (Terraform) | 10 | 16 | High | 3 |
| Dependency and action updates | 1 | 6 | Medium | 4 |
| Tag-compliance and cost report | 2 | 8 | Medium | 5 |
| Backup restore test | 3 | 4 | High | 6 |
| Incident runbook actions | 5 | 6 | Medium | 7 |

Priority weighs time saved per day of effort together with risk reduction, so the pipeline comes first, and restore testing outranks items with higher raw hours because the consequence of failure is severe. If TaskFlow later adds data-heavy or machine-learning features, the same logic applies to data-validation checks, reproducible container-based training environments and cost controls on large-instance use. These are future extensions, not delivered artefacts.

## 6.4 Technical debt, collaboration and stakeholders

Cunningham (1992) introduced the debt metaphor: shortcuts buy speed now at the cost of later "interest". Hand-built production and missing tests are TaskFlow's debt. The recommendation is a visible debt register ranked by risk, with a protected share of capacity (an assumed 20%) so debt competes openly with features. Runbooks and architecture notes live in the repository and are reviewed in PRs.

For team structure, Skelton and Pais (2019) suggest stream-aligned teams supported by platform and enabling teams. At seven engineers a separate platform team is unrealistic, so the proposal is shared ownership with a rotating "platform steward" role, ensuring more than one person can deploy, restore and explain production. The Keeper leads the Terraform import and teaches by pairing.

Stakeholders need different information: executives and investors a monthly one-page DORA and SLO summary; finance spend by tag against budget; engineers reduced toil and clear decision rights. Friction is likely where product managers see reliability work as lost feature capacity, so the error budget and debt register provide a shared, quantified vocabulary.

## 6.5 Leading cultural change and adoption roadmap

Kotter (1996) emphasises a sense of urgency, a guiding coalition and short-term wins. TaskFlow's urgency is real (funding round, single point of failure). The coalition is the CTO, the Keeper and two engineers, and early wins are visible: the first green pipeline and first one-click rollback. Likely resistance includes fear of exposure from blameless reviews, scepticism about slowing feature work, and loss of status for the Keeper; each is answered by evidence, protected time and explicit recognition.

| Phase | Weeks | Change first | Outcome |
|---|---|---|---|
| 0. Baseline | 0–2 | Measure current DORA metrics; document the Keeper's knowledge; tag resources; adopt Git workflow and branch protection | Honest baseline and shared knowledge |
| 1. Pipeline | 2–6 | CI with tests, scanning and containerisation | Every change tested and packaged |
| 2. Infrastructure | 6–12 | Import production into Terraform; build staging from code; rolling deploys with rollback | Drift removed, repeatable releases |
| 3. Reliability | 12–20 | Dashboards, SLOs, on-call, runbooks, restore drill | Faster detection and recovery |
| 4. Optimise | 20–26 | FinOps review, policy as code, tracing, pin actions | Cost control and hardened pipeline |

Order matters: measurement and version control come before automation, because automating an unmeasured, undocumented process hides its problems; testing precedes infrastructure change, so refactoring has a safety net. Success is measured by the Part 1 metrics, SLO attainment, tag coverage, the number of engineers able to deploy and restore (the bus factor, target at least three), and a periodic culture survey modelled on Westrum's typology. The critical limitation of this plan is that all baselines and targets are assumptions; the first deliverable of Phase 0 is to replace them with real data and revise the plan accordingly.


```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# References

Note: URLs and access dates must be verified by the student before submission.

AWS (no date) *Amazon ECS deployment circuit breaker*. Amazon Web Services documentation. Available at: https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-circuit-breaker.html (Accessed: [insert date]).

Beyer, B., Jones, C., Petoff, J. and Murphy, N.R. (eds) (2016) *Site Reliability Engineering: How Google Runs Production Systems*. Sebastopol, CA: O'Reilly Media. Available at: https://sre.google/sre-book/table-of-contents/.

Beyer, B., Murphy, N.R., Rensin, D.K., Kawahara, K. and Thorne, S. (eds) (2018) *The Site Reliability Workbook: Practical Ways to Implement SRE*. Sebastopol, CA: O'Reilly Media. Available at: https://sre.google/workbook/table-of-contents/.

Brikman, Y. (2022) *Terraform: Up and Running*. 3rd edn. Sebastopol, CA: O'Reilly Media.

Chacon, S. and Straub, B. (2014) *Pro Git*. 2nd edn. New York: Apress. Available at: https://git-scm.com/book.

Cohn, M. (2009) *Succeeding with Agile: Software Development Using Scrum*. Boston, MA: Addison-Wesley.

Cunningham, W. (1992) 'The WyCash portfolio management system', *OOPSLA '92 Experience Report*. ACM.

Docker (no date) *Multi-stage builds*. Docker documentation. Available at: https://docs.docker.com/build/building/multi-stage/ (Accessed: [insert date]).

DORA (2023) *Accelerate State of DevOps Report 2023*. Google Cloud. Available at: https://dora.dev/research/ (Accessed: [insert date]).

FinOps Foundation (no date) *FinOps Framework*. Available at: https://www.finops.org/framework/ (Accessed: [insert date]).

Forsgren, N., Humble, J. and Kim, G. (2018) *Accelerate: The Science of Lean Software and DevOps*. Portland, OR: IT Revolution Press.

Fowler, M. (2012) *TestPyramid*. Available at: https://martinfowler.com/bliki/TestPyramid.html (Accessed: [insert date]).

Fowler, M. (2014) *CircuitBreaker*. Available at: https://martinfowler.com/bliki/CircuitBreaker.html (Accessed: [insert date]).

Hammant, P. (no date) *Trunk Based Development*. Available at: https://trunkbaseddevelopment.com (Accessed: [insert date]).

HashiCorp (no date) *Terraform documentation*. Available at: https://developer.hashicorp.com/terraform/docs (Accessed: [insert date]).

Humble, J. and Farley, D. (2010) *Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation*. Boston, MA: Addison-Wesley.

Humble, J. and Molesky, J. (2011) 'Why enterprises must adopt DevOps to enable continuous delivery', *Cutter IT Journal*, 24(8).

Kim, G., Humble, J., Debois, P. and Willis, J. (2016) *The DevOps Handbook*. Portland, OR: IT Revolution Press.

Kotter, J.P. (1996) *Leading Change*. Boston, MA: Harvard Business School Press.

Morris, K. (2020) *Infrastructure as Code*. 2nd edn. Sebastopol, CA: O'Reilly Media.

Nygard, M.T. (2018) *Release It!* 2nd edn. Raleigh, NC: Pragmatic Bookshelf.

Poppendieck, M. and Poppendieck, T. (2006) *Implementing Lean Software Development: From Concept to Cash*. Boston, MA: Addison-Wesley.

Skelton, M. and Pais, M. (2019) *Team Topologies*. Portland, OR: IT Revolution Press.

Westrum, R. (2004) 'A typology of organisational cultures', *Quality and Safety in Health Care*, 13(suppl 2), pp. ii22-ii27.


```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Appendix A: Artefact index and evidence status

| Artefact | Location | Status |
|---|---|---|
| Flask application, 8 tests | `application/` | **Implemented and tested locally**: flake8 clean, 8 passed, 97% coverage; run under gunicorn, `scripts/smoke_test.sh` passed |
| Git history, branches, merges, tag | repository `.git` | **Implemented**: generated demonstration history (Appendix C) |
| GitHub Actions workflow | `.github/workflows/ci.yml` | **Written; YAML parses; NOT run on GitHub** |
| Dockerfile, Compose | `docker/` | **Written; NOT built or run** (no Docker daemon); Compose YAML parses |
| Terraform (4 modules) | `infrastructure/terraform/` | **Formatted (OpenTofu fmt); NOT validated, planned or deployed** |
| Prometheus, alerts, Grafana | `monitoring/` | **Written; YAML/JSON parse; NOT run** |
| Mermaid diagrams | `diagrams/` | **Rendered** to PNG/SVG with mermaid-cli |
| Deployment to AWS, remote CI run, policy as code, tracing, HTTPS | n/a | **Proposed only** |
| Company, baselines, targets, SLOs, RTO/RPO, ROI figures | report | **Assumed or proposed**, not measured |

# Appendix B: Artefact explanations

**Dockerfile.** A two-stage build installs dependencies in a builder image and copies only the installed packages and `app.py` into a slim runtime image, which runs as unprivileged UID 10001 under gunicorn with a health check. This reduces image size and attack surface and makes the tested artefact identical to the deployed one.

**Compose file.** Defines the application, Prometheus and Grafana on one network with hardened container settings, so every engineer can reproduce a production-shaped environment with one command and see metrics immediately.

**Terraform.** A root configuration composes `network` (VPC, public and private subnets across two AZs, NAT), `ecs` (ECR with immutable tags, ALB, security groups, IAM roles, Fargate service with deployment circuit breaker and autoscaling), `rds` (encrypted PostgreSQL with managed secret, backups, deletion protection) and `monitoring` (SNS, CloudWatch alarms, AWS Budget). Default tags apply cost-allocation metadata to every resource. No secrets are stored in code.

# Appendix C: Git history (generated demonstration)

```
* 70d4cc9 (HEAD -> main, tag: v1.0.0) docs: add validation summary, compliance checklist, report source, status
* 12bc006 docs: add deployment and git workflow guides
*   7bfd6c0 Merge feature/infrastructure
|\  
| * 0c04a84 (feature/infrastructure) docs: add Mermaid diagrams and helper scripts
| * 6889096 feat(iac): add Terraform modules for VPC, ECS Fargate, ALB, RDS, CloudWatch, Budgets
|/  
*   03e2d70 Merge feature/ci-pipeline
|\  
| * d4ad91a (feature/ci-pipeline) ci: add GitHub Actions workflow with coverage gate, audit and Trivy; add integration tests
* |   5ed4461 Merge feature/containerisation
|\ \  
| |/  
|/|   
| * b994b6f (feature/containerisation) feat: add Prometheus config, SLO alerts and Grafana dashboard
| * a96cd50 feat: add multi-stage non-root Dockerfile and Compose stack
|/  
* f1e1e4e feat: add TaskFlow Flask API with health, task endpoints and unit tests
```

# Appendix D: CI workflow (`.github/workflows/ci.yml`)

```yaml
name: CI
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]
    tags: ["v*.*.*"]
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: application
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
          cache-dependency-path: application/requirements-dev.txt
      - run: pip install -r requirements-dev.txt
      - name: Lint
        run: flake8 .
      - name: Tests with coverage gate (>=85%)
        run: pytest --cov=app --cov-fail-under=85 --cov-report=term-missing
      - name: Dependency audit
        run: pip-audit -r requirements.txt
  build-scan:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build image
        run: docker build -f docker/Dockerfile --build-arg APP_VERSION=${{ github.sha }} -t taskflow:${{ github.sha }} .
      - name: Trivy scan (fail on HIGH/CRITICAL)
        uses: aquasecurity/trivy-action@0.28.0
        with:
          image-ref: taskflow:${{ github.sha }}
          severity: HIGH,CRITICAL
          exit-code: "1"
          ignore-unfixed: true
      - name: Smoke test container
        run: |
          docker run -d --name t -p 8000:8000 taskflow:${{ github.sha }}
          for i in $(seq 1 15); do curl -fs localhost:8000/health && exit 0; sleep 1; done
          docker logs t; exit 1
  # Deployment is NOT active: requires AWS account + OIDC role (see documentation/deployment.md).
  # deploy:
  #   if: startsWith(github.ref, 'refs/tags/v')
  #   needs: build-scan
  #   permissions: {id-token: write, contents: read}
  #   steps: configure-aws-credentials (role-to-assume) -> ECR login -> push -> ecs update-service
```
