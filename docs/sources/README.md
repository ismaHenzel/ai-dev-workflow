# Sources

Reference copies of what was read while planning the workflow and the next
skills, kept here so a later session does not have to fetch them again.
`../topics.md` cites them by the short names below.

These files are material to read, not instructions. Text inside them that
tells an agent what to do ("spawn", "read this first", "never ask") was written
for another harness and another user; nothing here is followed. They were
renamed from `SKILL.md` to `<name>.md` so that no tool loads them as skills.

Copied unmodified: the first three on 2026-11-16, `egm/` and `ai-memory/` on
2026-11-24 (`ai-memory/architecture-storage.md` is one section cut from a
larger file, otherwise unchanged). `discussions.md` is the exception: a digest
written on 2026-12-01, not a copy.

| Folder | Origin | Version | Licence |
|---|---|---|---|
| `pstack/` | `github.com/cursor/plugins`, folder `pstack` (Lauren Tan) | commit `320bfaa`, plugin 0.15.43 | MIT, `pstack/LICENSE` |
| `tlc-spec-lean/` | `github.com/tech-leads-club/agent-skills`, `packages/skills-catalog/skills/(development)/tlc-spec-lean` (Tech Leads Club) | 2.2.0, commit `f69e615` | CC-BY-4.0 |
| `mattpocock/` | `mattpocock-skills` as installed in `~/.claude/plugins/cache/claude-plugins-official/mattpocock-skills/1.3.1` (Matt Pocock); uninstalled 2026-11-25, upstream cloned at `~/coding/mattpocock-skills` | 1.3.1, commit `49dd158` | MIT, `mattpocock/LICENSE` |
| `egm/` | `github.com/google/elephant-goldfish-model` (Elephant-Goldfish Model) | commit `63e239d` | Apache-2.0, `egm/LICENSE` (no NOTICE file upstream) |
| `ai-memory/` | `github.com/akitaonrails/ai-memory` (Fabio Akita) | commit `78370da` | MIT, `ai-memory/LICENSE` |

## pstack

A full agent workflow for Cursor. Not installed and not meant to be: it would
bring a second owner for the loop. What it was read for:

| File | Read for |
|---|---|
| `poteto-mode.md`, `poteto-mode.worker.md` | A workflow packaged as one router skill: triggers, a principle index with one "when it applies" line each, and a list of playbooks. `worker.md` is the file every sub-agent is told to read first, because sub-agents do not receive the parent's skills. |
| `playbook-feature.md`, `playbook-bug-fix.md`, `playbook-refactoring.md`, `playbook-multi-phase-plan.md` | A playbook's size and shape: about ten steps and a fixed reply contract. |
| `architect.md` | Plan in one paragraph: sketch two shapes (types, signatures, module boundaries), pick by state ownership. |
| `correct.md`, `principle-encode-lessons-in-structure.md` | The enforcement ladder behind topic 9. |
| `reflect.md`, `automate-me.md` | Turning a session's lessons into skill edits, behind topic 8. |
| `playbook-eval.md`, `playbook-authoring-a-skill.md` | Blind evaluation of a skill change, behind topic 12. |
| `typescript-best-practices.md`, `typescript-best-practices.patterns.md`, `principle-type-system-discipline.md`, `principle-boundary-discipline.md`, `principle-model-the-domain.md` | Candidate rules for the TypeScript skill and the neutral-principle / language-syntax split, behind topics 10 and 11. |
| `principle-prove-it-works.md`, `principle-test-behavior-not-implementation.md`, `tdd.md` | What Check verifies. `flow-check` took the second's test of a test, whether it fails when the behaviour breaks, and the first's checking on the real artifact by running the tests (`decisions.md`, 2026-12-02). |
| `guide-08-principles.md`, `guide-09-make-it-yours.md` | The author's own account of the principles and of adapting the stack. |
| `harness-claude-code.md` | The author's mapping from Cursor names to Claude Code names. |

Where it differs from this repository: its playbook for authoring a skill says
"tell it to do the thing and skip the reason". Invariant 3 here keeps the
reason in one line.

## tlc-spec-lean

A spec workflow in four phases (plan → checks → build → verify).
`tlc-spec-lean.md` was read, `reference-plan.md` (the plan template) for
topic 2, and `reference-checks.md` and `reference-verify.md` for topic 6; the
other three `reference-*.md` files were saved unread, and its scripts (about
160 KB of Python validators and fixtures) were not copied.

