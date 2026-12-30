# Lessons

A searchable troubleshooting reference for this codebase: things that looked one way and
turned out to be another, symptoms whose cause is non-obvious, and traps that cost real
time once already.

**This is a reference manual, not a log.** It is organized by topic and keyed for lookup,
never appended to chronologically. The distinction is the whole reason the file works: a
dated feed of war stories is unsearchable and gets skimmed into background noise, while a
symptom-indexed reference gets consulted at the moment of the symptom and pays every time.

## When to read this

A file nobody opens is inert knowledge. Consult the index below:

- **Before debugging anything surprising** — an unexpected empty value, a test that fails
  only in CI, a number that doesn't match, a command that behaves differently than
  documented. Check here before forming a theory; the theory is expensive and the lookup
  is not.
- **Before "simplifying" code that looks wrong.** Odd code is often a recorded trap.
- **When a symptom doesn't match what the code appears to do.** That gap is exactly what
  this file catalogs.
- **When working in an area you haven't touched before**, scan the index for its topic.

## When to write here

Entries are added through the `harness-introspection` skill, which routes here when the
knowledge is **symptom-triggered lookup** rather than a prescriptive rule:

- It's "when you see X, the cause is usually Y" — you can't know to apply it until you hit
  the symptom, so a glob-loaded rule would fire at the wrong time.
- It doesn't map cleanly to a file pattern, so no rules file would reliably load it.
- It's a fact about how a specific tool, service, or dependency actually behaves, as
  opposed to how its docs say it behaves.

If the knowledge is instead "always do X when writing Y", it's a rule — put it in
`.claude/rules/` where it loads while the code is being written, not here.

## Rules for keeping this useful

1. **Consolidate on write.** Before adding an entry, search for one that already covers
   the area and extend it. Two entries about the same subsystem drift apart and then
   disagree.
2. **Update the index in the same edit.** An entry that isn't in the index doesn't exist —
   nobody scrolls a reference file.
3. **Title by symptom, not by cause.** The reader arrives holding the symptom; that's the
   only key they can search on. "Tests pass locally, fail in CI" beats "Timezone
   configuration".
4. **Provenance goes in a footnote**, not the heading. The date and PR are useful for
   deciding whether an entry is stale; they are not what anyone searches for.
5. **Delete entries that are no longer true.** A lesson describing a dependency version or
   a code path that no longer exists is worse than nothing — it sends the reader down a
   path that was already closed.

## Index

| Symptom or topic | Entry |
| --- | --- |
| _(empty — entries get added as they're earned)_ | |

## Entries

<!--
Format — copy this shape. Keep entries tight; the value is in being findable, not
comprehensive.

### <Symptom as the reader would experience it>

**Symptom** — what you observe.
**Cause** — what's actually happening.
**Fix** — what to do about it.
**Watch for** — where else this shape shows up, if anywhere.

<sub>Origin: YYYY-MM-DD, <PR or ticket reference></sub>
-->
