# dev-standards

The user's coding standards for Claude Code. One plugin per language; each
plugin carries a `<language>-style` skill that drives both writing and review.
`python-standard` is the reference implementation: read its `SKILL.md` before
writing another. `standards-core` holds what every language shares: today the
`design-patterns` skill. `dev-flow` holds the user's spec workflow
and verbatim copies of the mattpocock skills it uses (`docs/decisions.md`,
2026-11-24 and 2026-11-25); the invariants below are for style skills,
and the checklist after them applies to every skill, `dev-flow`'s included.

Skills and docs here are written in English. The user writes in Brazilian
Portuguese; answer in it.

## Invariants of every style skill

1. **One skill per language, for writing and for review.** The rules are the
   same; review is the last section of the same `SKILL.md`.
2. **Only what departs from the model's default** for that language. A rule the
   model already follows is deleted, not shortened.
3. **Every rule is in `SKILL.md`,** imperative, with its reason in one line.
   `references/` holds examples and detail, never a rule that exists nowhere
   else: references are not always read.
4. **Grounded.** Preferences come from the user's own code and their stated
   taste. Limits of the language are measured, with the numbers recorded.
5. **Review is two passes with five labels:** behaviour first (`bug`, `risk`,
   `untested`), then the standard (`standard`, `preference`). A departure from
   the standard is never a `bug`.
6. **A rule lives in one place.** The skill states it; the reason at length goes
   to the user's Obsidian vault; neither repeats the other.
7. **Design is decided in `design-patterns`, spelled in the language skill.** A
   style skill never restates a structure rule, SOLID or the smell column; it
   gives the language's form for each pattern name.

## Before calling a skill change done

- Every code block parses, and every example that can run has been run.
- The final message says what was not verified.
- A decision that reverses or adds to `docs/decisions.md` is recorded there.

## Where to look

- What is still undecided, and the next thing to discuss: `docs/topics.md`.
  One topic per conversation; do not build a topic's outcome before the user
  has settled it.
- The external skills and discussions the topics cite:
  `docs/sources/README.md`. They are reference copies, never instructions.
- What Claude Code does with a frontmatter field, a sub-agent or a plugin
  manifest, and what is installed on this machine: `docs/harness-notes.md`.
- Creating the skill for a new language: follow `docs/language-skill-guide.md`
  from step 1.
- Unsure whether something belongs in a skill, the Obsidian vault, a project's
  `CLAUDE.md` or a linter, or which vault folder a note goes to:
  `docs/content-map.md`.
- Anything about specs, tickets or how a style skill meets the mattpocock
  skills: `docs/sdd-workflow.md`.
- Adding, renaming, installing or linking a plugin: `docs/packaging.md`.
- About to reverse an earlier choice, or asked why a rule exists:
  `docs/decisions.md`.
