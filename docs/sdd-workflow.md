# Minimal spec-driven workflow

> **Being replaced.** The user's own flow (`dev-flow`) is decided in
> `decisions.md`, 2026-11-24 to 2026-12-02; its `flow-spec`, `flow-tickets`,
> `flow-implement` and `flow-check` are written, `flow-consolidate` is not,
> and `setup-matt-pocock-skills` is gone. The flow uses no
> `CODING_STANDARDS.md`: style skills reach `flow-check` through the
> knowledge list. This file describes the
> mattpocock flow, and is rewritten when `dev-flow` is complete.

How a style skill fits the spec → implement → review flow of the
`mattpocock-skills` plugin. Checked against version 1.3.1 of that plugin; if a
step below stops matching, re-read the named skill.

## The flow

| Step | Skill | Produces |
|---|---|---|
| Once per project | `/setup-matt-pocock-skills` | Issue tracker choice, `GLOSSARY.md`, `docs/adr/`, an `## Agent skills` block in `CLAUDE.md` |
| Once per project | (by hand) | `CODING_STANDARDS.md` naming the style skill |
| 1. Sharpen the idea | `/grill-me`, or `/grill-with-docs` to record ADRs and glossary terms on the way | Decisions, in the conversation |
| 2. Write the spec | `/to-spec` | A spec with Problem Statement, Solution, User Stories, Implementation Decisions, Testing Decisions, Out of Scope |
| 3. Split, for larger work | `/to-tickets` | Tracer-bullet tickets with their blocking edges |
| 4. Build | `/implement` | Code, written test-first through `tdd`; it calls `code-review` at the end |
| 5. Review | `code-review` | Two separate reports: Standards and Spec |
| 6. Open the PR | `pr` | The PR body |

The minimal version is steps 1, 2, 4 and 5. A change too small for a spec skips
the flow: write it with the style skill and review it with the skill's own
review section.

## Where the style skill enters

**While building (step 4).** The style skill loads whenever code in its
language is written, so `implement` and `tdd` produce code in the standard. The
spec decides what is built; the style skill decides how it is written. The
spec's Implementation Decisions name modules and seams, and the skill's layout
rules say where those modules go.

**In review (step 5).** `code-review` runs two sub-agents. The Standards one
receives only the standards files found in the repository, and
`CODING_STANDARDS.md` is always on that list when it exists. A skill installed
in `~/.claude` is not a repository file, so without that file the Standards
axis reviews against its built-in smell list alone. Each project therefore
carries:

```markdown
# Coding standards

This repository follows the `python-style` skill. Load it with the Skill tool
and apply its sections 1 to 12; its "When reviewing code" section defines the
labels to use. For a change that adds or splits a module, load
`design-patterns` as well.

Where this file and the skill disagree, this file wins.

## Local exceptions

- (none yet)
```

Whether the Standards sub-agent actually loads the skill from that instruction
has not been tested end to end. If it does not, paste the skill's rules into
`CODING_STANDARDS.md` for that project and record it in `docs/decisions.md`.

**Where the two disagree.** The built-in smell list of `code-review` answers
Repeated Switches with "replace with polymorphism". The style skills answer it
with a dispatch table or `match`. `code-review` states that a documented repo
standard overrides its baseline, so `CODING_STANDARDS.md` settles it in favour
of the style skill.

## Two kinds of review

| Situation | Use | Checks |
|---|---|---|
| Work that has a spec | `code-review` from mattpocock | Spec fidelity, and standards through `CODING_STANDARDS.md` |
| A file, a snippet, or work with no spec | The style skill's "When reviewing code" | Behaviour first (`bug`, `risk`, `untested`), then the standard |

The first answers "did we build what was asked, in our style". The second
answers "is this code correct and in our style", and is the only one that
traces behaviour without a spec to compare against.
