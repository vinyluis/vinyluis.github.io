---
name: review-pr
description: Review someone else's pull request — independent read, severity-ranked findings posted inline, and an introspection pass on what the review taught you about this codebase.
---

Review: `{{arg1}}`

This is review of code **you did not write**. That changes the job in both directions:
you have no authorship bias, and you have none of the author's context. The value of the
review comes from that independence, so protect it — run this in a fresh session rather
than one that already holds the implementation reasoning, and where possible on a
different model than the one that wrote the code. A reviewer carrying the author's
context tends to reconstruct the author's reasoning and agree with it.

## 1. Read the diff before the description

Fetch the PR and read the **diff first**, forming your own read of what the code does.
Only then read the description, the linked ticket, and the discussion.

The order matters. Reading the intent first anchors you: you start looking for
confirmation that the code does what it says, which is exactly the frame in which a
mismatch between stated intent and actual behavior becomes invisible. Read it cold, then
reconcile.

## 2. Establish context

- Read the nearest `README.md` to the changed code. Odd-looking code is often a recorded
  decision, and "this should be simpler" is the most common false finding.
- Read the PR's decisions section if it has one. A choice the author already explained and
  justified is not a finding — re-litigating settled decisions is the fastest way for a
  review to be discounted wholesale.
- Note what the change is *supposed* to do, so you can flag scope creep: changed lines
  that trace to nothing in the stated intent.

## 3. Review

Work through these deliberately rather than reading top to bottom:

- **Correctness and security** — what input breaks this? Auth and access-control paths,
  anything that trusts a value it didn't validate, anything crossing a process or network
  boundary. Trace values across those boundaries rather than assuming the shapes match.
- **Sibling instances** — if the PR fixes a bug in one place, grep for the same shape
  elsewhere. A spot fix that left siblings live is a real finding and a common one.
- **Tests** — do they pin the contract, or do they compute the expected value from the
  code under test? The second kind passes for any output, including a wrong one. Is there
  a test that would have failed before this change?
- **Conventions** — does this match how the codebase already does this? Read a neighbor
  before flagging.
- **Simplification** — is there a smaller shape? Be careful here: this is where confident
  wrong findings cluster, because the reason for the complexity is usually context you
  lack. If you can't name what the complexity is paying for, ask rather than assert.
- **Scope** — changed lines that don't trace to the stated intent.

## 4. Verify before filing

**A finding that makes a claim about runtime behavior or data must be executed, not
inferred.** Run the code, run the query, run the test. Reading the code and reasoning
about what it must do produces findings that are confidently wrong, and a reviewer who
files two of those stops being read carefully on the third.

If you can't verify it, file it as a question rather than a defect. "Does this handle the
empty case — I couldn't tell from reading" is useful. "This breaks on the empty case" when
you didn't check is not.

## 5. Rank and post

- **P0** — will break in production, or a security/access-control hole. Blocking.
- **P1** — a real bug or missing case, bounded. Blocking.
- **P2** — worth mentioning, not worth blocking.
- **Question** — you need an answer, not a change. Non-blocking, and say so.

Post **one inline comment per finding**, on the file and line, severity-prefixed. Inline
comments thread against the code and survive follow-up pushes; a single summary block
forces the author to map every point back to a location by hand. A short summary
*after* the inline comments is fine as a complement.

Then state the verdict plainly: approve, or blocking findings outstanding.

## 6. Introspect

Invoke the **`harness-introspection`** skill with inlet `/review-pr`.

This inlet carries signal the others can't, because you were reading code you didn't write
with context you didn't have. Two questions:

- **What did I have to infer to judge this code?** A convention, an invariant, a domain
  meaning that isn't written anywhere. If you had to reconstruct it from neighbors, the
  next reader will too — that's a candidate rule or a README gap.
- **What did I nearly get wrong?** A finding you drafted and then withdrew after reading
  more is a signal about where this codebase is easy to misread. That's often more useful
  than the findings you kept.

Also worth noting: if you're reviewing PRs from the same author or area repeatedly and the
same category of finding keeps appearing, that's a pattern the harness should carry rather
than something a reviewer re-finds every time.

Report the skill's output before proposing any harness edit.
