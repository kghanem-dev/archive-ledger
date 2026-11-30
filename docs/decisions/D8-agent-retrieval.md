# D8: Retrieval for the triage agent

- **Status:** decided
- **Raised:** 2026-11-29 (adversarial review of plan revision 1)
- **Decided:** 2026-11-29, by the owner's approval of plan revision 2

## Question
How does the agent find the public reports and changelog entries that explain a defect?

## Decision
Azure AI Search on the free tier holds the index. A local keyword search over the same
documents is built first and is the baseline the agent must beat (plan section 9).

## Why
The corpus is small (hundreds of issues and changelog entries), so the free tier's storage
limit is not a constraint. A paid tier would be the largest always-on cost in the project
for no measured gain. The baseline keeps the evaluation honest.

## Reopen if
The corpus outgrows the free tier, the free tier is withdrawn, or the baseline ties the
agent, in which case the agent is cut to drafting and the index may not be needed.
Free-tier limits are re-read from current documentation when Phase 5 starts.