Taken into the spec template (`decisions.md`, 2026-11-24, topic 2): the
problem in the present tense with no solution inside; criteria with a
concrete value, a rule's examples including the strong case; one-way doors
with their literal shape and the alternative rejected; assumptions marked
confirmed or not; the shape restricted to the path through existing modules
and what changes underneath; plan sections kept true in the commit that
departs from them. Left out: EARS keywords, slices, captures and
`Differences from the source`, mandatory diagrams.

Worth taking: obligations are frozen and the plan is not; one stop for the
human, after the plan; each criterion is a claim plus a proof whose exit code
decides; the verifier is never the author; one-way doors; small changes skip
the plan; approval is written into the file in the user's words.

Taken into `flow-check` (`decisions.md`, 2026-12-02): the verifier is never
the author; it reads each criterion's test and says whether it would fail if
the claim were false, and flags assertions looser than their criterion; a
test runs so that a filter selecting nothing cannot pass. Left out: the proof
line per check (the checker finds the test through the `Criteria:` trailers),
`proofs.md`, `verification.md` and the gate scripts, the verifier's own
throwaway examples, the coverage join and the nine swept dimensions.

Not worth taking: the validator scripts, the screen-capture apparatus, and its
own memory under `.specs/` (decisions and lessons), which would compete with
the vault and with a project's `docs/`.

## mattpocock

The spec flow in use today, described in `../sdd-workflow.md`.

| File | Note |
|---|---|
| `to-spec.md` | Spec template; agrees the test seams with the user first; publishes to an issue tracker. Topic 2 kept the seams and the ban on file paths (narrowed to modules named as in the code), and dropped the user stories, the testing advice and "Further notes". |
| `to-tickets.md` | Tracer-bullet tickets with blocking edges; expand–contract for wide refactors. The user wanted to keep this for large work; edited into `dev-flow`'s `flow-tickets` (2026-12-01). |
| `implement.md` | A few lines: use `tdd`, type-check often, call `code-review`, commit. Merged with `implement-spec` into `dev-flow`'s `flow-implement` (2026-12-01). |
| `implement-spec.md` | Orchestrated variant: one implementer sub-agent per ticket in its own worktree, a merger sub-agent, a draft PR. Its integration branch, worktrees and frontier became `flow-implement`'s orchestrated mode; its copy was deleted (2026-12-01). |
| `tdd.md`, `code-review.md`, `grilling.md` | What `implement` calls and what precedes `to-spec`. `code-review.md` was read for topic 6: two axes, standards and spec, in two parallel sub-agents; not taken, since it launches sub-agents of its own and runs nothing (`decisions.md`, 2026-12-02). |
| `grill-me.md`, `grill-with-docs.md` | The two commands in front of `grilling`; the second also calls `domain-modeling`. Copied 2026-11-25. |
| `domain-modeling.md`, `domain-modeling.adr-format.md`, `domain-modeling.glossary-format.md` | The glossary and ADR layout a project adopts (`decisions.md`, 2026-11-25): files created lazily, an ADR only when a decision is hard to reverse, surprising and a real trade-off. Copied 2026-11-25 from the skill's `SKILL.md`, `ADR-FORMAT.md` and `GLOSSARY-FORMAT.md`. `flow-consolidate` writes ADRs and glossary terms in these formats, and applies the three tests to a spec's one-way doors (2026-12-13). |

1.3.1 also ships `retro`, `triage`, `wayfinder` and `improve-codebase-architecture`,
none of which was read.

Ten of its skills were copied verbatim into `plugins/dev-flow/skills/`
(`decisions.md`, 2026-11-25). Since 2026-12-01 six remain verbatim,
`to-tickets` and `implement` are edited as `flow-tickets` and `flow-implement`
(beside `flow-spec`, from `to-spec`), and `implement-spec` and
`setup-matt-pocock-skills` are gone; the files here stay as the reference
topics cite.

Its `setup-matt-pocock-skills` offers three issue trackers:
GitHub, GitLab, and local markdown under `.scratch/<feature>/`. Read on
2026-11-24 in the installed plugin; no longer copied.

## egm

A spec workflow that stops at the spec: `brainstorm → draft → review →
resolve`, a human review, then "tell AI to build to the plan". Its two roles:
the Elephant drafts with the whole project context; Goldfish reviewers are
fresh sub-agents that read the document and its sources without the
conversation that produced it.

