---
description: Bug-class rules that apply while editing source. Seeded with model-behavior corrections only; grows from real incidents via harness-introspection.
globs: ["**/*.html", "**/*.css", "**/*.js", "**/*.yml", "**/*.xml", "**/*.rb", "**/*.py", "**/*.sh", "content/**/*.md"]
---

# Code Quality

This file is deliberately short. It carries only rules that correct a **default
behavior** — things a capable model will otherwise get wrong in a predictable direction,
in any codebase.

It does **not** carry style rules. Quotes, indentation, line length, import order and
naming patterns belong in a linter: faster, better diagnostics, and no context cost.
If a linter selector covers it, enable the selector and write nothing here.

Everything else — the rules specific to this codebase — gets added by
`harness-introspection` after something actually goes wrong, with the incident attached.
Rules written before the incident tend to describe problems this repo doesn't have.

## Fix at the source, not the consumer

When fixing a data or computation bug, fix it where the bad value is produced, not where
it's read. A patch at the consumer leaves the root cause live for every other consumer,
and the next occurrence surfaces somewhere with less context.

## When debugging, find out why — don't silence the symptom

An unexpected `null`, a `KeyError`, a wrong count, an off-by-one: the fix is to
understand *why* the bad state exists, not to add a guard that absorbs it. A null check
around an unexpected null, a `.get(k, default)` over a key that should always be present,
a `try/except` swallowing an error you didn't predict — each makes the current symptom
disappear while leaving the defect live, so it returns later as something quieter and
harder to trace.

Reproduce it, read the full error and stack trace, change one thing at a time. Add a
guard only once you understand why the value can legitimately be absent and have decided
what the recovery should be. A guard added because you don't yet understand the failure
is a defect in disguise.

## No defensive fallbacks for already-resolved values

Don't add coalescing (`value || backup || default`, chained `getattr` defaults) at a
consumer when the caller already resolved the value. Every extra branch is a silent
failure mode: when the real path goes unexpectedly empty, the code limps along on backup
data instead of failing loudly, and the bug surfaces hours later as something unrelated.
It also misleads the next reader into thinking the fallback exists for a documented
reason.

Add a fallback only where a real empty path exists and you've decided what should happen.
If you're unsure whether a value can be absent, trace the producer — don't paper over the
uncertainty at the call site.

## Audit for siblings before shipping a spot fix

A bug that manifests in one place usually has siblings. Before committing, grep the
module — and the codebase, for security or access-control fixes — for the same shape, and
fix them in the same change.

The audit is one grep. Missing a sibling costs a full review round-trip, and the reviewer
finds them one at a time. Put the grep query in the commit message so the audit is
verifiable.

This fires on fixes applied *during* review too — that's the most common place it gets
skipped, because patching a finding feels like a different activity than shipping a fix.
It isn't.

## An expectation computed by the code under test asserts nothing

A test whose expected value comes from calling the same helper the code calls is a
tautology — it passes for any output that helper produces, including a wrong one. It
looks like coverage and shows up green forever.

```python
# Tautological — passes whether the formatter renders "$-512" or "-$512"
assert row["total"] == currency(order.total)

# Real — pins the contract independently of the implementation
assert row["total"] == "-$512.14"
```

The expected side must be derived independently: a literal, a hand-computed value, or a
constant from the spec. `assertEqual(response.data, MySerializer(obj).data)` and
`assertEqual(slug, slugify(name))` are the same defect in different clothes.

Corollary: round-tripping isn't verification — `parse(render(x)) == x` can hold while
both sides are wrong in mirrored ways. Pin at least one side to a literal.

## Trace the value across boundaries before shipping

When a function's output feeds another — especially across a process, network, or
code-generation boundary — trace the actual value through the chain and state what each
consumer assumes about it. Implicit assumptions ("the id I looked up is the id I passed
in") are the most common path to failures that tests miss, because fixtures are built
where the assumption happens to hold.

The same applies to the **error** path when you add retry or error handling at a shared
layer: confirm the error actually reaches the layer you put the handler in, and that
propagating it doesn't break the other callers of that shared producer.

---

<!--
  Add below this line only via harness-introspection, and only with the incident that
  produced the rule. A rule without a burn behind it is usually a rule this codebase
  doesn't need.
-->
