# dev-standards

[Português](README.pt-BR.md)

Personal coding standards and a spec workflow for Claude Code, packaged as a
local plugin marketplace.

| Plugin | What it holds |
|---|---|
| `standards-core` | What every language shares: the `design-patterns` skill |
| `python-standard` | The `python-style` skill, for writing and reviewing Python |
| `dev-flow` | The spec workflow (`flow-*` skills) and verbatim copies of the mattpocock skills it uses |

## Install

```bash
claude plugin marketplace add <path to this repository>
claude plugin install python-standard@dev-standards   # brings standards-core
claude plugin install dev-flow@dev-standards
```

Restart Claude Code afterwards. Details: `docs/packaging.md`.

## The flow

Plan → Implement → Check, with Consolidate as the exit. Today the flow runs
from the plan to the check; Consolidate is not written yet.

**0. `/flow-setup`** (once per machine and per project). Points
`~/.claude/CLAUDE.md` at the knowledge vaults, grants read permission on them
and checks the project has git. Shows each change and asks before writing.

**1. Conversation.** Describe what you want. Optionally `/grill-me` or
`/grill-with-docs` to be questioned until the idea is settled.

**2. `/flow-spec`**

- Reads the code the change will touch.
- Stops once and asks three things: where the tests will enter, what to load
  (skills, docs, vault notes), and the decisions still open.
- Writes `docs/specs/<slug>/spec.md`: numbered criteria, decisions that are
  hard to reverse (one-way doors), what is out of scope, the plan (Shape) and
  the test seams.
- A sub-agent with no context reviews the spec, and the main agent resolves
  what it found.
- Stops again and presents the spec. This is the user's approval point: once
  approved, the spec gets `approved` with the user's words and is committed.

**3. `/flow-tickets`** (large work only). Cuts the spec into tickets beside
it. Each ticket delivers a group of criteria and names the tickets that block
it. The user approves before they are committed.

**4. `/flow-implement`.** The mode depends on its argument:

- nothing: builds what the conversation settled;
- a spec without tickets: builds all of it in this session;
- a spec and a ticket: builds only that ticket;
- a spec with tickets: orchestrated mode, one sub-agent per ticket on
  `spec/<slug>-<NN>` branches.

In every mode:

- Builds test-first with the `tdd` skill, after loading what the spec asked
  for.
- Each unit ends with passing tests and a commit carrying `Spec:`, `Ticket:`
  and `Criteria:` trailers, so git records which commit delivered which
  criterion.
- It stops for the user in five cases only: a wrong criterion, a
  hard-to-reverse choice the spec did not hold, the same failure after two
  fixes, an outside blocker, or a ticket that overflows its context again.

**5. Check** (automatic, at the end of `flow-implement`). A sub-agent that did
not write the code runs `flow-check`:

- runs the project's own tests, linter and type checker;
- matches each criterion to the test that proves it;
- checks the one-way doors and the out-of-scope list;
- reviews the diff with the review section of the style skills.

On a fail, the main agent fixes and asks for a re-check. The user gets the
criterion → test table at the end.

**6. Consolidate:** not written yet. The spec stays in `docs/specs/` until
topic 7 of `docs/topics.md` is settled.

## Status

- Written: `flow-setup`, `flow-spec`, `flow-tickets`, `flow-implement`,
  `flow-check`, `python-style`, `design-patterns`.
- Missing: `flow-consolidate` (topic 7), where a lesson goes (topic 8),
  TypeScript and Next.js skills (topic 10).
- Not yet run end to end on a real project.

## Where to look

- `CLAUDE.md`: the rules for working on this repository.
- `docs/topics.md`: what is still undecided.
- `docs/decisions.md`: what was decided and why.
- `docs/sdd-workflow.md`: specs, tickets and how the style skills meet the
  flow.
- `docs/language-skill-guide.md`: writing the skill for a new language.
