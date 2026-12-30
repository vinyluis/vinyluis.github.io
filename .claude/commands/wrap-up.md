---
name: wrap-up
description: Finalize work — validate, self-review, introspect, then commit and push behind an explicit gate.
---

Finalize the current work. This is the gate that decides whether the change is fit to
land, so run the steps in order and let a failure stop it.

## 1. Scope check

`git status` and `git diff`. Confirm:

- The branch matches this work. If it's the default branch, stale, or for another task,
  stop and switch first.
- Every changed file is intentional. Worktree noise, build artifacts, and unrelated edits
  sweep in silently and get noticed by a reviewer instead of by you.
- Every changed line traces to the request. No scope creep, no abstractions built for a
  single caller, no ambiguity resolved by guessing.

## 2. Validate

Run the lint and test commands from `CLAUDE.md` § Project Facts. **Run them now** — output
from before your last edit doesn't count.

Report what you ran and what it said. A failure here stops the wrap-up; fix it and re-run
rather than noting it and continuing.

Run lint once, at this point — not repeatedly during implementation, where it reshapes
the work mid-flight for no benefit.

## 3. Self-review

Review your own diff as if someone else wrote it. Rank findings:

- **P0** — will break in production, or a security/access-control hole
- **P1** — a real bug or a missing case, but bounded
- **P2** — worth mentioning, not worth blocking

Trace the value across boundaries you touched, and check for siblings of any bug you
fixed. Fix P0/P1 before proceeding. If a fix is small, self-contained, and inside the
blast radius you already have open, do it now — a complete change beats a tidy diff plus
an IOU nobody scheduled.

## 4. Introspect

Invoke the **`harness-introspection`** skill with inlet `/wrap-up`.

The signal: **what did self-review catch that you should have caught while writing it?**
Name the blind spot as a pattern, not as the specific bug. If the review was clean, say so
and move on — a clean review is not a failure of this step.

Report its output before proposing any harness edit.

## 5. Commit — gate

Propose the commit message in the format from `CLAUDE.md` § Project Facts and **wait for
explicit approval**. Do not commit before it.

Stage files by name. Never `git add -A` or `git add .` — the hook blocks them, and the
reason is that bulk staging is how unrelated files get committed.

That approval covers pushing this commit to its own feature branch and opening the PR.
It does not cover: pushing to a protected branch, force-pushing, or pushing commits the
user hasn't seen (anything amended or added after approval). Those need fresh approval.

## 6. Push and open the PR

Push the branch. In the PR description include:

- **Summary** — what changed, in one paragraph
- **Testing** — what you actually ran, and what remains unvalidated
- **Decisions** — non-obvious choices and why, so review doesn't re-litigate them

If the target branch has moved substantially since you branched, merge it in first — CI
runs against your branch tip, not against the diff.
