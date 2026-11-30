# D4: Keep raw zips?

- **Status:** open
- **Raised:** 2026-11-27 (plan section 9)
- **Decide by:** Phase 0 gate, with the measured size

## Question
Keep the downloaded zips in private storage after conversion to Delta?

## For
Audit trail. Re-verify without re-downloading.

## Against
Storage cost. They can be fetched again.

## Lean
Keep checksums always. Keep zips in the cool tier only if the measured size is small enough.

## Evidence needed
Total compressed bytes from the sizing script; cool-tier price per GB-month at decision time.

## Decision
None yet.