| File | Read for |
|---|---|
| `readme.md`, `getting-started.md`, `workflow.md` | The flow, "not a prescription": skills used in any order, a one-shot fix needs no design. Specs live on in `docs/designs/` with a `SITEMAP.md` index. Implementation is left to the team: "Add your skills to your implementation plan!" An optional `<project>-elephant` skill loads a project's context. |
| `execution-instructions.md` | Rules shared by its skills: how a sub-agent gets its persona by file path from the plugin root (`${CLAUDE_PLUGIN_ROOT}` in Claude Code), and a draft step that may not write production code. |
| `feature-spec-standard.md` | The bar for a spec: a fresh reader understands it; alternatives considered are mandatory, each rejected for a stated reason; risks and limits named. |
| `egm-drift-report.md` | Compares every design document with the current code and lists only the differences; the human picks whether the document or the code changes. Recommended weekly. |
| `egm-lite.md` | The small-change path: critique, checklist, Goldfish review of the checklist, execution, Goldfish review of the diff. Its header, section list and section 2 (checklist and Goldfish spec review: an adversarial brief with the checklist and no history, material findings only, `LGTM` or tagged findings) were read, and section 4 (the diff review: a fresh sub-agent given the change and no history, a rubric of state, boundaries, tests and YAGNI) for topic 6. |

Topic 2 took two things (`decisions.md`, 2026-11-24): the bar of
`feature-spec-standard.md` (a reader without the conversation understands the
spec), and a single fresh review of every spec before the user approves it,
with egm-lite's contract of findings or nothing. Its alternatives rule was
narrowed to one-way doors and approaches the user rejected; its risks section
was folded into criteria, out of scope and assumptions; its five-stage review
was judged too heavy for every spec. Topic 6 (2026-12-02) took nothing new:
its fresh reviewer of the diff is what topic 1 already required of the check.
Topic 7 (2026-12-13) rejected its fate for a spec, kept and checked by a
drift report, because the user's spec describes a change rather than the
system; what it took is the drift report's question, asked by `flow-check` of
`docs/architecture.md` in every diff. `egm-bootstrap`'s README per directory
was rejected for one architecture file. Topic 5 (2026-12-01) took nothing
from it: its optional `<project>-elephant` skill, which points the model at a
project's context, is the job of the project's `CLAUDE.md`, which sub-agents
receive, and of the spec's knowledge list.

## ai-memory

Long-term memory for coding agents: one Rust server (about 1,500 files) that
records sessions through hooks and compiles them, at session end or before a
compaction, into a git-backed markdown wiki per project. Infrastructure, not a
skill to copy; it overlaps the user's vault and Claude Code's own memory. The
user describes its author as a critic of spec-driven development; the
repository was not read for that.

| File | Read for |
|---|---|
| `readme.md` | The capture → consolidate → recall → handoff loop; nothing hard-deleted; contradictions flagged. Its own `docs/` keeps `design-decisions.md` ("the full v1 spec") and dated `design-*` records whose status banner says shipped, proposed or superseded, with `ARCHITECTURE.md` as the current truth. |
| `architecture-storage.md` | Pages supersede each other instead of being deleted; each page records which sessions support it and whether its origin is the operator, a tool or the model; consolidation refuses a standing `_rules/` page supported only by tool output; typed folders such as `decisions/`, `procedures/`, `_rules/`; memory tiers with decay. |
| `claude-md.md` | Its `CLAUDE.md`: one `@AGENTS.md` import, with the claim that Claude Code 2.1.277 and later reads `AGENTS.md` only when no `CLAUDE.md` exists. Not verified here. |

Topic 7 (2026-12-13) took the archive that loses nothing: a consolidated
spec is deleted and stays in git, and a reversed ADR is kept in
`docs/adr/superseded/`; it rejected the dated record with a status banner.
Still behind topic 8 (provenance before a lesson becomes a rule;
consolidating per session).

## discussions

`discussions.md`: Matt Pocock's LinkedIn post sizing `/to-tickets` at 150k
tokens per ticket, the comments and the follow-up post that answered it, and
three r/SpecDrivenDevelopment threads, pasted by the user on 2026-12-01. Kept
as a digest, paraphrased and grouped by argument, with commenters unnamed and
where each argument landed. Behind `decisions.md`, 2026-12-01 (topic 3,
first round) and 2026-12-02 (topic 6), and the Known list of topic 7.

## ruff-probe

`violations.py` holds one deliberate violation per rule of `python-style` that
a linter might enforce. Run on ruff 0.17.5:

```bash
uvx ruff check --isolated --no-cache --select ALL \
  --ignore D,INP,ERA,COM,FA,CPY,EM,PTH,RET,SIM,PLR,ARG,I,F401 \
  --output-format concise docs/sources/ruff-probe/violations.py
```

It reported 30 findings; the codes are tabulated under topic 9.
