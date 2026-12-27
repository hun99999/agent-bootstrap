---
name: hun-engineering-loop
description: Choose checks for multi-step engineering work, ambiguous failures or handoffs across owners. Skip this skill for routine edits and single-check requests.
---

# Engineering loop for Hun

## Result

Turn a rough, abstract, or negative instruction into the smallest concrete outcome. Use current target evidence and name one observation that would disprove success.

## Route

- **Unclear failure** — capture a reproducer or a narrow trace. Test the competing cause most likely to change the fix.
- **Implementation** — follow the change across its boundary. Check the original case and the most relevant regression path. For UI, apply Hun's design contract and exercise the rendered interaction.
- **Handoff** — the executor returns the target, revision or working state, checks, actual results and gaps. The lead checks integration. A solo owner handles both steps locally.
- **Verification** — use the lowest-cost direct evidence. Reuse results while inputs match. Review once in a fresh minimal context only when decision-relevant.

## Stop

On resume, continue only unresolved work. Fix in-scope failures and recheck. Report what passed, what remains uncertain and any blocker. Keep the original approval boundaries.
