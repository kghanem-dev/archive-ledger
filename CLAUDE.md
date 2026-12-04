# Working rules for this repo

Source of truth: `docs/plan.md`, `docs/deployment.md`, `docs/cicd.md`, `docs/decisions/`.
Priorities, in order: the owner's understanding, an honest repo, speed.

## Rules

1. **Three modes** (`docs/plan.md` section 5). **Drive:** the owner types; the agent
   gives the contract and a hint ladder (concept, pseudocode, one worked line) and
   reviews, but never edits the file. **Pair:** the agent writes a failing test and a
   skeleton; the owner fills the body; after 40 stuck minutes the agent completes it
   and the owner rewrites it from a blank file next session. **Build:** the agent writes.
2. **Design before code.** Structural choices need an owner-approved note or decision
   record first. Build-mode work ships in small pull requests. The owner merges.
3. **Read current docs first** for Azure Databricks, Declarative Automation Bundles,
   Microsoft Foundry, Agent Framework, AI Search, Container Apps and GitHub OIDC.
   Never write these from memory.
4. **Licence.** Source data is CC BY-NC-SA 4.0 and may not be hosted. Never commit raw
   or cleaned trade data. Nothing that monetises the project. The exchange's name stays
   out of repo and package names. Download politely: low concurrency, backoff,
   checksum verification, resume.
5. **Money and access.** Stop and ask before anything that deletes, changes access, or
   could cost more than US$5. Cheapest SKUs. Clusters auto-terminate. Every resource
   tagged `project=archive-ledger`. No Azure resource before the Phase 0 gate.
6. **Secrets.** None in the repo, none in GitHub secrets where federation works, none
   printed to the terminal.
7. **Honest history.** Small commits as work happens. No rewriting or invented history.
8. **"Explain"** means three plain sentences, then the detail.
9. **Done** means the owner can explain it aloud without notes. Quiz at the end of
   every phase and every CI/CD stage.

## Mode by path (layout: `docs/decisions/D12-layout.md`)

- **Drive:** `src/ledger_core/` sizing, parse, timestamps; `sql/rules/` r03, r05, r06
- **Pair:** the other rules in `sql/rules/` and `src/ledger_core/rules/`, Spark ports,
  skew demo, `src/ledger_client/check.py`
- **Build:** everything else (`infra/`, `bundle/`, `containers/`, `src/ledger_api/`,
  `src/ledger_mcp/`, `tools/`, `tests/fixtures/`, `.github/`)
- Every file's mode is listed in `docs/modes.md`; AI commits carry a co-author trailer.

## Workflow rules

- `main` is protected: pull requests only, required checks, no direct pushes.
- Workflows: `permissions: {}` by default, actions pinned to a commit SHA,
  `pull_request` never `pull_request_target`, a concurrency group on every deploy.
- Hand-made fixtures live only in `tests/fixtures/`. Public output lives only in `ledger/`.

## Commands (PROPOSED — settled with Stage A of CI)

```
uv sync                                   # install
uv run ruff check . && uv run ruff format --check .
uv run mypy src
uv run sqlfluff lint sql
uv run pytest                             # unit tests, DuckDB engine
uv run pytest -m spark                    # rule tests on local PySpark
az bicep build --file infra/main.bicep    # Bicep build and lint
uv run python tools/data_guard.py         # rule 4 guard, same as CI
```
