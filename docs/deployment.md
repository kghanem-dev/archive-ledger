# Deployment engineering plan

Status: **draft, awaiting approval.** Built in Phase 2 (`docs/plan.md` section 8).
Items marked *verify* are re-read against current vendor documentation before they are built.

## 1. What runs where

| Thing | Runs as | Size | Lifetime | Cost shape |
|---|---|---|---|---|
| `api` container | Container Apps app | 0.25 vCPU, 0.5 GiB, 0–2 replicas | Scales to zero when idle | Inside the monthly free grant at this traffic |
| `downloader` container | Container Apps job, manual or scheduled | 0.5 vCPU, 1 GiB, one replica | Runs, exits | Seconds of vCPU; free grant |
| Rules at scale | Databricks job cluster | Smallest node type, 1–4 workers, capped | Created per run, terminates at the end | DBUs plus VMs, only while running |
| Triage agent | Container Apps job calling Foundry | One replica | Monthly | Model tokens, capped |
| Storage | ADLS Gen2, LRS | Measured in Phase 0 | Always on | Per GB-month |
| Registry | See D7 | A few images | Always on | D7 |
| Logs | Log Analytics workspace, daily cap | Small | 30-day retention | Per GB ingested, capped |

**Servers:** no virtual machines, no always-on cluster, no database server, so no operating
system is patched by hand. What still ages and is patched: the base image digest, the
Python lockfile, the Databricks runtime version and the pinned action SHAs. Dependabot
proposes updates; a weekly workflow rebuilds and rescans the images.

**Images:** multi-stage Dockerfile, slim Python base pinned by digest, non-root user, no
secrets, no data. One image per component, tagged with the git commit SHA. The same image
is promoted from dev to prod; it is never rebuilt for prod. Each build is scanned (Trivy,
fail on fixable high or critical findings), and an SBOM and build attestation are attached.

**Ledger delivery.** The ledger is not baked into the image. The release workflow copies
the release files to the ledger blob container and verifies their SHA-256. The API
downloads, at startup, the version named in its `LEDGER_VERSION` setting. A new ledger is
therefore a new revision: reload and rollback are both revision changes. `/readyz` returns
the ledger version, its hash and its "covers through" date.

**Downloader run safety.** Manifest-driven skip (never refetch an unchanged file), write to
a temporary name then rename, a blob lease as a run lock, parallelism 1, an explicit
replica timeout (the default is 30 minutes), and work chunked per symbol-month so a run
resumes where it stopped. The monthly Databricks Workflow starts the downloader first and
runs rules only when it reports success.

## 2. Environments

| Environment | Where | Purpose | Data |
|---|---|---|---|
| `local` | Docker Compose on the laptop | Run the `api` image against a fixture ledger; run rules on DuckDB | Synthetic fixtures; one cached real file |
| `dev` | Resource group `rg-archive-ledger-dev` | Every merge to `main` deploys here | Fixture ledger, then a 1% slice |
| `prod` | Resource group `rg-archive-ledger-prod` | Released by version tag with owner approval | The public ledger |

One subscription, one Databricks workspace, dev and prod separated by resource group and
by Unity Catalog catalog (*verify* current guidance). A real customer would use separate
subscriptions; the README says so.

Every resource is tagged `project=archive-ledger` and `env=<name>`. Naming:
`<type>-archive-ledger-<env>`.

Local parity: CI runs on Linux. On a Windows laptop the repo lives inside WSL2 Ubuntu so
paths, line endings, Docker and PySpark behave as they do in CI.

## 3. Identity and access

| Identity | Used by | Can do | Cannot do |
|---|---|---|---|
| Plan | Pull requests from this repo | Bicep what-if (custom role, *verify*), bundle validate | Change anything; run on fork pull requests |
| Deploy-dev | Merges to `main` | Contributor on the dev resource group | Touch prod; assign roles |
| Deploy-prod | `prod` environment after owner approval | Contributor on the prod resource group | Run without approval; assign roles |
| `api` managed identity | The running API | Read the ledger container | Read raw or clean data |
| `downloader` managed identity | The download job | Write raw storage and the manifest | Read or write the ledger |
| Databricks access connector | Job clusters | Read raw, write clean and defects | Anything outside its storage paths |

