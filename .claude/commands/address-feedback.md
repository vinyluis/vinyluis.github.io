---
name: address-feedback
description: Triage reviewer feedback on a PR, act on it, reply per thread, and feed the systemic gaps back into the harness.
---

Address review feedback on: `{{arg1}}`

Reviewer feedback is the highest-signal inlet the harness has — it's the only one where
someone else found something you missed. Treat the fixes as the near-term work and the
introspection as the durable one.

## 1. Collect

Gather every open comment. Read the diff alongside them — a comment is about code, and
judging it from the comment text alone produces confident misreadings.

## 2. Triage — gate

Classify each into one of three, and present the list before acting:

- **Apply** — correct, fix it
- **Discuss** — you disagree, or it needs a decision you can't make
- **Reject** — incorrect, with reasoning

**Rejecting is legitimate and expected.** A reviewer is a peer, not an oracle. Findings
that suggest guarding a case the design already makes impossible, or demanding tests for
behavior already proven end-to-end, are noise — say so with the reasoning rather than
absorbing them to be agreeable.

Before applying anything that rests on a claim about runtime behavior or data, **verify
the claim by executing it**, not by reading code and inferring. A fix built on a false
premise sends the next reviewer down the same wrong path.

When the feedback came from a person, wait for agreement on the triage before making
changes. Findings from the `/wrap-up` subagent review are yours to resolve.

## 3. Apply

Fix the **Apply** items. Two things reliably go wrong here:

- **The fix is too shallow.** A review names a symptom, and the cheapest response
  neutralizes exactly that symptom — leaving the class alive one caller away, which
  produces the next round's findings. Prefer the shape where the failure can't recur.
- **The sibling grep gets skipped.** Fixes applied mid-review feel like "addressing
  feedback" rather than "shipping a fix", so the audit for the same shape elsewhere gets
  dropped. It's the same situation. Run the grep.

## 4. Reply

Reply on each thread: what you did, or why you didn't. Reply on the thread rather than in
one summary comment — threads stay attached to the code and survive follow-up pushes.

## 5. Introspect

Invoke the **`harness-introspection`** skill with inlet `/address-feedback`.

The signal: **what did the reviewer have to correct?** This inlet has the strongest claim on
producing a real rule, because the miss was caught by someone with context you didn't
have. Ask why it wasn't caught during implementation *or* self-review — a finding that
got past both is pointing at a gap in the harness, not just at one change.

Report its output before proposing any harness edit.

## 6. Re-run the gate

Return to `/wrap-up` from step 2 (validate) — the fixes are new code and haven't been
validated or reviewed. Don't push straight from here.
