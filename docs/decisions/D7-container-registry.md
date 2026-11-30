# D7: Container registry

- **Status:** open
- **Raised:** 2026-11-29 (`docs/deployment.md` section 9)
- **Decide by:** Phase 0 gate. The owner must approve the charge under the spending rule.

## Question
Where do the `api` and `downloader` images live?

## Options
1. **GitHub Container Registry.** Free for public images. Container Apps pulls a public
   image with no credential. Nothing to pay, nothing Azure-specific to show.
2. **Azure Container Registry, Basic.** A fixed charge, about US$5 a month at the price
   read on 2026-11-29 (re-read before creating it). Container Apps pulls by managed
   identity, which is the pattern a Microsoft architect expects to see.

## Lean
Azure Container Registry, if the owner accepts the charge. It is the only always-on cost
besides storage and logs, and it runs from Phase 2 until teardown.

## Evidence needed
Current Basic price from the Azure pricing page; the number of months Phases 2–6 will take.

## Decision
None yet.