GitHub signs in by federation (OIDC): no client secret exists. Key Vault is used only if a
secret cannot be avoided (the Foundry endpoint may need one, *verify*).

**Bootstrap.** `infra/bootstrap.bicep` is run once per environment by the owner, signed in
as themselves. It creates the identities, their role assignments (including image pull on
the registry, which must exist before the first deploy), the federated credentials, the
registry and the budget. CI never holds permission to assign roles. Deploying is therefore
"one bootstrap command, then one deploy command", not zero manual steps.

### 3a. Databricks (built in Phase 3, *verify* every item against current docs)

- Workspace in Bicep, Premium tier (Standard is retired), with a Unity Catalog metastore,
  an access connector, a storage credential, external locations, and `dev` and `prod` catalogs.
- A bundle-deploy service principal federated to GitHub, separate per environment.
- A **cluster policy** that enforces the limits: maximum workers, an allowlist of node
  types, auto-termination, and a pinned runtime. Jobs can only use this policy.
- Every job sets a timeout and `max_concurrent_runs: 1`.
- VM quota for the chosen node family is checked before the first run.

## 4. Deploy flow

```mermaid
flowchart LR
  PR[Pull request] --> CI[Checks + image build + container smoke test]
  PR --> WHATIF[what-if comment]
  CI --> MERGE{Owner merges}
  MERGE --> BUILD[Build image, tag = commit SHA, scan, push]
  BUILD --> BICEP[Deploy Bicep to dev]
  BICEP --> REV[New revision, 0% traffic]
  REV --> SMOKE{Smoke test on the revision URL}
  SMOKE -- pass --> SHIFT[Shift traffic to new revision]
  SMOKE -- fail --> KEEP[Traffic stays on old revision; workflow fails]
  SHIFT --> DATA[From Phase 3: one symbol-day pipeline run; assert reconciliation]
  TAG[Version tag] --> APPROVE{Owner approves prod}
  APPROVE --> PROD[Same image SHA to prod, same smoke test]
```

This needs multiple-revision mode, which is not the default, and a way to reach a revision
that has no traffic; one Microsoft page lists revision labels as preview (*verify* before
building, and fall back to "deploy, smoke test, revert on failure" if it is not stable).
A failed smoke test never takes traffic, so rollback of a bad deploy is the default.

**Walking skeleton.** The first Phase 2 deploy carries a fixture ledger of a few rows. The
whole path (build, scan, deploy, verify, roll back) is proven before any real data exists.

## 5. Scalability

| Dimension | Design | Limit we accept |
|---|---|---|
| API reads | Stateless container; DuckDB opens read-only Parquet; replicas 0–2 | Cold start of a few seconds after idle |
| Ledger size | Megabytes; loaded per replica | Rework if the ledger passes ~1 GB |
| Download | Fixed low concurrency by design (licence) | Wall-clock days, measured in Phase 0 |
| Rule compute | Per-file work parallelises; cluster capped at 4 workers and a max run time | Cap raised only by a manual, approved backfill run |
| Skew | Two symbols dominate; measured and handled in Phase 3 | Documented in the benchmark |
| Cost | Enforced limits: cluster policy, job timeout, maximum replicas. Budget alerts and the log daily cap only warn, and late; they are not limits | Anything over US$5 needs owner approval |

Before each pipeline run a written estimate (nodes × hours × rate) goes in the run request.
A cost table of every always-on line (storage, registry, logs) is kept in the runbook and
filled with real prices in Phase 2; the registry alone is about US$5 a month, so it needs
the owner's approval under the spending rule.

Non-functional targets, given numbers in Phase 2 and checked: API p95 latency and cold
start time; ledger freshness (days behind the newest monthly file); recovery time by
redeploying from the repo; no personal data anywhere in the system. Availability is
best-effort with no SLA, because the API scales to zero.

