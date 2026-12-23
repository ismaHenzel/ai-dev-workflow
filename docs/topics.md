# Topics to settle

The agenda for what is still undecided, one topic per conversation, in the
order below unless the user picks another. Each topic states the question, what
is already known, a recommendation and what the conversation has to decide.

When a topic closes: the decision goes to `decisions.md`, what was built goes
where it belongs, `flow-setup` gains or adjusts the step that the outcome
needs outside the plugin (topic 14), and the topic is deleted from this file.

Sources, cited below by short name: the first three read on 2026-11-16, the
next two on 2026-11-24, the last on 2026-12-01. Copies of the first five and a
digest of the last are in `sources/`, indexed by `sources/README.md`; read the
files a topic names before discussing it.

- **mattpocock**: `mattpocock-skills` 1.3.1, MIT. `to-spec`, `to-tickets`,
  `implement`, `implement-spec`, `tdd`, `code-review`, `grilling`.
- **tlc**: `tlc-spec-lean` 2.2.0 from `tech-leads-club/agent-skills`, CC-BY-4.0.
  Its main file and `reference-plan.md` were read, not its other five
  references or its scripts.
- **pstack**: `cursor/plugins`, folder `pstack`, commit `320bfaa`, MIT.
- **egm**: `google/elephant-goldfish-model`, commit `63e239d`, Apache-2.0. A
  flow that stops at the spec: fresh "Goldfish" sub-agents review it without
  the conversation behind it, and specs stay in `docs/designs/`, checked
  against the code by a drift report.
- **ai-memory**: `akitaonrails/ai-memory`, commit `78370da`, MIT. A memory
  server that turns each session into pages of a git-backed wiki; pages are
  superseded, never deleted, and record where they came from.
- **discussions**: pasted by the user; digest in `sources/discussions.md`.
  Matt Pocock's LinkedIn post sizing `/to-tickets` at 150k tokens per ticket,
  its comments and a follow-up post answering it; three r/SpecDrivenDevelopment
  threads (spec work feeling heavy, a middle ground with vibe coding, checking
  that an agent followed the spec).

Facts about Claude Code that several topics lean on are in `harness-notes.md`.

Topic numbers stay fixed when a topic closes, because other files cite them.
Topics 9 to 13 are the standards' and stayed in `dev-standards` when the flow
moved here (2026-12-13); a number is never reused in either repository.
Benchmarking `flow-spec` against other spec flows is part of topic 12 there,
beside the method for evaluating a skill blind.
Closed: 1, the shape of the loop; 2, what a spec contains (both in
`decisions.md`, 2026-11-24); 3, large work: tickets (2026-12-01, two
sections); 4, the mattpocock dependency (2026-11-25); 5, which knowledge the
flow pulls (2026-12-01); 6, the check (2026-12-02); 7, consolidation and the
`docs/` of a project (2026-12-13); 14, a setup for the flow's base files
(2026-12-01); 16, the cost of the flow (2026-12-22).

## The workflow

The shape is settled: Plan → Implement → Check, with Consolidate as the exit;
the skills `flow-spec`, `flow-tickets`, `flow-implement`, `flow-check` and
`flow-consolidate` in a plugin of their own, `dev-flow` (named with a `flow-`
prefix on 2026-12-01; earlier entries of `decisions.md` use the old names). So is the spec: its template, its folder, the
approval line and the fresh review before the user sees it. So are tickets:
how they are cut, their template, the criteria trailers in each commit, and
the branches of the orchestrated mode; `flow-tickets` and `flow-implement`
are written. So is the knowledge list: its format, how a brief carries it,
how a load is confirmed and what a missing item does; since 2026-12-22 its
items are ranked, carry a role and start from the project's profile,
`docs/flow.md`. So is the check: `flow-check`, run once by a fresh checker
sub-agent when everything is built, against the spec's binding sections, its
tickets, the project's own tools and the style skills in the list. So is consolidation: `flow-consolidate` moves what still holds of a
delivered spec into the project's ADRs, `docs/architecture.md`,
`docs/roadmap.md`, glossary and `CLAUDE.md`, and deletes the spec, leaving git
as its archive. `flow-setup` writes what the flow relies on outside the
plugin, and each topic that closes adjusts it. Read both 2026-11-24 sections,
the five 2026-12-01 sections, the 2026-12-02 section, the 2026-12-13
section on the `docs/` of a project and the 2026-12-22 section, which reverses
parts of the earlier ones, in `decisions.md` before any topic below.

### 8. Where a lesson goes: repository, vault or skill

**Question.** At the end of the flow, how each thing learned is routed.

**Known.** The vault contract already has the destinations: `raw/projects/`
for a project's lessons, `raw/candidates/` for a rule on trial (promoted to a
skill after three uses), `wiki/` for what is established. pstack `/reflect`
mines the conversation, sorts findings into accepted, rejected and backlog, and
waits for approval before editing a skill; anything a lint could enforce goes
to the backlog instead of into prose. From topic 1: Consolidate runs only at
the medium and large levels, so a lesson from a small change never passes
through it. ai-memory records each page's origin (the operator, a tool, the
model) and how many sessions support it, refuses to make a standing rule from
tool output alone, and consolidates per session (at its end and before a
compaction) rather than per piece of work. From topic 14 (2026-12-01): a vault
may be laid out otherwise. `~/.claude/CLAUDE.md` names each vault with its
contract file (`AGENTS.md` or `CLAUDE.md` at its root), which says where each
kind of note goes; the destinations above are the `Software` vault's, and a
lesson for another vault follows that vault's contract. Settled on 2026-12-13
(`decisions.md`, the two sections of that day on topic 7): the routing rule
below, up to the vault; and, at the medium and large levels,
`/flow-consolidate` proposes a spec's lessons at its stop and writes into the
vault, as its contract says, only those the user accepts.

**Recommendation.** Routing rule: true only of this repository → its `docs/`
or `CLAUDE.md`; reusable in another project → the vault; applied three times →
a skill. One user-invoked `reflect` skill sorts the lessons of work that is
never consolidated, and waits for approval.

**To decide.** How a lesson from work that never reaches `/flow-consolidate`
(the small level, a conversation) reaches the vault: on demand or per
session; how a project's lesson moves on to `raw/candidates/` or `wiki/`;
whether a lesson the model alone proposes needs the user's word before it
becomes a candidate.

### 15. The architecture of a project: when a section moves out

**Question.** How long a section of `docs/architecture.md` may grow before it
moves to `docs/architecture/<section>.md`.

**Known.** Settled on 2026-12-13 (`decisions.md`, the two sections of that day
on topic 7): one file, in the repository, with a fixed template (one
paragraph, then Modules, Flow, Boundaries, Tests, Constraints); a section that
outgrows it moves to its own file and leaves a line pointing there;
`/flow-consolidate` proposes the move at its stop and never splits alone. The
vault never holds a repository's architecture, only the lessons drawn from it.
The user wants the threshold fixed once two or three more projects are
measured. First measure: `url2kindle` (`~/coding/html_to_epub`), 79 lines and
1,781 words for eleven modules, its longest section Boundaries.

**Recommendation.** None yet: measure first. Candidates for the threshold: a
section's line count, the whole file's token count, the number of modules.

**To decide.** The threshold, once two or three more projects have an
architecture file.
