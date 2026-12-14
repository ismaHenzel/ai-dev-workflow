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
Closed: 1, the shape of the loop; 2, what a spec contains (both in
`decisions.md`, 2026-11-24); 3, large work: tickets (2026-12-01, two
sections); 4, the mattpocock dependency (2026-11-25); 5, which knowledge the
flow pulls (2026-12-01); 6, the check (2026-12-02); 7, consolidation and the
`docs/` of a project (2026-12-13); 14, a setup for the flow's base files
(2026-12-01).

## The workflow

The shape is settled: Plan → Implement → Check, with Consolidate as the exit;
the skills `flow-spec`, `flow-tickets`, `flow-implement`, `flow-check` and
`flow-consolidate` in a plugin of their own, `dev-flow` (named with a `flow-`
prefix on 2026-12-01; earlier entries of `decisions.md` use the old names). So is the spec: its template, its folder, the
approval line and the fresh review before the user sees it. So are tickets:
how they are cut, their template, the criteria trailers in each commit, and
the branches of the orchestrated mode; `flow-tickets` and `flow-implement`
are written. So is the knowledge list: its format, how a brief carries it,
how a load is confirmed and what a missing item does. So is the check:
`flow-check`, run by a fresh checker sub-agent in every mode against the
spec's binding sections, the project's own tools and the style skills in the
list. So is consolidation: `flow-consolidate` moves what still holds of a
delivered spec into the project's ADRs, `docs/architecture.md`,
`docs/roadmap.md`, glossary and `CLAUDE.md`, and deletes the spec, leaving git
as its archive. `flow-setup` writes what the flow relies on outside the
plugin, and each topic that closes adjusts it. Read both 2026-11-24 sections,
the six 2026-12-01 sections, the 2026-12-02 section and the 2026-12-13
section on the `docs/` of a project in `decisions.md` before any topic
below.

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

## The standards

### 9. Rules a tool can enforce

**Question.** Whether a rule that a linter enforces leaves the skill's prose.

**Known.** pstack `/correct` ranks fixes: architecture, then types or a lint
whose error names the fix, then a test, then documentation last, because
nothing fails when an agent skips a written rule. Probed on ruff 0.17.5, one
violation each; all of these fired:

| Rule in `python-style` | Ruff code |
|---|---|
| `print` only in the CLI | `T201` |
| Lazy logging arguments; no root logger | `G004`, `LOG015` |
| Type hints on every signature | `ANN001`, `ANN201` |
| `str \| None` | `UP045` |
| No blind `except` | `BLE001`, `E722` |
| `raise ... from exc` | `B904` |
| Never raise bare `Exception` | `TRY002` |
| No `shell=True`; no SQL from string formatting | `S602`, `S605`, `S608` |
| Timeout on `requests` calls (other clients not covered) | `S113` |
| Timezone-aware datetimes | `DTZ005` |
| `zip(strict=True)` | `B905` |
| A loop that is a comprehension | `PERF401` |
| Nothing blocking on the event loop (partial) | `ASYNC210`, `ASYNC230`, `ASYNC251` |
| Options are keyword-only (booleans only) | `FBT001`, `FBT002` |
| Slips: `!= None`, mutable default | `E711`, `B006` |

