# CI/CD design

Status: **Stage A approved by the owner on 2026-12-04 and built** (`.github/workflows/ci.yml`:
`lint`, `test`, `security`, `data-guard`). Stages B–D are still drafts.
Stage A is specified in full. Stages B–D are outlines taken from the kickoff brief; each
is re-read against current vendor documentation and re-approved when its phase starts.

## Flow

```mermaid
flowchart LR
  PR[Pull request] --> CI[ci.yml<br/>no cloud identity]
  PR -. Stage B .-> PLAN[plan.yml<br/>plan identity, read-only]
  CI --> M{Merge to main<br/>owner only}
  PLAN --> M
  M --> CI2[ci.yml on main]
  M -. Stage B .-> DEV[deploy-dev.yml<br/>deploy identity]
  DEV --> SMOKE[smoke test +<br/>one symbol-day reconciliation]
  TAG[Version tag] -. Stage C .-> REL[release.yml<br/>env: prod, owner approves]
  REL --> PYPI[PyPI trusted publishing]
  REL --> LEDGER[Ledger release]
  MAN[Manual dispatch] -. Stage B .-> BF[backfill.yml<br/>typed confirm + approval]
  NIGHT[Nightly] --> INT[integration.yml<br/>no cloud identity]
  AGENT[Change under agent/, prompts, eval/] -. Stage D .-> EVAL[eval.yml<br/>fail closed]
```

## Workflows

| Workflow | Stage | Trigger | Identity | Can touch |
|---|---|---|---|---|
| `ci.yml` | A | `pull_request`; push to `main` | None. `contents: read` only | The checkout. Nothing else |
| `integration.yml` | A | Nightly schedule; manual | None. `contents: read` | Downloads one pinned public file to the runner cache |
| `plan.yml` | B | `pull_request` (not from forks) | Plan identity: custom what-if role (Reader is not enough), federated to the `pull_request` subject | Reads Azure for what-if; bundle validate; writes one PR comment |
| `deploy-dev.yml` | B | Push to `main` | Deploy-dev identity: Contributor on the dev resource group only, federated to `main` | Dev resource group, dev bundle target, registry, dev Container App and job |
| `backfill.yml` | B | Manual only | Deploy-dev or deploy-prod identity via a protected environment | Starts one Databricks job, bounded by cluster size and run time inputs |
| `publish-checker.yml` | A+ | Version tag `checker-v*` | PyPI trusted publisher only | Publishes the local checker package (plan Phase 1b) |
| `release.yml` | C | Version tag | Deploy-prod identity via `prod` environment (owner approves); PyPI trusted publisher | Prod resource group (same image SHA as dev), PyPI project, GitHub release |
| `synthetic.yml` | C | Daily schedule | None | Calls the public API with a known query and compares the verdict |
| `eval.yml` | D | Changes under the agent, prompts or `eval/`; manual | Model endpoint identity, token-capped | Runs the agent on labelled incidents; writes one PR comment |
| `ledger-pr.yml` | D | `pull_request` touching `ledger/` | None | Validates schema, cited sources, referenced defects. Never merges |

The scheduled data pipeline is not here: it runs monthly in Databricks Workflows, not GitHub cron.
Deploy mechanics (revisions, smoke test before traffic, rollback) are in `docs/deployment.md`.

## Rules that hold for every workflow

- Top-level `permissions: {}`; each job is granted the least it needs.
- Third-party actions pinned to a full commit SHA; Dependabot proposes updates.
- `pull_request` only, never `pull_request_target`. Fork pull requests get no cloud credentials.
- Every deploy has a concurrency group, so two never run at once.
- `main` is protected: pull requests only, required checks, no direct pushes, owner included.
- No stored cloud secrets. Azure, Databricks and PyPI are reached by federation (OIDC).

## Stage A in detail (Phases 0–1, no cloud)

`ci.yml` jobs, all required checks on `main`:

| Job | What it does | Fails when |
|---|---|---|
| `lint` | ruff check and format check; mypy (strict). sqlfluff is added with the first SQL file | Any finding |
| `test` | Unit tests now; rule tests on DuckDB from Phase 1. Coverage reported, not gated | A test fails |
| `test-spark` | Rule tests for the four Spark-ported rules (R3, R6, R9, R10) on local PySpark | A ported rule disagrees with its DuckDB original. Added in Phase 3 |
| `container` | Builds each image, scans it, starts it, calls `/healthz` and one known query against the fixture ledger | Build, scan or smoke failure. Added in Phase 2 |
| `bicep` | Bicep build and lint | Build error or lint finding. Skipped until `infra/` exists |
| `security` | gitleaks over the full history, pip-audit on the lockfile, actionlint. The two binaries are pinned by version and SHA-256 and bumped by hand | A secret, a known-vulnerable dependency, or an invalid workflow |
| `data-guard` | Rejects any archive, CSV or Parquet file outside `tests/fixtures/` and `ledger/`, and any file over the size limit | Enforces the licence rule |
| `ledger-contract` | Compares the ledger schema with the last released version | A breaking change without a version bump. Added in Phase 1b |

`integration.yml`: downloads one small pinned real file at run time, verifies its published
checksum, runs the rules end to end on DuckDB, and compares with recorded results. The file
is cached on the runner and never committed. It needs rules to exist, so it is written late
in Phase 1.

Coverage is reported, not gated, on human-only modules: a threshold would invite writing
tests to satisfy a number.

## Known limits of the data guard

The guard decides by file extension, folder and size, on the files as they are at the end
of a pull request. It cannot see what a file contains. Three gaps follow, none closed:

1. **Data under another extension.** Trade rows in a `.json` or `.txt` file, or pasted
   into a `.py` file, pass if the file is under 1 MB.
2. **Real rows saved as a fixture.** A small CSV under `tests/fixtures/` passes whether
   its rows were made by hand or copied from the archive.
3. **Added and removed in one pull request.** The guard checks the final files. Pull
   requests are merged without squashing, so a data file committed and then deleted
   inside one pull request passes and still lands in history.

What covers them today is review: the owner reads every diff before merging. Scanning
every commit of a pull request would close the third gap; it is not built.

## Open items needing the owner's decision

1. **SQL dialect strategy** (D6, proposed): DuckDB canonical; four rules hand-ported to Spark.
2. **Size limit** for the data guard: 1 MB per file, 5 MB total under `tests/fixtures/`. Applied as proposed; constants in `tools/data_guard.py`.
3. **Type checker**: mypy, strict. Applied as proposed.
4. **One workspace, two bundle targets** (Stage B): confirm against current Databricks guidance.
5. **Eval thresholds and token cap** (Stage D): set by the owner.

## What this design does not do

No private networking, no per-environment subscriptions, no policy-as-code checks, no
on-call alerting. Those are what a real customer deployment would add, and the README says so.
