---
name: implement
description: Take a ticket or task description through to working, verified code — with a phase gate before implementation and an introspection pass after.
---

Implement: `{{arg1}}`

## 1. Context

Read the task. Then read the nearest `README.md` to the code you'll touch — odd-looking
code is often a recorded decision, and the obvious simplification has usually been tried
already. Scan the index in `.claude/lessons.md` for the area you're about to work in.

If the task references behavior in code you're not changing ("the endpoint already
supports X", "field Y is unused"), **verify that claim against the code** before building
on it. Tickets go stale as the surfaces they describe move on, and following a stale
premise ships a regression that every test agrees with. If the code contradicts the
ticket, stop and surface the discrepancy with the evidence — that divergence is the
user's to resolve, not yours.

## 2. State the process — gate

In 3-4 sentences: who triggers this, what input it takes, what output it produces, who
consumes the output, and where it lands. If you can't state it, stop and ask.

Then state the **verifiable goal**. Vague tasks become concrete ones here:
- "Add validation" → "tests for these invalid inputs fail, then pass"
- "Fix the bug" → "this test reproduces it, then passes"
- "Refactor X" → "the same tests pass before and after"

**Present both and wait for agreement before writing code.** This gate is cheap; building
the wrong thing is not.

## 3. Implement

Follow `.claude/rules/code-quality.md` — read it now if it isn't already in context — and
the scope discipline in `CLAUDE.md`. Every changed line should trace to the task.

Prefer the fix that makes the failure class unrepresentable over the one that makes this
instance correct — a required parameter beats remembering to pass one, validation inside
the shared helper beats validation at each call site.

## 4. Verify

Run the real commands from `CLAUDE.md` § Project Facts. Report what you ran and what it
said.

If you wrote a test to catch a specific bug, confirm you saw it **fail** against the
unfixed code. If you didn't, say the test is unvalidated. Don't round "probably fine" up
to "verified".

## 5. Introspect

Invoke the **`harness-introspection`** skill with inlet `/implement`.

The signal it's looking for: **what did you have to figure out that wasn't written down?**
A convention you inferred from surrounding code, a gotcha you hit, a wiring detail that
cost you a detour, a place where the repo's docs said one thing and the code did another.

Report its output before proposing any harness edit. Most runs will correctly produce
nothing.

## 6. Hand off

Summarize what changed and what's verified vs. unvalidated. Then stop — `/wrap-up` owns
review, commit, and push. Do not commit here.
