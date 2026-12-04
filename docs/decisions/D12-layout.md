# D12: Directory layout

- **Status:** decided
- **Raised:** 2026-11-29 (kickoff)
- **Decided:** 2026-12-04, by the owner

## Decision

| Folder | Holds | Mode |
|---|---|---|
| `src/ledger_core/` | Sizing, parser, timestamps, rule runners | Drive and Pair |
| `src/ledger_client/` | The local checker package | Pair and Build |
| `src/ledger_api/`, `src/ledger_mcp/` | Hosted API and MCP endpoint | Build |
| `sql/rules/` | Rules as SQL | Drive and Pair |
| `tests/human/` | Tests and test lists the owner writes | Owner |
| `tests/agent/` | Tests the AI writes | Build |
| `tests/fixtures/` | Hand-made sample data. The only place data-like files may live besides `ledger/` | Build |
| `tools/` | Helper scripts (data guard) | Build |
| `infra/`, `bundle/`, `containers/` | Bicep, Databricks bundle, Dockerfiles | Build, one Drive file each for Bicep and Docker |
| `agent/`, `eval/` | Triage agent and its evaluation | Build |
| `web/` | Browse page (first thing cut if time runs short) | Build |
| `ledger/` | Public output | Generated, owner-approved |
| `docs/`, `.github/` | Documents, workflows | Build |

## Why
One import package per deployable thing, rules kept as plain SQL files so they can be read
without Python, and human-written and AI-written tests kept apart so the README's split of
who wrote what can be checked by folder.

## Reopen if
A folder stays empty at the end of its phase, or two packages turn out to share most of
their code.
