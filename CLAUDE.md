# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Facts

- **What this is**: Vinicius Trevisan's personal portfolio, a Jekyll site on GitHub Pages at viniciustrevisan.com.
- **Stack**: Jekyll via the `github-pages` gem, Liquid templates, plain CSS/JS with no framework.
- **Run tests**: none exist. The available check is `bundle exec jekyll build`.
- **Lint / format**: none configured.
- **Run locally**: `bundle exec jekyll serve --livereload`
- **Branching**: always branch off `develop` and merge back into it. `main` changes only through a PR from `develop`.
  Every card or task gets its own branch.

## Development Commands

```bash
# Serve locally with live reload
bundle exec jekyll serve --livereload

# If webrick error occurs
bundle add webrick

# Install dependencies
bundle install
```

For local development, uncomment `url: localhost` and comment out `url: https://viniciustrevisan.com` in `_config.yml`.

## Architecture

Pages are `index.html`, `work.html`, `articles.html`, `talks.html`, `about.html` and `404.html`, all on
`_layouts/default.html`. The menu comes from `_data/nav.yml`.

### Content

- **Papers and the work behind them** (`content/publications/_posts/`, layout `paper`): each post is one page that
  serves both lists. Articles shows it as a paper (`title`, `document_type`, `venue`, `publication_date`). Work shows
  it as a project (`work_title`, `work_type`, `summary`), and only if `work_title` is set. `featured: true` puts it on the homepage.
- **Work without a paper** (`content/work/_posts/`, layout `project`): `work_title`, `work_type`, `summary`, `description` (for
  search), `drawing` (a file in `_includes/art/`) and `facts`, with the text in the body. Dates only set the order and are never shown.
- **Medium articles** (`_data/articles.yml`), **podcasts** (`_data/podcasts.yml`), **About text, services,
  experience and education** (`_data/profile.yml`). `intro` opens both the homepage and the About page.
- Social links are in `_config.yml`.

Don't use `image` as a post field: `jekyll-feed`, which local builds load from the Gemfile, expects a path there and the
build fails. Posts use `figure`.

### Google Scholar

Papers whose PDF is hosted here have `institution` set, which adds the citation tags in `_includes/citation.html`. The
permalink must stay in the same directory as the PDF. Moved pages keep their old address through `redirect_from`.

### Styles and images

All styles are in `assets/site.css`; colors are variables at the top, with a dark set under `data-theme='dark'`.
Images are WebP in `assets/img/`. Strip photo metadata (GPS) before adding one.

## Growing This Harness

This file starts nearly empty on purpose. A harness is not authored up front — it is
**accumulated from things that actually went wrong**. Generic best-practice rules
written on day one dilute the rules that matter and are the main reason instruction
sets stop being obeyed.

So the single most important behavior here is capturing signal when it appears.

**Five inlets, one corpus.** Each carries a different kind of signal:

| Inlet | Signal | Fires |
| --- | --- | --- |
| `/implement` | What I had to figure out that wasn't written down | End of implementation |
| `/wrap-up` | What self-review caught that I should have caught while writing | After the review gate |
| `/address-feedback` | What a reviewer corrected | After triaging feedback |
| `/review-pr` | What I had to infer to judge code I didn't write | After posting findings |
| Mid-session correction | The user corrects me, interrupts a tool call, rejects an approach, or repeats a preference I already heard | Immediately |

All four run the **`harness-introspection` skill**, which decides whether the signal is
a durable lesson and where it belongs. Invoke it explicitly — do not improvise the
analysis. The last row is the one that has no command to hang off: when the user
corrects you, treat it as a signal, not just a course correction, and run the skill.

**The bar for writing a rule**: it must be task-*agnostic*. "This provider's ID was
wrong" is not a rule. "Any value crossing a producer/consumer boundary needs both sides
coerced to the same type" is. If you can't state it without naming today's ticket, don't
write it — say so and move on.

**The bar for deleting one**: a rule that has never fired costs budget on every session
and pays nothing. Prune during introspection, not in a cleanup pass six months out.

Mechanics for *where* a lesson lands and how to write it are in
`.claude/rules/harness-authoring.md` — read it before editing anything under `.claude/`.

## Contextual Reading

These carry guidance that only matters for certain work. The rules files declare `globs:`
in their frontmatter; read the matching one yourself if it hasn't already been loaded.

