---
name: harness-introspection
description: Convert a signal from real work — a discovery gap, a self-review finding, a reviewer correction, or a mid-session user correction — into a durable harness rule, or correctly decide it isn't one. Use at the end of /implement, /wrap-up, and /address-feedback, and immediately whenever the user corrects you, interrupts a tool call, rejects an approach, or repeats a preference you already heard.
---

# Harness Introspection

The harness improves only if what goes wrong becomes a rule. This skill is the single
contract for that conversion, shared by every workflow that produces signal, so the
analysis is the same regardless of which inlet fired.

**It is deliberately biased toward writing nothing.** Most signal is task-specific and
belongs nowhere. A harness that absorbs every observation stops being obeyed — the rules
that matter get lost among rules that fire once. Rejecting a candidate is a successful
run of this skill, not a failed one.

## Inputs

Whoever invokes this skill states which inlet fired and what the raw signal was:

| Inlet | Raw signal |
| --- | --- |
| `/implement` | Something you had to discover — a convention, a gotcha, a non-obvious wiring — that was not written down anywhere |
| `/wrap-up` | A finding self-review caught that you should have caught while writing |
| `/address-feedback` | A correction a human reviewer made |
| `/review-pr` | Something you had to infer to judge code you didn't write, or a finding you drafted and withdrew |
| Mid-session correction | The user corrected you, interrupted a tool call, rejected an approach, or repeated a preference you'd already been given |

If nothing surfaced, say so in one line and stop. Do not manufacture a lesson to have
something to report.

## The Three Questions

Run these in order, in the open, before proposing anything.

### 1. Why did this happen? Name the pattern, not the instance.

The useful output is a reusable diagnosis. "Trusted an upstream validation that didn't
exist", "spot-fixed one call site without grepping for siblings", "inferred a runtime
value from reading code instead of executing it", "matched the shape of the symptom
instead of the intent of the request" — those generalize. "Forgot to check the config
file" does not.

If you can only describe what happened and not what *class* of thing happened, that is
usually the tell that there is no rule here. Stop at question 1 and say so.

### 2. Is the signal actually correct?

Push back on it. This step exists because the other two are biased toward accepting.

- A reviewer is a peer, not an oracle. Automated review lanes produce false positives.
- A "defense in depth" suggestion is wrong when the design already makes the failure
  structurally impossible — adding the guard makes the impossible case look live.
- A demand for test coverage of behavior already proven end-to-end is noise.
- A user correction sometimes reflects a change of mind, not a standing preference.
  A standing preference is what earns a rule; a one-time redirection does not.

"Rejected, with reasoning" is a legitimate outcome. Record the reasoning — the rejection
is often more useful to the next reader than the rule would have been.

### 3. What rule would prevent the whole class next time?

Write the candidate as one sentence. Then apply the bar:

- **Task-agnostic?** If stating it requires naming today's ticket, file, or vendor, it
  is not a rule. Discard.
- **Already covered?** Grep the existing corpus. If a rule covers it and was not
  followed, the problem is placement or phrasing, not absence — fix the existing rule
  instead of adding a second one that says the same thing differently.
- **Does it state its reason?** A rule that explains *why* generalizes to cases it
  doesn't enumerate. A bare prohibition doesn't, and reads as noise on the tenth
  encounter. Include the rationale in the rule itself, not just in the commit.
- **Would a competent engineer disagree?** If it's contested, it's a decision to record,
  not a rule to enforce.

## Routing

A candidate that clears the bar still has to land in the right place. Take the first row
that fits:

| The check is… | Goes to | Why |
| --- | --- | --- |
| An absolute, mechanically detectable, catastrophic action | `.claude/hooks/guard-bash.py` | Deterministic beats probabilistic; it can't be reasoned around |
| Code style, formatting, import order, naming patterns | Linter config | Faster, better diagnostics, zero context cost |
| Domain-specific and only relevant to certain files | `.claude/rules/<name>.md` with globs | Enters context only when relevant |
| Symptom-triggered — "when you see X, the cause is usually Y" | `.claude/lessons.md` (index it) | You can't know to apply it until you hit the symptom, so a glob would fire at the wrong moment |
| A whole workflow or body of expertise, reusable across commands | `.claude/skills/<name>/SKILL.md` | Loads on demand; callable by commands and subagents |
| A judgment call that applies to all work, all the time | `CLAUDE.md` | The only category that genuinely needs always-loaded budget — keep it scarce |
| A one-off fact about this change | The PR description or a code comment | Not a rule |
| Anything else | Nowhere | The default and most common outcome |

The discriminator between a rule and a lesson is **when the knowledge is actionable**. If
it's "always do X while writing Y", it's a rule — it must load while the code is being
written. If it's "when you observe X, the cause is usually Y", it's a lesson — nothing can
trigger it until the symptom appears, so it belongs in a reference the reader consults.

Three routing traps:

- **Restating a linter rule as prose** spends compliance budget on something already
  enforced. If a linter selector covers it, enable the selector and write nothing.
- **Adding to `CLAUDE.md` "just in case"** is how always-loaded budget dies. Every line
  there competes with every other line, on every turn, in every session.
- **Adding to `.claude/lessons.md` without updating its index**, or appending a new entry
  where an existing one should have been extended. An unindexed entry is invisible, and
  that is how a reference degrades back into a log.

## Output

Report the introspection **before** applying anything, so the diagnosis can be argued
with and the proposed rule can be rejected:

```
## Introspection — <inlet>

**Signal**: <what happened, one line>
**Pattern**: <the reusable diagnosis, or "instance-specific — no rule">
**Signal correct?**: <accepted / rejected + reasoning>
**Proposed rule**: <one sentence, or "none — <why>">
**Lands in**: <file path, or "nowhere">
```

Then ask before writing. Editing the harness is editing how every future session
behaves; it is not a local, reversible edit and does not fall under implementation
autonomy.

When a rule is approved, `.claude/rules/harness-authoring.md` governs how to write and
place it.

## Pruning

Introspection is also the moment to remove. While you are in the corpus, if you pass a
rule that:

- has never fired in your experience of this repo, or
- says the same thing as a rule you're about to add, or
- describes a contract the code no longer has,

flag it for deletion in the same report. Rules accumulate silently and are only ever
noticed by the person adding the next one — that person is you, right now.

## Anti-Patterns

- **Manufacturing a lesson** because the skill ran and produced nothing. Nothing is the
  expected result most of the time.
- **Recording the instance instead of the class** — a rule naming a specific ticket,
  vendor, or file is a diary entry.
- **Accepting review findings uncritically.** Question 2 is not a formality.
- **Writing the rule silently.** Propose, then ask. Always.
- **Adding without pruning.** The corpus only shrinks if someone shrinks it.
