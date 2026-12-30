---
name: wrap-up
description: Finalize work — validate, self-review, introspect, commit, open a PR, then merge into develop once a subagent review passes.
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
from before your last edit doesn't count. `jekyll build` exits 0 even when a post's front
matter is broken, so treat any `Error:` line in its output as a failure.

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

## 5. Commit

Commit on the task's own branch. No approval is needed.

Stage files by name. Never `git add -A` or `git add .` — the hook blocks them, and the
reason is that bulk staging is how unrelated files get committed.

Pushing directly to `develop` or `main`, and force-pushing, still need explicit approval.

## 6. Push and open the PR

If the change contains personal or career wording, get the user's approval of it before
pushing. Then push the branch and open the PR into `develop`. In the PR description include:

- **Summary** — what changed, in one paragraph
- **Testing** — what you actually ran, and what remains unvalidated
- **Decisions** — non-obvious choices and why, so review doesn't re-litigate them

If the target branch has moved substantially since you branched, merge it in first — CI
runs against your branch tip, not against the diff.

## 7. Subagent review, then merge

Start a fresh subagent (not a fork, which would inherit your reasoning) and have it follow
`.claude/commands/review-pr.md` on the PR. Give it the PR number and the repo path, not
your view of the change. It reports; it does not edit or merge.

- **P0 or P1 found**: verify it, fix it or reject it with reasoning on the PR, re-run step
  2, push, and have the new commits reviewed too.
- **No blocking findings, and the PR's checks (if any) pass**: merge into `develop`, using
  `--match-head-commit` with the reviewed commit so nothing unreviewed gets in.
- **You and the reviewer still disagree on a blocking finding**: ask the user.

A PR from `develop` into `main` publishes the live site. Review and merge it the same way,
but never with `--delete-branch`, which would delete `develop`.

`main` is locked on GitHub so that only the owner can merge into it, and `gh` runs as the
owner. Add `--admin` to `gh pr merge` for this PR once its review has passed; the owner
approved that. The override skips every requirement, not only the lock, so first confirm
that nothing else is blocking: `gh pr checks` shows no failing or pending check, and
`gh pr view --json mergeable` says `MERGEABLE`. Otherwise stop and fix it. Leave the lock on.

Wait until the GitHub Pages build for the merge commit is `built` (until then the old site
keeps loading), then check that the changed pages show the new content. If the build fails,
report it. Afterwards, tell the user what changed on the site, since that is what they review.
