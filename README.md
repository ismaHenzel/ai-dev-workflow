# ai-dev-workflow

[Português](README.pt-BR.md)

> **Status: early, version 0.x.** Used on one real project so far. Some
> paths have never run (listed under "Open" in `docs/decisions.md`), and the
> flow has not been evaluated against other spec flows. Expect changes.

A spec-driven workflow for Claude Code, packaged as the `dev-flow` plugin:
plan a change in a spec, build it test-first, have a checker that did not
write it verify it, then fold what still holds into the project's own docs and
delete the spec.

## Where it comes from

**[Matt Pocock's skills](https://github.com/mattpocock/skills) are the main
inspiration** (MIT). They gave the flow its shape (grill the idea, write a
spec, cut it into tickets, build test-first), and some skills here are plain
copies of his:

- `grilling`, `domain-modeling`, `tdd` and `codebase-design`: verbatim copies;
- `flow-grill` and `flow-grill-docs`: his `grill-me` and `grill-with-docs`,
  renamed (`flow-grill-docs` is also told to write no ADR);
- `flow-spec`, `flow-tickets` and `flow-implement`: derived from his
  `to-spec`, `to-tickets`, `implement` and `implement-spec`, and edited.

Each copy keeps his MIT notice in a `LICENSE` beside it, with the version and
commit it came from.

Also read and borrowed from; reference copies are in `docs/sources/`:

- [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills),
  `tlc-spec-lean` (CC-BY-4.0): one-way doors with their literal shape,
  criteria with concrete values, a verifier that is never the author, and a
  spec that dies once it ships.
- [cursor/plugins](https://github.com/cursor/plugins), folder `pstack` (MIT):
  judging a test by whether it would fail if the behaviour broke, and proving
  on the real artifact.
- [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model)
  (Apache-2.0): a fresh reviewer that never saw the conversation, the bar that
  a reader without it can build from the spec, and the drift report behind
  checking the architecture against every diff.
- [akitaonrails/ai-memory](https://github.com/akitaonrails/ai-memory) (MIT):
  nothing is hard-deleted; a consolidated spec stays in git, and a reversed
  ADR is kept.
- Discussions: Matt Pocock's LinkedIn post on sizing tickets by tokens and its
  replies, and threads on r/SpecDrivenDevelopment (a digest in
  `docs/sources/discussions.md`).

## What differs from Matt Pocock's flow

- **A spec is consolidated, then deleted.** A spec describes a change; the
  day it ships it stops describing the code. Once the work is accepted,
  `/flow-consolidate` moves what still holds into the project's docs: hard
  decisions become ADRs, the shape that holds today goes to
  `docs/architecture.md`, deferred work to `docs/roadmap.md`, new terms to the
  glossary. Then the spec is deleted; git keeps it.
- **The knowledge travels with every task.** The spec lists the skills, MCP
  servers, docs and knowledge-vault notes the work needs. Every implementer
  and checker sub-agent loads that list before starting, and the main session
  confirms the loads from the sub-agent's transcript, not from its account.
- **A spec is as large as the work, and no larger.** A small change needs no
  spec. Every section of a spec may be `None — <why>`, and two specs are
  written only for two problems.
- **Tickets only for very large work.** By default `/flow-implement` builds the
  whole spec in one session, in a single shot, and after a compaction it
  re-reads the spec and goes on. `/flow-tickets` cuts a spec only when its
  criteria fall into groups that share no code, or when it is too large for
  one session; a ticket ends where something other than the agent can verify
  it, never at a token budget.
- **A checker that did not write the code** verifies each criterion against a
  test it reads (`flow-check`), and the user's approval is written into the
  spec in the user's own words.

## Install

```bash
claude plugin marketplace add <path to this repository>
claude plugin install dev-flow@ai-dev-workflow
```

Restart Claude Code afterwards. Details: `docs/packaging.md`. The flow loads
whatever knowledge a spec lists; the author's own style skills live in a
separate repository, `dev-standards`, not public yet.

## The flow

Plan → Implement → Check, with Consolidate as the exit.

**0. `/flow-setup`** (once per machine and per project). Points
`~/.claude/CLAUDE.md` at the knowledge vaults, grants read permission on them,
checks the project has git, and points the project's `CLAUDE.md` at its docs
(glossary, ADRs, architecture, roadmap). Shows each change and asks before
writing.

**1. Conversation.** Describe what you want. Optionally `/flow-grill` or
`/flow-grill-docs` to be questioned until the idea is settled; the second also
records the project's glossary as terms are settled.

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

- runs the project's own tests, linter and type checker, and tells a failure
  the change caused from one already there at the base;
- matches each criterion to the test that proves it;
- checks the one-way doors and the out-of-scope list;
- reviews the diff with the review section of the style skills.

On a fail, the main agent fixes and asks for a re-check. The user gets the
criterion → test table at the end.

On a pass, it suggests `/flow-consolidate` for when you accept the work.

**6. `/flow-consolidate`** (once per spec, after you accept the work, usually
after the PR review). A spec describes a change; once it ships, what still
holds moves into the project's docs and the spec is deleted:

- decisions hard to reverse that a reader would wonder about become ADRs in
  `docs/adr/`; one a later spec reverses moves to `docs/adr/superseded/`;
- `docs/architecture.md` is updated to the shape that holds today, or written
  whole from the code the first time; a section that grows too long moves to
  `docs/architecture/<section>.md`, if you accept;
- what the spec left for later goes to `docs/roadmap.md`;
- new domain terms go to `GLOSSARY.md`, and new commands to `CLAUDE.md`, only
  those you accept;
- lessons that would serve another project go to the knowledge vault, in the
  folder its contract gives for them, only those you accept;
- `docs/specs/<slug>/` is deleted. Git keeps it: `git log --grep="^Spec: <slug>$"`.

It stops once and shows all of it before committing. Between consolidations,
`flow-check` flags an architecture a change made false.

The flow reads what was delivered from the commits' trailers, so the work
has to reach the main branch through merge commits: a squash merge drops
them, and the per-ticket merges with them.

## Status

- Written: `flow-setup`, `flow-spec`, `flow-tickets`, `flow-implement`,
  `flow-check`, `flow-consolidate`.
- Used on one real project so far: a spec, two tickets and a consolidation.
- Open: how a lesson from work that is never consolidated reaches the vault
  (topic 8); when a section of the architecture moves to a file of its own
  (topic 15). Evaluating the flow against other spec flows is topic 12 in
  `dev-standards`.

## License

MIT (`LICENSE`), for the work in this repository. Each copy of Matt Pocock's
skills keeps his MIT notice in the `LICENSE` beside it, and the reference
copies in `docs/sources/` keep their own licences.

## Where to look

- `CLAUDE.md`: the rules for working on this repository.
- `docs/topics.md`: what is still undecided.
- `docs/decisions.md`: what was decided and why.
- `docs/sources/README.md`: what each source above was read for.
