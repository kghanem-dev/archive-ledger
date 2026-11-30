# D6: SQL dialect strategy

- **Status:** decided
- **Raised:** 2026-11-29 (adversarial review of plan revision 1)
- **Decided:** 2026-11-29, by the owner's approval of plan revision 2

## Question
The rules must run on DuckDB (laptop, CI, the API) and on Spark (Databricks, at scale).
The two SQL dialects differ. Write every rule twice, write once and translate, or pick
one engine as the reference?

## Options considered
1. Every rule in both dialects by hand. Twice the code and twice the tests.
2. One source, machine-translated (for example with a SQL transpiler). Less typing, but
   the owner would not learn where the dialects differ, and translated window functions
   and decimal arithmetic need checking anyway.
3. DuckDB is canonical. Only the rules that need scale are hand-ported to Spark, and each
   port has a test that it agrees with the DuckDB original on the same fixture.

## Decision
Option 3. DuckDB is the reference engine for every rule. R3, R6, R9 and R10 are ported to
Spark by hand. A ported rule that disagrees with its original fails CI (`test-spark`).

## Evidence it rested on
Only rules that read every row of every file need a cluster; the others read the listing,
the manifest or one file at a time. No measurement yet.

## Reopen if
Phase 3 measurement shows another rule needs Spark, or that none do (plan risk 3). The
owner explains this decision aloud at the Phase 1 gate; if they cannot, it is reopened.
