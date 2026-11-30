# Archive integrity ledger: build plan (revision 2)

Revised Nov 29, 2026. Status: **approved by the owner on 2026-11-29; Phase 0 in progress.**
Original: `docs/archive/plan-2026-11-27.md` (kept unchanged; its sources still apply).
Companion pages: `docs/deployment.md` (how it runs and how we know it works),
`docs/cicd.md` (pipelines), `docs/decisions/` (decision records).

## 0. What changed from revision 1, and why

| Change | Reason |
|---|---|
| "Any ID gap is a missing trade" narrowed to spot, after proof | Futures exclude insurance-fund and ADL trades by design (exchange API docs) |
| File manifest and rule R0 added | Archive files are silently replaced years later (S3 last-modified dates) |
| Evidence holds no prices or quantities; snapshots, not a feed | Terms clause 2.4 covers derived data; 4.3 bars hosting derivative feeds |
| Working model: AI-assisted, three modes (section 5) | Owner is a beginner coder and wants AI help with ownership, not hand-only |
| Deployment engineering made a first-class deliverable | Owner wants containers, servers and proof that everything works |
| Walking skeleton deployed before data scale | Proves the deploy path while the system is still small |
| Local checker published at the end of Phase 1 | First user contact moves from hour ~66 to hour ~50 |
| Top-N symbols by default; hours 109 → ~200 | First estimate was about half; all-symbols download takes weeks |
| R12–R13, COIN-M, second exchange, live capture cut | No user or learning link at this size |

## 1. The product

Researchers and hobbyist backtesters download a crypto exchange's free public archive and
assume it is complete. It is not, and nobody publishes where it breaks at row level.

**The product:** a public, versioned integrity ledger for that archive, a local checker
(`pip install`, point it at your files), and a small hosted API that answers "is this
symbol and date range safe to use, and if not, what is wrong?"

Honest claim: no public row-level ledger was found as of 2026-11-29. Nearest work: a
futures file-availability package (no in-file checks) and several local-only validators.

## 2. Facts checked on 2026-11-29

| Fact | Status |
|---|---|
| Futures trade IDs skip by design (insurance fund, ADL) | Verified, exchange API docs |
| Spot trade IDs rise by exactly 1 | **Not documented.** Must be proven on real files in Phase 1 |
| Files are replaced after publication, without changelog entries | Verified on S3 listings |
| Microsecond timestamps: spot only, from 2025-01-01 | Verified, source repo README |
| Header rows: vary by market and era, undocumented | Detect per file |
| Monthly files land in the first days of the next month | Verified |
| Checksums are SHA-256 | Verified |
| BTCUSDT spot trades: ~6.9 billion rows, ~80 GB compressed | Listing verified; total to re-measure |
| Whole-archive size | **Unknown.** Phase 0 measures it |
| Listing endpoint: S3 ListObjects, 1,000 keys per page, `marker` paging | Verified by calling it |

## 3. Licence position (not legal advice)

Terms v1.0 (Aug 26, 2026), CC BY-NC-SA 4.0. Clause 2.4 puts derived data under the terms;
4.5 allows non-commercial redistribution with attribution and share-alike; 4.3 bars hosting
the datasets or "derivative real-time or historical data feeds"; 8.3 bars using the
exchange's name to market software. The 4.3 / 4.5 tension is unresolved.

What we do about it:
1. Never host or commit raw or cleaned trade data. Private storage only.
2. Ledger evidence holds IDs, counts, timestamps, file names and hashes. Never prices or quantities.
3. The ledger is published as versioned snapshots under CC BY-NC-SA 4.0 with attribution, only from places the owner can delete (the GitHub release, a blob container, the API). A takedown path is written in the runbook.
4. No monetisation, no commercial tie-in, exchange name out of repo and package names.
5. Polite download: low fixed concurrency, backoff, checksum verify, resume, changed files only.
6. Owner re-reads the terms PDF at the Phase 0 gate and before each public release.

## 4. Rules (deterministic, no AI)

