# Who wrote what

Three modes (`docs/plan.md` section 5). **Drive:** the owner types every line. **Pair:**
AI writes a failing test and a skeleton; the owner writes the body. **Build:** AI writes;
the owner approves the design, reviews and merges. This table is updated in the same pull
request that adds a file.

| Path | Mode | Written by | Note |
|---|---|---|---|
| `docs/archive/plan-2026-11-27.md` | n/a | Owner | Original plan, unchanged |
| `docs/` (everything else) | Build | AI, owner-reviewed | Owner corrects `discovery.md` before the Phase 0 gate |
| `README.md`, `CLAUDE.md`, `.gitignore` | Build | AI, owner-reviewed | |
| `LICENSE` | n/a | Apache Software Foundation | Verbatim Apache-2.0 text |
| `ledger/README.md` | Build | AI, owner-reviewed | |
| `src/ledger_core/sizing.py` | Drive | Docstring: AI. Code: owner | No code yet |
| `tests/human/` | Owner | Owner | Not started |
| `pyproject.toml`, `uv.lock`, `.python-version` | Build | AI, owner-reviewed | |
| `tools/data_guard.py` | Build | AI, owner-reviewed | |
| `tests/agent/` | Build | AI | |
| `tests/fixtures/listing/` | Build | AI | Hand-made listing pages for `parse_page` tests |
| `.github/` | Build | AI, owner-reviewed | |
| `src/ledger_core/__init__.py` | Build | AI | One-line package marker |
