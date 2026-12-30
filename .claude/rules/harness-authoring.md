---
description: How to author and place harness content — rules, skills, commands, hooks. Read before editing anything under .claude/ or CLAUDE.md.
globs: [".claude/**/*.md", ".claude/**/*.json", ".claude/hooks/*", "CLAUDE.md"]
---

# Harness Authoring

`harness-introspection` decides *whether* something is a durable lesson and *which
category* it belongs to. This file governs how to write it once that's settled.

## The Four Surfaces

| Surface | Loads | Cost | Use for |
| --- | --- | --- | --- |
| `CLAUDE.md` | Every session, every turn | Highest — competes with everything | Judgment calls that apply to all work |
| `.claude/rules/*.md` | When a matching file is touched | Zero until triggered | Domain- or filetype-specific guidance |
| `.claude/skills/*/SKILL.md` | On invocation | Zero until invoked | Workflows and bodies of expertise |
| `.claude/hooks/*` | Before/after tool calls | Zero context | Deterministic, absolute checks |

Default downward. Something belongs in `CLAUDE.md` only if it genuinely applies while
touching *any* file; otherwise it's a rule with globs. The always-loaded file should be
the shortest thing in the harness, not the longest.

## Rules

```markdown
---
description: One line — what this covers.
globs: ["**/*.py", "**/models.py"]
---

# Title

Content.
```

Guidelines:

- **Globs must cover every situation the rule claims to govern.** If `CLAUDE.md` says
  "this applies when doing X and Y" and points here, this file must load in both X and
  Y. A pointer that resolves to content the reader never sees is worse than no pointer —
  it asserts coverage that doesn't exist.
- **State the reason.** A rule with its rationale generalizes to cases it doesn't
  enumerate; a bare prohibition doesn't, and gets ignored once it's inconvenient.
- **One rule, one file, until a file gets unwieldy.** Prefer a few topic files over
  twenty fragments — selection cost is real.
- **Attach a worked example when you have one.** The concrete failure is the part that
  gets remembered. Keep it to a few lines and name what it cost.

## Skills

```markdown
---
name: skill-name
description: What it does. Use when <explicit trigger phrases>.
---

# Skill Name

Content.
```

- `name` must match the directory name exactly, and the file must be `SKILL.md`.
- The `description` is how the skill gets found. Include **what** it does and **when** to
  use it, with the phrases someone would actually say. A vague description means the
  skill never loads and the work happens ad hoc.
- Keep `SKILL.md` to the core contract. Push checklists, lookup tables, and long examples
  into `references/*.md` and read them on demand, so a simple invocation stays cheap.

### When to promote something to a skill

Watch for these; each is a signal that ad-hoc explanation has become a recurring cost:

- **You've explained the same domain three times.** Third repetition is the trigger.
- **A subdirectory has developed its own vocabulary and workflow** — a data pipeline, an
  auth layer, a billing module. Once "working on X" implies a set of conventions someone
  has to be told, that's a skill.
- **A command body is accumulating real workflow steps.** Logic inside a command is
  trapped there; logic in a skill is reusable by other commands, by subagents, and by
  direct invocation. Move it and leave the command as a caller.
- **A review keeps producing the same category of finding.** That's domain expertise
  nobody has written down yet.

Do *not* create a skill for something used once, or to hold a single rule — that's a
rules file. And don't build a large skill catalog *early*: when many skills have
overlapping descriptions, selection becomes ambiguous and the wrong one loads. A mature
harness should have a substantial catalog — it just has to be grown one earned skill at a
time rather than authored in a batch.

### When to add agents and orchestration

The same sequencing logic applies one level up. Subagents are worth their cost when a task
genuinely exceeds one context — a wide multi-file investigation whose tool noise should
stay out of the main window, or independent work streams that can run in parallel. They
are a net loss when a subagent reports back what you could have read yourself in two tool
calls: you pay the spawn and lose fidelity.

Add them when the evidence arrives: review findings clustering into recurring categories
that deserve their own lane (security, performance, migrations), or investigations that
repeatedly blow out the main context. Not before — an orchestration layer with nothing to
orchestrate is overhead that every future session pays for.

## Lessons vs. rules

`.claude/lessons.md` is a sibling to this directory, not a competitor. The discriminator
is **when the knowledge becomes actionable**:

- "Always do X when writing Y" → a rule. It must be in context while the code is written,
  which is what globs are for.
- "When you observe X, the cause is usually Y" → a lesson. Nothing can trigger it until
  the symptom appears, so it belongs in a reference the reader consults, indexed by
  symptom.

Putting a symptom-triggered lesson in a globbed rule file means it loads constantly and is
never relevant at the moment it loads. Putting a prescriptive rule in the lessons file
means it's only found by someone already debugging the thing it would have prevented.

## Commands

```markdown
---
name: command-name
description: One line.
---

Body. `{{arg1}}` interpolates the first argument.
```

**Commands are thin callers; skills hold the logic.** A command should read as: gather
context → invoke the skills that do the work → gate with the user → hand off. When a
command body starts containing the actual expertise, that expertise belongs in a skill.

Put explicit user checkpoints between phases that are hard to reverse — after planning
before implementing, after implementing before committing or pushing. A checkpoint means
presenting what happened, what's next, and asking; not a silent pause.

## Hooks

Reserve for checks that are **absolute** and **mechanically decidable**. A hook that
tries to enforce judgment ("block bad architecture") will produce false positives, and a
guard that fires wrongly gets disabled — taking the real protections with it.

Before adding one, confirm you can write a check that has no false positives on
legitimate work. If you can't, it's a rule.

When moving an existing instruction to a hook, **verify the hook catches the cases before
deleting the instruction**. Otherwise you ship a window where neither enforces it.

## Sizing

- `CLAUDE.md`: aim under ~150 lines. Growth here should be rare and argued for.
- Rules: a few hundred lines is fine — they're free until triggered.
- If two files say nearly the same thing, merge them. Duplicated guidance drifts, and
  then the two copies disagree and nobody knows which is current.

## Editing Is Not a Local Change

A change here changes how every future session behaves. It does not fall under
implementation autonomy — propose, get agreement, then write.