Every rule writes to one `defects` table: rule, market, symbol, date, file, file checksum,
ID or time range, severity, evidence, ledger version.

| Rule | Check | Notes |
|---|---|---|
| R0 | File replaced since last seen | Free from the manifest diff |
| R1 | SHA-256 matches the published checksum | |
| R2 | Expected daily and monthly files exist | Uses an "expected by" date so the newest period is not flagged |
| R3 | Daily files reconcile with the monthly file (IDs, row count) | |
| R4 | Shape: columns match the documented format; header detected per file | |
| R5 | Timestamp unit, by magnitude, compared with what market and date predict | Mixed units in one file is its own defect |
| R6 | Trade-ID continuity across file boundaries | **Exact on spot only, after the Phase 1 proof.** On futures: `unexplained_gap`, confirmed by R9/R10 before it is called a defect |
| R7 | Time never goes backwards as IDs rise; rows fall inside the file's UTC period | |
| R8 | Price and quantity above zero; quote quantity equals price × quantity | DECIMAL arithmetic, never floating point |
| R9 | Trades vs aggregated trades | Semantics defined per market when built |
| R10 | One-minute bars rebuilt from trades match published bars | Empty minutes defined when built |
| R11 | Kline continuity; flat zero-volume runs flagged | |

Design notes:
- R6 is written first as a window-function query over rows (the "gaps and islands" pattern
  the owner wants to learn). In Phase 3 a cheaper per-file summary version is added
  (min, max, count, distinct count, then a boundary join) with a test that both agree.
- DuckDB is the canonical engine. Only R3, R6, R9 and R10 are ported to Spark, where the
  scale is. Every other rule runs on DuckDB only.
- Spark is a stated learning goal. The README reports the same-slice Spark-vs-DuckDB
  benchmark in time and dollars, whichever wins.

## 5. Working model: AI-assisted, owner-owned

Replaces the hand-only rule. Three modes; every file is labelled with one, and the README
publishes the split.

| Mode | Who types | Used for | How it works |
|---|---|---|---|
| **Drive** | Owner | Sizing script, CSV parser, timestamp normaliser, R3, R5, R6 (window version); the Spark port of R6; one Dockerfile; one Bicep module | AI gives the contract, then a hint ladder on request: concept → pseudocode → one worked line. AI reviews; it does not edit the file |
| **Pair** | Both | R1, R2, R4, R7, R8, R9–R11, summary R6, other Spark ports, skew demo, client check function | AI writes a failing test and a skeleton. Owner fills the body. Hint ladder up to 40 minutes; then AI completes it and the owner rewrites it from a blank file next session |
| **Build** | AI | Bicep, pipelines, containers, API, MCP server, downloader, bundle config, fixtures, CI tooling | Owner approves a short design note first, reviews the pull request, merges |

Rules that hold in every mode:
- **Ownership test:** a piece is done when the owner can explain it aloud without notes
  and answer the phase quiz. This applies to Build-mode work as much as Drive.
- **Design before code:** anything structural (schema, layout, identity, scaling, cost)
  gets a decision record written or approved by the owner before AI writes code.
- **Honest labelling:** AI-written commits carry a co-author trailer. No file is presented
  as hand-written if it was not.
- **Practice ramp:** Phase 1 starts with three warm-up SQL exercises on fixture data
  (LAG, running difference, gaps and islands) before R6. Phases 1b, 2 and 3 each start
  with a one-hour typed exercise (a package, a Dockerfile, a Spark query).
- **Owner writes the test list.** Before AI writes Pair or Build code, the owner lists the
  cases it must pass, in plain words.
- **Review checklist.** The owner reviews every pull request against a short checklist
  (what changed, what could break, cost, secrets, how it was verified).
- **Break-and-fix drill.** In each phase that deploys, AI injects one fault without saying
  what; the owner finds it from logs and metrics and writes a short postmortem.
- **Diagram from memory.** At each gate the owner draws the architecture unaided.

## 6. Architecture

