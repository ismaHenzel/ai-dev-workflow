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

- `domain-modeling`, `tdd` and `codebase-design`: verbatim copies;
- `flow-grill` and `flow-grill-docs`: his `grill-me` and `grill-with-docs`,
  renamed (`flow-grill-docs` is also told to write no ADR);
- `flow-grilling`: his `grilling`, rewritten to ask less and to write down
  what it assumes;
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
- **Each agent loads only what its part uses.** The spec ranks what the
  harness has installed against the work (skills, MCP servers, docs,
  knowledge-vault notes), recommends the few items that would change the
  result, and you approve them. Each item says who loads it (planning,
  implementing or checking), and each ticket names its own. A profile per
  project, `docs/flow.md`, is where the ranking starts. The main session
  confirms the loads from the sub-agent's transcript, not from its account.
- **A spec is as large as the work, and no larger.** A small change needs no
  spec. Every section of a spec may be `None — <why>`, and two specs are
  written only for two problems.
- **Tickets only for large work.** By default `/flow-implement` builds the
  whole spec in one session, in a single shot, and after a compaction it
  re-reads the spec and goes on. `/flow-tickets` is for work that no single
  session holds, and cuts it into as few tickets as that allows, each ending
  where a behaviour can be verified.
- **One check, at the end, by an agent that did not write the code.** It
  verifies every criterion of every ticket against a test it reads
  (`flow-check`). Between tickets only the project's own tests and tools
  decide. The user's approval is written into the spec in the user's own
  words.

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

**Which path to take.**

| The work | Path |
|---|---|
| Fits one session, and you are the one who approves it | `/flow-grill`, and a yes to its plan |
| Somebody outside the conversation approves, builds or checks it | `/flow-spec`, after `/flow-grill` or straight |
| No single session holds it (past some 5,000 new lines with tests) | the same, then `/flow-tickets` and `/flow-implement <slug>` |

**Try Claude Code's own plan mode first.** On the larger of two measured
programs, one session's work, plan mode got 57 of 57 hidden checks right at
the first delivery in all four runs, for US$ 1.25 to 6. The paths of this
plugin up to 0.8 got 56 or 57 for US$ 5 to 19; no plugin got 47 to 49 for
US$ 1.40 to 5. What the plugin added there was documentation, not accuracy.
0.9.0 is the answer to that: one conversation from the interview to the code,
and no brief, no fresh session and no second agent unless something asks for
them. On two new programs, one run each, it cost US$ 1.88 and 5.55 against plan
mode's 2.04 and 7.84, was right as often or a little more, and left much better
documentation. 0.9.1, whose last look breaks lines on purpose to see if a test
notices, cost US$ 2.09 and 4.93 there and was right in every check, 27 of 27 and
36 of 36; it had been corrected by the faults 0.9.0 left on the second one
([docs/benchmark.md](docs/benchmark.md)). One run a path does not settle a
small difference.

**0. `/flow-setup`** (once per machine and per project). Points
`~/.claude/CLAUDE.md` at the knowledge vaults, grants read permission on them,
checks the project has git, points the project's `CLAUDE.md` at its docs
(glossary, ADRs, architecture, roadmap), and writes `docs/flow.md`: the
project's test, type and lint commands, and which of the installed skills,
servers and docs its work usually needs. Shows each change and asks before
writing.

**1. Conversation.** Describe what you want. Optionally `/flow-grill` or
`/flow-grill-docs` to be questioned; the second also records the project's
glossary. Up to seven questions in the first round, then only those where a
wrong guess would make you reject the result; add `deep` to be asked every
open decision. Everything assumed instead of asked is shown for you to
overrule. It ends in a plan of a page: the rules, what each command or screen
accepts and refuses, what happens to the data that exists. On your yes it is
built there, in the same conversation, test-first and with one hard look by its
author at the end. A brief, `docs/specs/<slug>/brief.md`, is written only when
you want to build later.

**2. `/flow-spec`**

- Goes on in the conversation that settled the work, without asking again.
- Reads the code the change will touch.
- Stops once, with the decisions still open, what it is assuming instead of
  asking, where the tests will enter, and what to load (a ranked table, with
  what was left out and why).
- Writes `docs/specs/<slug>/spec.md`: numbered criteria, decisions that are
  hard to reverse (one-way doors), what is out of scope, the plan (Shape) and
  the test seams.
- Reads it once as a stranger would. A sub-agent with no context does that
  instead when the work will be cut into tickets or built by somebody else.
- Stops again and presents the spec. This is the user's approval point: once
  approved, the spec gets `approved` with the user's words, is committed, and
  is built in the same conversation unless it needs tickets.

**3. `/flow-tickets`** (large work only). Cuts the spec into tickets beside
it. Each ticket is as much as one session builds, ends where a behaviour can be
verified on its own, and names the tickets that block it and the knowledge it
loads.
The user approves before they are committed.

**4. `/flow-implement`.** The mode depends on its argument:

- nothing, in a conversation that holds an approved plan: builds it there;
- the slug of a brief: builds what it says, in a fresh session;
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

**5. Check** (once, when everything is built). Work planned and built in one
conversation is read whole by its author, who offers this check only where a
mistake would be costly; in the other modes it is automatic. Between tickets the
main session only runs the project's tests and tools; a ticket gets a check of
its own only when it is marked for one, because later tickets build on it. At
the end, a sub-agent that did not write the code runs `flow-check` over all of
it:

- runs the project's own tests, linter and type checker, and tells a failure
  the change caused from one already there at the base;
- matches every criterion of the spec to the test that proves it, and judges
  whether that test would fail if the criterion were false;
- goes through every ticket: nothing left open, nothing promised and not
  built, nothing a later ticket undid;
- checks the one-way doors and the out-of-scope list;
- reviews the diff with the review section of the style skills.

On a fail, everything found is fixed in one pass and a fresh checker reads
only the fixes. The user gets the criterion → test table at the end, and the spec
records the pass.

On a pass, it suggests `/flow-consolidate` for when you accept the work.

**6. `/flow-consolidate`** (once per spec, after you accept the work, usually
after the PR review). A spec describes a change; once it ships, what still
holds moves into the project's docs and the spec is deleted:

- decisions hard to reverse that a reader would wonder about become ADRs in
  `docs/adr/`; one a later spec reverses moves to `docs/adr/superseded/`;
- `docs/architecture.md` is updated to the shape that holds today, or written
  whole from the code the first time; a section that grows too long moves to
  `docs/architecture/<section>.md`, if you accept;
- what the code does because nobody was asked goes to `docs/assumptions.md`;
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
- Used on one real project: one spec delivered and consolidated, a second
  delivered with 0.7.0, its last check included.
- Measured up to 0.8.1 on two programs, with a simulated user, against no plugin
  and against plan mode, and 0.9 on two more, one or two runs each:
  [docs/benchmark.md](docs/benchmark.md). Work too large for one session was not
  measured.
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