### 5a. Public API exposure

The API is public and unauthenticated, so abuse is the main risk. External ingress on the
default domain, HTTPS only, no custom domain. CORS limited to GET from any origin. A per-IP
rate limit in the app and a request timeout. Parameterised queries only: no endpoint
accepts SQL. The MCP endpoint is read-only. Maximum replicas is the cost bound.

## 6. How we know everything is working

| Layer | Check | When | Fails how |
|---|---|---|---|
| Code | Lint, types, unit tests, rule tests | Every pull request | Required check |
| Container | Image builds; vulnerability scan; container starts and answers `/healthz`; one known query returns the expected verdict from the fixture ledger | Every pull request | Required check |
| Infrastructure | Bicep build, lint, what-if posted as a comment | Every pull request | Required check |
| Deploy | Liveness and readiness probes; smoke test on the new revision before traffic | Every deploy | No traffic shift |
| Data, per run | Reconciliation at every hop: rows read = rows written + rows rejected; file count = manifest count | Every pipeline run | Run fails, nothing published |
| Data, reproducibility | Same manifest gives the same content hash (SHA-256 over sorted rows) | Phase 3 gate; each release | Release blocked |
| Ledger | Schema contract; every incident's sources resolve; every referenced defect exists | Every ledger pull request | Required check |
| Runtime | Alerts: job failure, API 5xx rate, budget threshold, ledger older than its "covers through" window | Continuous | Email to the owner |
| End to end | Scheduled synthetic check: call the public API with a known symbol and date, compare the verdict | Daily | Alert |
| Human | Post-deploy checklist in the runbook; a rollback drill and a break-and-fix drill in each phase that deploys (2, 3, 4) | Each release | Release not announced |

**Evidence page.** `docs/evidence.md` lists each check above with a link to its latest
run, so "is everything working" has one place to look.

Health endpoints: `/healthz` (process is up), `/readyz` (ledger loaded, version and
"covers through" date returned). Logs are structured JSON with a request ID; the pipeline
logs run ID, manifest hash and counts.

## 7. Rollback and recovery (goes into `docs/runbook.md`, drilled in Phases 2, 3 and 4)

The manifest and defects history cannot be rebuilt: upstream files are replaced, so a
re-run sees different inputs. That storage has blob versioning, soft delete and a delete
lock; the manifest is exported with every release; teardown leaves it in place unless the
owner passes an explicit flag. Teardown itself is one documented command per environment.

| What went wrong | Action |
|---|---|
| Bad API deploy | Traffic back to the previous revision |
| Bad infrastructure change | Redeploy the previous tagged Bicep |
| Bad pipeline code | Redeploy the previous bundle tag |
| Bad table write | Delta time travel to the prior version |
| Bad ledger release | Mark the release withdrawn, repoint "latest" to the prior one, client warns |
| Takedown request | Remove the ledger from all three places it lives: GitHub release assets, the ledger blob container, the running API (scale to zero). Steps written out |

## 8. Deploy it yourself (the forward-deployed test)

Phase 6 gate: a reader with an empty Azure subscription follows `docs/deploy-your-own.md`
and gets a working dev environment with one bootstrap command and one deploy command. That needs parameterised Bicep with no hard-coded
names or IDs, a short prerequisites list, the identity commands in order, expected cost,
and a teardown command. A handover page lists what is running, what it costs, what alerts
exist, and the first three things to check when something breaks.

## 9. Open items

1. **D7 registry.** GitHub Container Registry is free for public images. Azure Container
   Registry Basic is a small fixed monthly charge (*verify* the current price) and lets
   Container Apps pull by managed identity, which is the pattern a Microsoft architect
   expects. Lean: Azure Container Registry, if the owner accepts the charge.
2. Daily cap value for Log Analytics and the budget alert amount.
3. Whether the synthetic check runs from GitHub Actions or Azure Monitor.
4. Email address or channel for alerts.