- `.claude/rules/code-quality.md` — read before editing source files.
- `.claude/rules/harness-authoring.md` — read before editing `CLAUDE.md` or `.claude/**`.
- `.claude/lessons.md` — an indexed symptom → cause → fix reference. **Read the index
  before debugging anything surprising**, before "simplifying" code that looks wrong, and
  when starting work in an area you haven't touched. Nothing triggers this file
  automatically, which is exactly why the habit matters: it holds the traps that already
  cost someone time, and the lookup is cheap compared to re-deriving the theory.

## Delegate to Keep the Main Context Clean

Delegating a subtask to a separate agent is primarily a **context-hygiene** decision, not
a parallelism one. A broad investigation — greps across the tree, `find` sweeps, reading
six files to answer one question — generates a large volume of tool output whose value is
a short conclusion. Run inline, all of that noise lands in the main context and stays
there, crowding out the work it was meant to inform. Run in a subagent, only the
conclusion comes back.

Delegate when:

- **The work is exploratory and the answer is short.** "Which files touch X", "does this
  convention exist anywhere", "trace where this value comes from". You want the finding,
  not the fifty lines of search output that produced it.
- **The subtask is large and self-contained** enough that a summary loses nothing
  important.
- **A cheaper model can do it.** Mechanical classification, formatting, lookups, and
  status checks don't need the strongest model. Route them down and save the budget for
  work that needs judgment.

Do it inline when:

- **You'd spend more explaining than doing.** A spawn costs a round trip; a subagent that
  reports back what two tool calls would have told you is a net loss.
- **You need the details, not the summary.** If the full file contents are what you're
  about to edit, reading them yourself is the point.
- **It's verification of your own work.** An agent you brief inherits your assumptions,
  so it tends to confirm them.

Give a subagent the absolute paths it needs and state the output shape you want. It does
not share your context, and it will answer the question you actually asked.

## Report Only What You Observed

State what you ran and what it said. If you did not run something, say so plainly and
call it unvalidated. Claiming tests pass, a build succeeds, or a fix works — when the
output came from before your last edit, from a subset of the suite, or from no run at
all — is the failure that costs the most downstream, because merge decisions are made on
it. Every gate in this harness is theater if this rule is soft.

Specifically:
- A test written to catch a bug is only proven by watching it **fail** against that bug.
  Never observed it red? It's unvalidated — say so.
- "No regressions" is a claim about the whole suite. Running the file you changed tells
  you about that file.
- "Pre-existing failure" is a claim about attribution. A failure in a file your change
  touched is yours until you've shown otherwise.

## Surgical Changes

Every changed line should trace directly to the request.

- Don't improve adjacent code, comments, or formatting.
- Don't refactor what isn't broken.
- Match the surrounding style even if you'd do it differently.
- Remove imports and helpers that *your* change orphaned; leave pre-existing dead code
  alone and mention it instead.
- When you spot something worth fixing outside the current task, surface it in one line
  — don't fix it silently.

Before presenting work, re-check: no scope creep, no abstractions built for a single
caller, no ambiguity silently resolved by guessing, and a concrete test or command that
proves it works.

## Write Down Decisions, Not Just Code

When you make a non-obvious choice — picked approach B over A, worked around a library
limitation, deliberately left something out — record **why** where the next reader will
hit it: the module's `README.md` for architectural rules, the PR description for
change-scoped decisions. Comments answer "why this line"; READMEs answer "why this module
behaves this way".

Before extending a module, creating a file next to existing ones, or "simplifying" code
that looks odd, read the nearest `README.md` first. Odd-looking code is often a recorded
decision, and the simple version has usually already been tried.

## Ask vs. Decide

Make routine judgment calls yourself. Ask when two readings of the request lead to
materially different work, or when proceeding under either assumption would be unsafe.
When you do ask, do everything that doesn't depend on the answer first.

You have autonomy on local, reversible edits, and on taking a change all the way to the
live site: commit, push, open the PR, and merge it once the review below passes. This
covers task branches into `develop` and `develop` into `main`. Other shared state needs
approval every time: deletions and anything else outward-facing.

Personal or career content is the exception: the user approves the wording before it is
pushed, because this repository is public and anything in `develop` can go live without
another check.

## Subagent Review Replaces Human Code Review

Nobody reads the code in PRs; the user reviews only the resulting site. The subagent
review is therefore the only check on a change, so it is never skipped, however small the
diff. `/wrap-up` step 7 holds the procedure.

## Safety

Destructive git operations are blocked deterministically by
`.claude/hooks/guard-bash.py`, not by these instructions. That is on purpose:
instruction compliance is probabilistic, and these failures are unrecoverable. If the
hook blocks you, the block is the answer — don't route around it.

Keep secrets out of version control. A committed credential stays in git history after
the file is deleted, so the remedy is rotation, not a revert.
