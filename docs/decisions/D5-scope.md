# D5: Scope — every symbol or top N by volume?

- **Status:** open
- **Raised:** 2026-11-27 (plan section 9)
- **Decide by:** Phase 0 gate. No Azure resource is created before this is decided.

## Question
Run the ledger over every symbol in the archive, or the top N by volume?

## For every symbol
The bigger number, and it catches the 134-pair class of gaps, which live in the long tail.

## Against
Cost and time.

## Lean
Decide with real sizes.

## Evidence needed
Output of the sizing script: bytes and file counts by market, data type and symbol.
The current guess (2–6 TB uncompressed) is from memory and is not evidence.

## Decision
None yet.
