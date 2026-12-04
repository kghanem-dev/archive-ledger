# archive-ledger

**Status: Phase 0. Nothing works yet.** This repository currently holds a plan, decision
records and one empty script. This page will say plainly when that changes.

## What it is meant to become

People who backtest on a crypto exchange's free public market-data archive assume the
files are complete. Public reports show they are not, and nobody publishes where the
archive breaks at row level. The goal is:

1. a public, versioned **integrity ledger** for that archive,
2. a **local checker** you point at your own downloaded files,
3. a small **API** that answers "is this symbol and date range safe to use?"

It is also a learning project: the owner is learning data engineering by building it, with
AI assistance. Which files were written by the owner and which by AI is recorded in
[`docs/modes.md`](docs/modes.md), and AI-written commits carry a co-author trailer.

## Where to read

- [`docs/plan.md`](docs/plan.md): the build plan
- [`docs/decisions/`](docs/decisions/README.md): what was decided, and why
- [`docs/discovery.md`](docs/discovery.md): the public defect reports behind the idea (draft)

## Licence

- Code and documents: [Apache-2.0](LICENSE).
- The published ledger in [`ledger/`](ledger/README.md): CC BY-NC-SA 4.0, because it is
  derived from data under that licence. The code may be used commercially; the ledger
  may not.

This project is not affiliated with or endorsed by any exchange. It does not host or
redistribute market data.
