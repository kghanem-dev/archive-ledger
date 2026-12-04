# D11: Licences

- **Status:** decided
- **Raised:** 2026-11-29 (kickoff)
- **Decided:** 2026-12-04, by the owner

## Question
Which licence for the code, and which for the published ledger?

## Decision
- **Code and documents:** Apache License 2.0 (`LICENSE` at the repository root).
- **`ledger/`:** CC BY-NC-SA 4.0 (`ledger/README.md`).

## Why
Apache-2.0 over MIT: the same freedoms plus an explicit patent grant, and it is the common
choice for data tooling. The ledger cannot be Apache-2.0: the source archive's terms put
derived data under CC BY-NC-SA 4.0 (plan section 3), which requires non-commercial,
share-alike reuse with attribution.

## Consequence to state in the README
The code may be used commercially. The ledger may not. A commercial user can run the
checker on their own files, but cannot build a paid product on the published ledger.

## Reopen if
The source terms change (the owner re-reads them before each public release).