| Layer | Service | Notes |
|---|---|---|
| Download | Container Apps **job** (`downloader` image) | I/O-bound, so no Spark cost. Writes zips and the manifest |
| Raw (private) | ADLS Gen2 | Checksums always kept. Zips kept only if size allows (D4) |
| Clean (private) | Delta on ADLS, liquid clustering | No partitioning; clustering keys chosen by measurement |
| Rules at scale | Spark SQL on Azure Databricks job clusters | Ephemeral, auto-terminating, size and run time capped |
| Ledger (public) | Versioned snapshot: Parquet tables plus JSONL incidents | Megabytes. GitHub Release is the source of record |
| Serving | FastAPI + DuckDB in a container on Container Apps (`api` image) | Scale to zero. Also serves the MCP endpoint |
| Client | Python package on PyPI | Local check of the user's own files; ledger lookup |
| AI | Microsoft Foundry + Agent Framework; AI Search free tier | Monthly, on new defects only, token cap |
| Platform | Bicep, GitHub Actions with federated sign-in | No stored cloud secrets |
| Schedule | Databricks Workflows, monthly after monthly files land | Watched: staleness alert, "covers through" date in every release |

No operating system is patched by hand: compute is containers that scale to zero and job
clusters that terminate. Images, dependencies and runtimes still need updates. Detail in
`docs/deployment.md`. The ledger lives in three places (GitHub release, a blob container,
the running API), and the takedown steps cover all three.

## 7. What each role needs to see, and which phase produces it

| Role | Artefact | File | Phase |
|---|---|---|---|
| Data engineer | Rules with tests; manifest and versioning | `sql/rules/`, `tests/` | 1 |
| Data engineer | Data model diagram and data dictionary | `docs/data-model.md` | 1, updated in 4 |
| Data engineer | Ledger data contract with schema versioning | `ledger/contract.yaml` | 1b |
| Data engineer | Reconciliation counts, lineage, content-hash proof, benchmark, cost per run | `docs/benchmark.md` | 3 |
| Solutions architect | Decision records | `docs/decisions/` | every phase |
| Solutions architect | Numeric non-functional targets, cost model, identity design | `docs/deployment.md` | 2 |
| Solutions architect | Threat model; well-architected review; what a real customer would add | `docs/threat-model.md`, `docs/review.md` | 2, revisited in 5 |
| Forward-deployed engineer | Discovery note: who has the problem, in their words, with links | `docs/discovery.md` | 0 |
| Forward-deployed engineer | Runbook, rollback and break-and-fix postmortems, evidence page | `docs/runbook.md`, `docs/evidence.md` | 2–4 |
| Forward-deployed engineer | Deploy-it-yourself guide, handover page, feedback from a real user | `docs/deploy-your-own.md`, `docs/handover.md` | 4, 6 |

## 8. Phases and gates

Hours assume a beginner coder with AI help. The total is about 200 hours: roughly 33 weeks
at 6 h/week, 20 at 10. The independent review put Phases 2 and 3 at 45 hours each for this
builder, not 28. If the calendar has to shrink, Phase 5 is the cut, and the README says so.

| Phase | Hours | Work | Gate |
|---|---|---|---|
| 0. Size and scope | 8 | Sizing script (Drive). Discovery note. Terms read. Output: files, bytes, estimated download days at fixed concurrency, cost estimate. Registry choice (D7) and alert routing closed | Numbers in hand; top-N chosen (D5); spending limits written down. **No Azure resource before this** |
| 1. Rules, local | 44 | SQL warm-ups. Parser, normaliser, manifest and R0, R1–R8 on DuckDB (R2 needs only the listing, so the reported missing-range pairs can be checked without downloading). Synthetic fixtures. Spot ID-semantics note. Data model. Slice straddles 2024-12 / 2025-01 | One public report reproduced or refuted (the missing-range report via R2 is the reachable target); each rule explained aloud |
| 1b. Ship checker | 8 | Package, trusted publishing, README, ledger contract | On PyPI; owner has posted the finding. A response is recorded, not required |
| 2. Platform skeleton | 44 | Narrow re-review of `docs/deployment.md` against current docs. Bootstrap, Bicep, registry, `api` and `downloader` containers, deploy to dev with a fixture ledger, observability, smoke tests, threat model, rollback and break-and-fix drills | One bootstrap command, then a commit goes from pull request to a verified dev deploy untouched; both drills done and written up |
| 3. Scale | 44 | Downloader run for top-N, Databricks and Unity Catalog, Spark ports, summary R6, skew demo, benchmark | Two runs on one manifest give the same content hash; rows, minutes, dollars inside the written limits |
| 4. Reconcile and release | 18 | R9–R11, ledger tables, prod release, client reads the release | Totals reconcile; prod verified; one person who is not the owner uses it |
| 5. Triage agent | 22 | Keyword baseline first, then agent for grouping and citation; 20–30 labelled tasks; injection controls | Eval numbers published; agent cut to drafting if the baseline ties |
| 6. Write-up and handover | 10 | README with numbers and failures, diagram, handover page, deploy-it-yourself guide | Repo pinned; a fresh-subscription deploy works from the guide |

