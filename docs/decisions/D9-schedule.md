# D9: Pipeline schedule

- **Status:** decided
- **Raised:** 2026-11-29 (adversarial review of plan revision 1)
- **Decided:** 2026-11-29, by the owner's approval of plan revision 2

## Question
How often does the pipeline run, and what starts it?

## Decision
Monthly, as a Databricks Workflow, a few days after the month's files land. It starts the
downloader first and runs rules only if the download reports success. Not nightly, and not
GitHub cron.

## Why
Monthly files are the unit the ledger reconciles against, and they land in the first days
of the next month. A nightly run would cost about thirty times as much to re-check files
that have not changed. The manifest diff (R0) catches replaced files on each run.

## What makes a monthly schedule safe
A stale ledger that looks current is plan risk 6. Every release carries a "covers through"
date, an alert fires when the ledger is older than its window, and the client warns.

## Reopen if
Users ask for daily coverage, or replaced files turn out to be common enough that a month
is too long to wait.
