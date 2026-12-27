---
name: hun-engineering-loop
description: Verify multi-step changes, isolate unclear failures or check handoffs. Skip routine edits and single checks.
---

# Hun Engineering Loop

## Result

Turn a rough, abstract, or negative instruction into the smallest concrete outcome. Check current target evidence. Choose the lowest-cost direct evidence that could disprove each claim.

## Route

- **Debug** — Reproduce or trace the failure. Compare a nearby passing case. Test one prediction separating plausible causes.
- **Change** — Fix within scope. Replay the original case and a likely regression. Exercise affected UI as rendered.
- **Verify** — Confirm which checks ran against which target. Empty runs and skips leave gaps. Reuse matching results. [Resolve uncertain evidence](references/evidence.md).
- **Handoff** — Respect read-only limits. Astra returns state, checks, results and gaps to Neon. Neon verifies integration. Solo owners do both.

## Stop

Resume only unresolved work. Retry with a changed hypothesis, input or method. Review once in fresh minimal context if decisive. Report proof, gaps and decisions needed.