Phases 0–4 are a complete, useful project on their own.

## 9. Triage agent and its evaluation

Rules find what is wrong. The agent groups defects into incidents and retrieves citations
that explain them. It does not write to the ledger.

- **Flow:** agent reads new defects, retrieves from the index, emits a JSONL proposal.
  A deterministic workflow opens the pull request, limited to `ledger/incidents/`.
  The owner merges. Nothing merges automatically.
- **Injection controls:** retrieved text is data; URL allowlist; plain-text fields only;
  no model credentials on fork pull requests.
- **Eval:** 20–30 labelled real incidents; baseline is rules plus time-window clustering
  plus keyword search; repeated trials; forum threads that describe a labelled defect are
  excluded from the index. Thresholds and token cap set by the owner. Fail closed.

## 10. Decisions

| # | Question | Status | Lean |
|---|---|---|---|
| D1 | Separate query agent? | open | Replace with the MCP endpoint |
| D2 | Live capture? | open | Out of scope for v1 |
| D3 | Second exchange? | open | Out of scope for v1 |
| D4 | Keep raw zips? | open | Decide at the Phase 0 gate with sizes |
| D5 | Scope | open | Top-N by default; N set at the Phase 0 gate |
| D6 | SQL dialect strategy | decided | DuckDB canonical; hand-port four rules to Spark |
| D7 | Container registry | open | See `docs/deployment.md`; closes at the Phase 0 gate |
| D8 | Retrieval for the agent | decided | AI Search free tier; local keyword search as baseline |
| D9 | Schedule | decided | Monthly Databricks Workflow with a staleness alert, not nightly |
| D10 | Drop R12–R13 and COIN-M | decided | Drop |

D6 and D8–D10 were decided by the owner's approval of this revision. Records: `docs/decisions/`.

## 11. Risks

1. Spot IDs turn out not to be strictly sequential. Then R6 is reported as "unexplained gap" everywhere and the README says so.
2. The exchange objects to the ledger. One host, a takedown path, no prices in evidence.
3. The archive is small enough for one machine. The benchmark says so in public.
4. The project stalls at Phase 3. Phases 1b and 2 already leave a published checker and a working deployment.
5. Spend. Enforced by a cluster policy, job timeouts and maximum replicas; budget alerts only warn. Owner approval over US$5.
6. A stale ledger that looks current. "Covers through" date, staleness alert, client warning.
7. Owner can run it but not explain it. Ownership test and quizzes gate every phase.

## 12. Standing review loop

Every phase runs the same loop, and it is part of the gate:

1. **Research.** Read current vendor documentation for anything the phase touches. Record what changed.
2. **Design note.** Owner approves the structure before code.
3. **Build** in the mode section 5 assigns.
4. **Verify.** The checks in `docs/deployment.md` section 6 pass.
5. **Adversarial review.** A fresh reviewer with no session context looks for secrets, licence breaches, cost risks, and what a senior data engineer or architect would question.
6. **Fix or record.** Each finding is fixed or written down as an accepted risk.
7. **Quiz.** Owner answers aloud; vague answers are named.
