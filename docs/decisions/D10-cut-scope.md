# D10: Drop R12–R13 and COIN-M futures

- **Status:** decided
- **Raised:** 2026-11-29 (adversarial review of plan revision 1)
- **Decided:** 2026-11-29, by the owner's approval of plan revision 2

## Question
Revision 1 listed rules R12 and R13 and the COIN-M futures market. Keep them in v1?

## Decision
Drop all three from v1. Rules stop at R11. Markets are spot and USD-M futures.

## Why
None of the three is tied to a public report we can reproduce or to a skill the owner set
out to learn, and the honest estimate had already grown from 109 to about 200 hours.

## Cost of the cut
Defects that only those rules or that market would show are not in the ledger. The README
states the coverage plainly.

## Reopen if
A user asks for COIN-M, or a public report describes a defect only R12 or R13 would catch.
The original definitions are in `docs/archive/plan-2026-11-27.md`.