Nothing fired for: a bare `dict` annotation (a type checker's job), import-time
effects, inheritance, mutation of arguments, dependency direction.

Copying a configuration into a project is for `python-style` to say, not for
`flow-setup`: `dev-flow` names no other skill (topics 1 and 14).

From topic 6 (2026-12-02): `flow-check` runs the project's own tests, type
checker and linter, as its CI, manifest or `CLAUDE.md` run them, and reports
a command the project lacks instead of inventing one; the flow has no script
of its own. A linter therefore reaches the check only through the project's
configuration, or through a style skill's review section telling the checker
to run it. Whether a style skill names the language's commands for a project
with none was left here; the guide's step 4 does not ask for them.

**Recommendation.** A `references/ruff.toml` in `python-style`, copied into new
projects and run on changed files during review; the fully covered bullets
leave `SKILL.md` and a short table of code → rule replaces them; the guide
gains a step asking of every rule "what enforces this?".

**To decide.** Whether covered rules leave the prose; type hints in tests;
whether the standard's configuration runs in a project that has its own.

**Not done.** The probe file and its command are in `sources/ruff-probe/` and
`sources/README.md`. No configuration file was written. The selection was not run
against the skill's own examples or the user's code. `ruff format` and `D202`
are still unchecked. Whether `import-linter` can enforce dependency direction
was not tried.

### 10. TypeScript and Next.js skills

**Question.** What grounds them and in which order they are written.

**Known.**

- No TypeScript written by the user was found on this machine.
- pstack `typescript-best-practices` covers type discipline only. Rows worth
  testing against the user's code: brands created only by a verifying type
  guard; the simplest total type; constructive modelling; the narrowing
  hierarchy; schema before hand-written guard; object arguments except on hot
  paths. Its examples were not type-checked here.
- `paths` in a skill's frontmatter restricts automatic loading to sessions
  working with matching files (Claude Code docs). A style skill must also load
  when a project is being created, so `paths` does not fit it.
- Writing the TypeScript skill is the test of the `design-patterns` cut
  (`language-skill-guide.md`).
- What a knowledge plugin owes the flow (a description `/flow-spec` can
  propose it by, a review section `flow-check` applies) is written for
  language skills only, in step 4 of `language-skill-guide.md` (topic 5,
  2026-12-01). Whether a framework skill owes the same is this topic's.

**To decide.** Which repositories are the evidence; whether Next.js waits for
TypeScript; what a framework skill contains.

### 11. What else moves to `standards-core`

**Question.** Whether boundary and type discipline (`python-style` sections 1
and 8) and the review protocol become shared.

**Known.** pstack splits the same way: a language-neutral principle of fifteen
lines, and a language skill that only gives the syntax.

**Recommendation.** Wait for the TypeScript skill, then move what is identical
in both.

### 12. Evaluating a skill blind

**Question.** How a skill change is tested before it is trusted.

**Known.** pstack's eval playbook: the candidate gets a request that looks
organic, in a directory with no word such as "eval" in it; a separate judge
scores outputs under neutral labels; which files the candidate opened is read
from its transcript, never from its own account. The audit in step 7 of
`language-skill-guide.md` tells the sub-agent to follow only the skill, so it
is not blind. Two entries under "Open" in `decisions.md` wait on this.

The user wants to benchmark `dev-flow`'s `flow-spec` against other spec flows,
after every workflow topic is closed and a first version is built (said
2026-11-25). Raised for that:

- **Measure downstream, not by the spec reviewer's own questions,** which
  `flow-spec` was built around and would favour. Replay a past change: restore
  the code to before it, keep its tests as a hidden oracle, have each flow
  write a spec from the same conversation, give each spec to a fresh
  implementer, count oracle tests passed and the guesses it reports.
- **Identical input:** one recorded conversation, and the answers to
  `flow-spec`'s two stops written in advance, the same for every contender.
- **At least three runs per contender,** neutral labels for the judge, reads
  checked in transcripts.
- **Contenders:** mattpocock's `to-spec`, from the clone at
  `~/coding/mattpocock-skills` (the plugin was uninstalled, topic 4), or with
  the plugin installed at local scope in the test folder; tlc only as text
  (its validators were not copied); egm needs its plugin installed (the
  user's call); GitHub's spec-kit was not read. `flow-spec` and mattpocock's
  `to-spec` are user-invoked, so a sub-agent gets the `SKILL.md` path in the
  brief, or each run is its own session; whether `claude -p` runs a
  user-invoked skill is untested.
- **Cost:** about 20 to 30 runs per task.

The intended target is `../` (`url2kindle`, an HTML-to-EPUB converter whose
code Fable generated: about 2,000 lines in `src/url2kindle/`, 11 modules,
BeautifulSoup throughout). Found on 2026-11-24:

- No git. `git init` and a first commit come before anything, so a change can
  be replayed and the flow can commit.
- No tests. `refactor-wip/baseline/` holds four saved pages (arxiv, substack,
  weng, willison) and each one's conversion metrics (words, figures, formulas,
  tables, headings): the natural seam for a characterization test, and a
  first `/flow-spec` run. The JSON paths point at a lost scratchpad and no
  script regenerates them. Unverified: whether a conversion runs offline (it
  reports "download: http") and that formulas need `node`.
- `refactor-wip/` also holds a half-done refactor from 2026-11-16 (new
  `errors.py`, `config.py`, rewritten `fetch`, `extract`, `mathfix`, `images`,
  `profiles`), unread; `original-src/` equals `src/`. Continue, drop or keep
  as reference: the user's call.
- Planned order there: `git init`; a review of the package with `python-style`
  and `design-patterns` (the first real use of both since their rewrite);
  `/flow-grill-docs` and `/flow-spec` in one session for the characterization
  test; then one spec per problem the review found.

**To decide.** Whether to run it (it spawns sub-agents and costs tokens), on
which task, and whether step 7 of the guide is rewritten around it.

## Housekeeping

### 13. Loose ends

- `~/.claude/skills/python/` and `~/.claude/skills/typescript/`: older skills
  that contradict `python-style`; and 48 dead links in `~/.claude/commands/`.
- Done 2026-12-01: the plugins are installed from this repository as a local
  marketplace, and the links in `~/.claude/skills/` are gone (`decisions.md`,
  `packaging.md`). Installing is not a `flow-setup` step: the setup runs from
  inside `dev-flow` and cannot install itself, and naming other plugins would
  break topic 1's rule that `dev-flow` names no other skill (topic 14).
- The user's plan (2026-11-25): test `dev-flow` end to end in `../`
  (`url2kindle`), then move this repository out of `html_to_epub/`. The move
  leaves the marketplace's stored path stale, so it is added again from the
  new path (`packaging.md`); Claude Code's memory folder for this project is
  keyed by its path and stays behind.
- The vault has no git; `DESENVOLVER COM IA.md` sits at its root; the
  Templates core plugin does not point at `_templates/`.
