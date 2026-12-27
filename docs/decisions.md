# Decisions

Short record of choices made while building the spec workflow, with the
reason. Read before reversing one. Newest section last. The long form of any
of these belongs in the Obsidian vault.

Until 2026-12-13 this repository and `dev-standards` were one, named
`dev-standards`; the entries on its style skills and their packaging went
there with the split (last section). Files these entries name that now live
in `dev-standards`: `content-map.md`, `language-skill-guide.md`, the plugins
`python-standard` and `standards-core`, `docs/sources/ruff-probe/` and part
of `docs/sources/pstack/`.

## 2026-11-24 — the shape of the spec workflow (topic 1)

**The loop is Plan → Implement → Check, and Consolidate is its exit.** A Check
that fails on the code goes back to Implement; a wrong criterion goes back to
Plan and stops for the user, because correcting a criterion is never the
agent's call. Consolidate runs once, when the user accepts the work: the spec
is still needed by Check and by the PR review. The step is named Implement at
the user's request.

**The flow is separate user-invoked skills, not one router.** The user wants
`/to-spec` and `/to-tickets` as commands of their own, as in mattpocock. This
drops topic 1's recommendation of one router skill with a playbook per step.

**Copy and edit only the mattpocock skills whose behaviour changes.** Copied and
edited: `to-spec` (local file, own template), `to-tickets` (local files),
`implement` (calls the user's `check` instead of `code-review`). New: `check`,
`consolidate`. `implement-spec` is not copied: its role became a mode of
`implement`. `grilling`, `tdd`, `diagnosing-bugs`, `prototype`, `research` and
`domain-modeling` are used unchanged from the plugin. The reason is not that the
flow must know the environment: the harness already lists every skill and MCP
tool in every session. It is behaviour that mattpocock's own text prescribes
and the user wants otherwise: the user-story list (`to-spec`), `code-review` at
the end of `implement`, maximum concurrency without asking and a single review
at the end (`implement-spec`), and no consolidation. A rule in `CLAUDE.md`
cannot override a loaded skill reliably, since nothing says which of the two
wins. The issue tracker is not a reason: `setup-matt-pocock-skills` already
offers local markdown files. (Corrected the same day; the first version of this
entry listed a required tracker.) The final list and whether the plugin stays
installed: topic 4.

**Three levels, chosen by the command the user starts with.** Small: no spec
file (for example `grilling` and then `/implement`); Implement and Check, no
Consolidate. Medium: `/to-spec`, `/implement`, Check, `/consolidate`. Large:
`/to-tickets` added after `/to-spec`. `/to-spec` suggests `/to-tickets` when
the spec looks too large for one session; the user invokes it. The agent never
picks the level. Every change going through a spec was rejected: the flow would
be bypassed for small fixes and then ignored.

**A one-way door always gets a spec, whatever the size.** At the small level,
one appearing is stop 2 below, and the agent suggests `/to-spec`.

**Implement runs to the end and stops for four events only:** a criterion is
wrong or contradicts another; a one-way door appears that the spec does not
hold; the same failure survives two fixes; a ticket is blocked by something
outside it. Each unit ends in passing tests and a commit, with no stop. A stop
after every unit was rejected: most stops would be approved unread.

**Implement has three modes.** `/implement` runs the spec, or the conversation
at the small level. `/implement <ticket>` runs one ticket and stops. With
tickets, an orchestrated mode gives each ticket to a sub-agent; tickets with no
blocker between them run in parallel only when the user says yes, each in its
own worktree, because two agents in one directory overwrite each other.

**In the orchestrated mode each ticket is checked before its merge, and the
whole spec once at the end.** The ticket's check runs in a fresh sub-agent that
is not its author; the final check catches what only shows across tickets.
mattpocock's `implement-spec` reviews only once, at the end.

**Only the main session launches sub-agents.** It launches the implementer and
then the checker; no sub-agent spawns another, so `check` spawns none of its
own. Nesting works (observed, `harness-notes.md`); the rule stands because the
user follows every agent at one level, and because a nested launch is
asynchronous: in the test, a sub-agent handed back its report before the agent
under it had finished. The first reason recorded, that nesting was impossible,
was wrong; the user kept the rule on these grounds the same day.

**The knowledge to load is chosen and written down.** `/to-spec` proposes the
skills, MCP servers and vault notes relevant to the task (the vault through
`wiki/index.md`), not everything installed; the user confirms; the spec records
the list. Each ticket inherits it or narrows it. Implement and every check load
the list before starting, with or without sub-agents. Reason: a sub-agent sees
neither the conversation nor the skills already loaded, and the main session
loses them on compaction. At the small level `/implement` says in one line what
it loads and proceeds without asking. This happens in `to-spec`, not in
`grilling`, so `grilling` stays unchanged.

**`check` is model-invocable; the other skills of the flow are not.**
`disable-model-invocation: true` also blocks the Skill tool, and `implement`
and the checker sub-agents must call `check`. Cost: its description sits in
every session. A sub-agent running a ticket receives the path of `implement`'s
`SKILL.md` in its brief, which is how pstack's `poteto-mode` gets past the same
limit.

**The flow is a plugin of its own, `dev-flow`, with no dependencies.** It holds
only the skills the flow needs and names no other skill: what it loads comes
from the knowledge lists. This reverses `packaging.md`, which placed the
workflow in `standards-core`. Cost: when the list holds no style skill, Check
reviews with the project's tooling and the spec's criteria only.

## 2026-11-24 — what a spec contains (topic 2)

**A spec passes when a reader without the conversation can implement and check
it** from the file and the code alone. The standard is egm's, but here it is
the flow's own need, not a review's: the implementer sub-agent, the checker,
the main session after a compaction and the PR reviewer all read the spec that
way.

**The template, in this order:** Status; Problem (present tense, no solution
inside, closing with what changes for the user); Criteria; One-way doors
(door, literal shape, alternative rejected); Rejected in the conversation; Out
of scope; Assumptions (each marked confirmed by the user or not, then the open
questions); Shape (the path through modules named as in the code, marked
`exists` or `new`, and what changes underneath); Interface (what is consumed
outside the change); Test seams; Knowledge. Every section is present, and
"None — <why>" is a complete answer: a small spec stays small and an omission
is visible. From tlc: criteria with concrete values and a rule's examples
including the strong case, doors with their literal shape, assumptions with
confirmation, a shape restricted to the path and what it disturbs. From
mattpocock: test seams agreed with the user first. From egm: the bar above.

**Dropped from the sources.** User stories (topic 1). mattpocock's account of
what makes a good test, which is generic and belongs to `tdd`, and its
"Further notes", a catch-all. tlc's EARS keywords, which mostly serve its
validators; what they expose, a missing "if" case, is now a question of the
spec review below. tlc's slices, which belong to tickets (topic 3); its
captures and differences from a binding design, because such work is rare for
the user; its mandatory diagrams (a mermaid diagram only when the path
branches or stored data changes). egm's risks section: a failure mode becomes
an "If" criterion, a limit an out-of-scope row, unverified external behaviour
an unconfirmed assumption. Cost: no single list of risks.

**Criteria, one-way doors and out of scope bind; Shape, Interface and Test
seams are the plan.** Implement stops on the first three and Check verifies
them. Implement may depart from the plan without stopping, and corrects the
section in the same commit, so Check and the PR review never read a stale
plan (tlc's rule).

**Criteria and doors are numbered once and never renumbered,** because tickets
and check reports cite them.

**Modules are named as in the code; no file paths, no line numbers.**
mattpocock bans paths because they go stale; egm's drift report wants anchors
in the code. A module's name serves whichever fate topic 7 picks for the spec.
Literal code appears only as a door's shape or a prototype's snippet.

**Headings are in English and fixed; prose follows the project.** Agents find
sections by heading.

**The spec is `docs/specs/<slug>/spec.md`, committed, with its tickets beside
it.** It stays visible to search and fits every fate in topic 7: deleted in
the consolidating commit, kept and checked for drift, or kept as a dated
record. `.specs/` (tlc) was rejected: it suits only a spec that dies, and a
hidden folder may be skipped by the agent's search (unverified).

**The approval is written into the file.** `**Status:** draft` until the user
approves, then `approved YYYY-MM-DD — user: "<their words>"`; never written
without words the user gave. The chat does not survive a compaction and a
sub-agent never saw it. `/implement` asks before running a spec still in
draft; that is a check before the run, not a fifth stop. Later states belong
to topic 7.

**A fresh sub-agent reviews every spec before the user sees it.** `/to-spec`
launches one reviewer with the spec and the repository, without the
conversation, and asks four questions: what it would have to guess to
implement; which criterion no test could decide; which criteria contradict
each other; which one-way door is missing. It reports material findings only,
or nothing (egm-lite's contract). `/to-spec` fixes what is factual, turns what
is the user's decision into a question, and presents the spec with the
findings: still one stop for the user. Reason: the flow already depends on
fresh readers, and a gap is cheaper to close here than at Implement's first
stop. The launch is from the main session, as topic 1 requires. egm's
five-stage, multi-lens review was rejected as too heavy for every spec; it
gives "a lot of feedback by design".

**Alternatives are required for each one-way door and recorded for every
approach the user rejected in the conversation; never invented.** A
reversible choice is settled in the diff, and a rule demanding alternatives
for everything produces straw men (egm demands them for the whole design).
Rejected approaches are recorded because the implementer never saw the
conversation and would propose them again. A door's row is what an ADR needs
(topic 7).

**Assumed from open topics, until they close:** the Knowledge section lists one
item per line, with its kind, its exact name or path and why the task needs it
(topic 5); each criterion is an observable claim a test can decide, and
whether it carries a proof line is topic 6's; tickets cite criteria by number
and carry their own Knowledge section, and the spec has no slices (topic 3).

**Premises the template rests on, confirmed by the user:** no script validates
the format; UI work with a binding design is rare; the project has tests, or a
place where they enter; a spec is short enough to read whole; it is committed.

**Chosen while writing `to-spec`, not discussed; the user may reverse any.**
The seams, the knowledge list and the open decisions go to the user in one
message before the spec is written, so the run has two stops: that one and
the approval. `to-spec` loads the confirmed list itself before writing, so the
Shape is written with it. An item that cannot be found is reported and marked
`(not found)`. Running `/to-spec` on an existing folder revises that spec in
place: numbers kept, a dropped criterion struck through with its reason,
status back to `draft`. The review runs once per `/to-spec` run; changes the
user asks for at the approval stop are applied without a second review. On
approval the spec folder is committed on its own. Doors are numbered `D1`,
`D2`. The reviewer is a `general-purpose` sub-agent, and its third question
also asks about criteria that contradict the code. The vault's path is
written into the skill, provisionally (topic 5). The MIT notice sits in
`skills/to-spec/LICENSE`, provisionally (topic 4).

## 2026-11-25 — a project's glossary and ADRs (part of topic 7)

**A project's glossary and ADRs follow mattpocock's `domain-modeling`:**
`GLOSSARY.md` at the repository root and `docs/adr/NNNN-<slug>.md`, one
context unless the repository is a monorepo (then `GLOSSARY-MAP.md`), each
file created only when there is something to write, in that skill's formats
(`sources/mattpocock/domain-modeling.*.md`). An ADR can be one paragraph;
status and considered options are optional sections. Reason: the skills
already in use read and write this layout, and it can be adjusted later in a
copy of the skill (user). Consequence: `/grill-with-docs` can be used in a
project from now on.

**Still open in topic 7:** the rest of a project's `docs/` (architecture,
roadmap), the fate of the spec, and how the spec's one-way doors meet these
ADRs. `domain-modeling` writes an ADR during the interview and only when a
decision is hard to reverse, surprising without context and a real trade-off,
so not every one-way door earns one; the flow's `/consolidate` was to write
one per door. What goes to the vault stays in topic 8.

## 2026-11-25 — what is left of the mattpocock dependency (topic 4)

**`mattpocock-skills` is uninstalled.** The user's call: no upstream release
changes the flow without the user choosing, and the descriptions of the
skills not copied leave every session (11 model-invocable descriptions from
the plugin, 4 from the copies). Lost: upstream changes, compared by hand
(below), and the other skills its manifest exposes (27 in all; topic 4's "38"
counted folders outside the manifest). Done the same day at user scope, in one
step with linking `dev-flow` into `~/.claude/skills/`, so no copy was listed
twice under two names. A first version of this entry made the uninstall wait
for `dev-flow`'s own `to-tickets` and `implement`; the user moved it forward,
and the plugin's flow skills were copied as they are instead (below). The
local-scope 1.2.3 install for `~/coding/diario_antigo` stays, untouched.

**Upstream is a clone at `~/coding/mattpocock-skills`,** outside this
repository because the clone carries its own `CLAUDE.md` and `AGENTS.md`. It is
what a new release is compared against, and where a skill not copied is taken
from when needed.

**Copied verbatim into `dev-flow`: `grilling`, `grill-me`, `grill-with-docs`,
`domain-modeling`, `tdd`, `codebase-design`.** Only what the flow uses.
`grill-with-docs` calls `grilling` and `domain-modeling`, and `grill-me` calls
`grilling`. `domain-modeling` holds the glossary and ADR layout (2026-11-25,
topic 7). `tdd` is what mattpocock's `implement` and `implement-spec` call at
each seam, so the user has used it through them. `tdd` tells the agent to
call `codebase-design`, so that comes too. It is unchanged although its
triggers overlap `design-patterns` (a module's interface, where a seam goes)
and its vocabulary, deep modules, is not the user's; the user chose two design
vocabularies over editing `tdd`. Each copy keeps its name, so the names the
copies call each other by still resolve. `tdd`'s mention of `code-review` now
reaches Claude Code's built-in skill of that name.

**Also copied verbatim, provisionally: `to-tickets`, `implement`,
`implement-spec`, `setup-matt-pocock-skills`.** The user works with the first
three and wanted them kept, to be edited as topics 3 and 6 close; the fourth
is what they send the user to when a project has no tracker configured. All
four are user-invoked, so they cost no context. Until edited they keep the
plugin's behaviour: tickets under `.scratch/<feature>/issues/`, not beside the
spec (topic 2); `implement` and `implement-spec` call `code-review`, which is
now Claude Code's built-in. `implement-spec` and `setup-matt-pocock-skills`
leave when `implement` gains its orchestrated mode and `to-tickets` writes
beside the spec. This adds to topic 1, where `implement-spec` was never to be
copied.

**Not copied: `diagnosing-bugs`, `prototype`, `research`,** which the user has
never used. This reverses topic 1's "used unchanged from the plugin" for these
three; copying one later is one folder from upstream. Nor `code-review`, `pr`,
`handoff`, `wizard`, `writing-for-agents` or the rest, also never used.

**A branch with no spec is reviewed with Claude Code's built-in
`/code-review`.** Consequence for topic 6: calling mattpocock's `code-review`
with a `CODING_STANDARDS.md` in place of `check` would now mean copying it
back, edited, since it sends the user to `/setup-matt-pocock-skills` when no
tracker is configured.

**The copies live in `dev-flow`, not in a plugin of their own.** There are
two kinds of plugin: process (`dev-flow`: the flow and the tools it uses) and
standards (`standards-core` and one per language), which the flow pulls
through the knowledge list. The flow uses every copy, so a separate plugin
would only be switched on and off together with `dev-flow`, and the origin is
already marked per skill (below). This adds to 2026-11-24: `dev-flow` holds the
flow's skills and the copies they use. Its own skills still name no other
skill; the copies call each other inside the plugin.

**The MIT notice is a `LICENSE` beside each copied `SKILL.md`,** headed by its
origin: mattpocock-skills 1.3.1, commit `49dd158`, and whether the copy is
verbatim or edited. `to-spec`'s `LICENSE` stays where it was, no longer
provisional, and gained the commit. A new release is compared with the copies
by hand, when the user wants, starting from those headers; no script. A
verbatim copy that is later edited has its header changed to say so.

## 2026-11-30 — the flow and the knowledge stay in separate plugins

**One plugin holds the flow; specialist plugins hold only knowledge.** A
plugin for a language, a framework or a field such as backend never carries a
spec flow of its own, nor the flow's skills or agents; `dev-flow` pulls what a
task needs through the knowledge list (topic 5). Reasons: real work crosses
specialties, and two embedded flows would compete for one task with neither
knowing the other; N copies of the flow drift apart, and `check`, `consolidate`
and the PR review would read specs of different shapes; the flow changes when
the way of working changes, knowledge when a technology does. What a
specialist adds to a spec (a migration criterion when stored data changes, an
API contract) is knowledge, and the template's Criteria, One-way doors and
Interface already receive it. A second flow plugin is justified only by a
different process, such as infrastructure's plan, approval and apply, and it
carries no knowledge either. Recommended in the topic 4 conversation; accepted
by the user.

**Where TDD and clean code fall, by earlier decisions.** The TDD process (red,
then green, at the seams the spec agreed, through the public interface) is
part of the flow: `tdd` in `dev-flow` (2026-11-25). Design and clean code that
name no language construct are defined once, in `standards-core`
(`design-patterns`, 2026-11-16), because they apply outside the flow too: a fix
with no spec, a review. A language or framework skill only spells them: how a
test is written in that language (`python-style` §11), the construct for each
design form (invariant 7). No specialist plugin defines its own TDD or clean
code. One tension: the copied `tdd` also carries generic advice on good tests
and mocking (`tests.md`, `mocking.md`), which by this cut is standard rather
than process; it stays with the verbatim copy until `tdd` is edited.

**What a knowledge plugin owes the flow:** a description specific enough for
`/to-spec` to propose it for a task, and a review section `check` can apply.
`python-style` has both. To be written down in topics 5 and 6.

## 2026-12-01 — how large work is cut into tickets (part of topic 3)

From discussions the user brought (`topics.md`, source **discussions**): Matt
Pocock's post sizes `/to-tickets` by dividing the estimated tokens by 150k; its
comments answered that the ceiling changes with every model (400k and 500k
were reported), that an upfront token estimate is the weakest input, and that
a slice is best cut where something other than the agent can verify it.

**A ticket ends at a verification point.** It is a set of the spec's criteria
whose tests, together, close one behaviour end to end. Neither a token budget
nor an effort estimate draws the line: a budget measures the model, not the
work, and changes with each model. A ticket is the unit of one context window:
the criteria of a ticket share a window, and each ticket starts a fresh one.

**Criteria are grouped, not split, by default.** Criteria that pass through the
same modules of the Shape stay in one ticket. A group is split off only when it
shares no code with the rest and can run in parallel, or after an overflow
(below). Splitting makes the next agent read the same code again, and a ticket
that needs another's context pays for it twice. Rejected: the smallest
verifiable slice by default.

**No token number, measured or fixed; a ticket that overflows is split while
it runs.** A ticket overflows when its implementer's context is compacted or
runs out. The implementer stops at its last green commit and hands back the
criteria still open; the main session writes a ticket for the remainder,
blocked by what is done, and launches a fresh implementer. The user is not
asked: a ticket's size is plan and binds nothing. Each commit names the
criteria it delivers, so the remainder can be read from git when an
implementer ends without a report. A remainder of one criterion that overflows
again stops for the user; this adds a fifth event to the four that stop
Implement (topic 1). Compaction is a late signal, since quality drops before
it; the ticket's check, in a fresh sub-agent before the merge, is what catches
that. A wide refactor is still sequenced as expand, migrate, contract before
it starts. Rejected: measuring the context a ticket consumes and writing a
ceiling down (recommended; the user declined to size work by tokens at all);
150k or 500k fixed in the skill; asking the user at each re-split; carrying on
in the compacted context.

**At the medium level a compaction does not stop `/implement`.** The session
reloads the spec and its knowledge list and resumes from the last green
commit: the spec was written to be read by the main session after a compaction
(topic 2). Rejected: stopping to suggest `/to-tickets` for the criteria left.

**Two specs only for two problems.** `/to-spec` suggests separate specs when
the Problem holds two independent answers to "what changes for the user"; one
problem stays one spec, however long. It suggests `/to-tickets` when the
criteria fall into groups that share no code and can run in parallel, or when
the spec looks too large for one session (topic 1), judged without a token
number. The size of the diff the user reviews is left to how tickets merge
(topic 3, still open). Rejected: splitting a spec because it is long. Read
later, two halves of one problem are worse than one spec: a door both rely on
has no single home, and the second spec's Shape rests on the first one's plan,
not on code.

**The breakdown has one stop and no fresh reviewer.** `/to-tickets` shows the
list, with each ticket's criteria and blockers, and the user approves or
adjusts it. Granularity and blocking edges are the user's call and cheap to
read; tickets drawn from the criteria by module are mostly mechanical, so a
reviewer would add little, and each extra gate is one more the user approves
unread (topic 1's reason for not stopping after every unit). Rejected: the
spec's fresh review; no stop at all.

## 2026-12-01 — tickets, commits and the orchestrated mode (topic 3, closed)

The second round of topic 3; the user took every recommendation. The facts it
rests on (worktrees, git) are in `harness-notes.md`, checked the same day.

**The ticket template.** `docs/specs/<slug>/<NN>-<ticket-slug>.md`, titled
`<NN>: <Title>`, with `Status`, `Blocked by` (each blocker with why),
`Delivers` (criteria by number) and `Modules` (from the Shape), then
`## What to build` ending at its verification point, `## Knowledge` and
`## Notes`, which the implementer fills in its last commit. Criteria are cited,
never copied: the spec is the one place a criterion is written, and `/to-spec`
may revise it (topic 2's assumption, now decided). `Modules` lets the user
judge the grouping and shows which tickets can run in parallel. `Notes` is
what the user's own tickets in `diario_antigo` already carried as
`## Comments`: departures declared, what was left to the next ticket.
Rejected: the same without `Modules` and `Notes`; each criterion's text
copied under its number.

**A ticket may deliver no criterion.** This refines "a set of the spec's
criteria" (first round), which left no place for the expand and migrate steps
of a wide refactor, kept by that round, nor for a prefactor. Such a ticket says
`Delivers: none — <prefactor | expand | migrate>`, and its verification point
is the full suite staying green. By the grouping rule a prefactor goes inside
the first ticket that needs it, and stands alone only when it unblocks tickets
that run in parallel.

**A commit names its criteria in git trailers:** `Spec: <slug>`, `Ticket: <NN>`
when there are tickets, and `Criteria: <n>, <n>`, in the message's last block
beside `Co-Authored-By`, with no blank line inside it. `Criteria:` lists the
criteria whose test first passes in that commit, and is absent when none does.
Subject and body follow the project's convention. The user already wrote a
`Ticket:` trailer in `diario_antigo`. Measured on git 2.56 (`harness-notes.md`):
`%(trailers:key=Criteria,…)` reads them, and a blank line before
`Co-Authored-By` makes git ignore them. Rejected: criteria in the subject
(clashes with a Conventional Commits scope); in prose (not reliably filtered).

**The remainder of an overflowed ticket is `<NN>b`:** `<NN>b-<same slug>.md`,
titled `<NN>b: <title> (rest)`, then `c`, `d`. The original keeps in
`Delivers` what it delivered and gets `Status: split → <NN>b`. The rule that a
ticket blocked by `<NN>` waits for its remainders lives in `implement`, so no
other file changes and the numbering keeps the dependency order. Rejected: the
next free number, with every dependent ticket edited; reopening the original
in place.

**The remainder continues on the same ticket branch.** A fresh implementer
picks up `spec/<slug>-<NN>` at its last green commit; one review and one merge
cover a ticket and its remainders, and nothing partial reaches the integration
branch. Rejected: reviewing and merging the done part first and branching the
remainder from the integration tip, one more review and merge per overflow.

**The Knowledge section is never empty:** `Inherits the spec's list.`, or the
narrowed list in the spec's format. An empty section reads as an omission
(topic 2: every section is present), and a copy drifts when `/to-spec` revises
the list. A ticket only narrows (2026-11-24); an item the spec lacks is raised
at the breakdown stop and added to the spec. Rejected: an empty section
meaning inherit; every ticket copying the list.

**Branches.** The orchestrated mode creates `spec/<slug>` from the commit that
holds the spec and its tickets. Each ticket works on `spec/<slug>-<NN>`, from
its tip, in the main checkout when tickets run in sequence and in a worktree
when they run in parallel; git refuses `spec/<slug>/<NN>` beside
`spec/<slug>`. A sub-agent's worktree starts on the remote's default branch,
not on the session's HEAD, so the implementer creates its branch from the
integration tip itself. At the end the session reports the branch and neither
pushes nor opens a pull request: `gh` is not installed, and both are the
user's. Rejected: the current branch as the integration branch; tickets
merged straight into the current branch.

**The main session merges with `--no-ff`, after the ticket's review.** One
merge commit per ticket, so `git log --first-parent` lists the tickets and
`git diff <merge>^1 <merge>` shows one ticket's diff. Before handing back, the
implementer merges the integration tip into its branch and runs the full
suite, so the merge is nearly always clean and one command; a merger sub-agent
per ticket (mattpocock's `implement-spec`) does not pay for itself. Rejected:
`--ff-only`, which groups tickets only by trailer; a merger sub-agent.

**On a conflict the ticket goes back to its implementer.** The main session
aborts the merge and sends the ticket back through `SendMessage`, or to a fresh
implementer if that one overflowed; it merges the tip, resolves and runs the
full suite. The ticket is not reviewed again; the final review covers what
crosses tickets. A resolution that changes what another ticket's criterion
asserts is stop 1. Rejected: the main session resolving; every conflict
stopping for the user.

**One pull request per spec, reviewed ticket by ticket.** The final report
lists one line per ticket and how to see each one's diff. The final review
runs once over the whole, and a change asked for in review does not cascade
through stacked PRs. Work that can be accepted on its own is usually a second
problem, so a second spec (first round). This closes "the size of the diff the
user reviews", left to this round. Rejected: PR boundaries approved at the
breakdown, stacked (the final review splits, the base branch holds part of a
spec, every review change rebases the PRs above); one PR per ticket.

**`/implement <ticket>` expects a fresh session and does not require one.**
When the conversation already holds other work, it says so in one line and
goes on; `/to-tickets` ends by suggesting `/clear` before `/implement`.
Rejected: stopping until the user clears; saying nothing. Stated with the
recommendation and not objected to: when the session is compacted while
running one ticket, it writes the remainder and stops, suggesting `/clear` and
`/implement <slug> <NN>b`, since the first round rejected carrying on in the
compacted context.

**Edited now: `to-tickets` and `implement`. Deleted: `implement-spec` and
`setup-matt-pocock-skills`,** with their links in `~/.claude/skills/`, as
2026-11-25 planned once `implement` had the orchestrated mode and `to-tickets`
wrote beside the spec. `implement` holds four modes: the conversation, a spec,
one ticket, and orchestrated. From `implement-spec` it kept the integration
branch, a worktree per parallel ticket, the frontier, context pointers in the
brief, and the implementer merging the integration tip before reporting. It
dropped the exploration sub-agent (the spec's Shape and knowledge list do its
job), the merger sub-agent, maximum concurrency without asking, the draft PR
and the tracker. `to-tickets` dropped the tracker and its triage labels, and
the shared integration branch for migrate batches that cannot stay green one
at a time: they are one ticket.

**Until `check` exists, Claude Code's built-in `code-review` stands in for
it,** as in the verbatim copies: the main session runs it on each ticket's
branch before the merge and on the integration branch at the end; in the
other modes the session runs it at the end. It sits in a section of
`implement` marked provisional, which topic 6 replaces. A temporary departure
from topic 1: outside the orchestrated mode the reviewer is the author, and it
does not verify the criteria. It runs in the main session because its own
description says its higher levels start reviewer sub-agents, which would
nest inside a checker sub-agent. Rejected: a provisional checker brief, which
anticipates topic 6; editing only `to-tickets`, since the verbatim `implement`
and `implement-spec` look for tickets under `.scratch/` and no large work
would run until topic 6.

**Chosen while writing, not discussed; the user may reverse any.**
`to-tickets` asks before cutting a spec still in `draft`, as `/implement` does,
and commits the ticket files on their own. Every criterion lands in exactly
one ticket. A remainder's `Blocked by` reads `None — continues <NN> on its
branch`. An implementer reads the `## Notes` of the tickets that block its
own. In the orchestrated mode the parallel question is asked once per run; a
stop from one implementer lets the running ones finish and launches nothing
new; review findings go back to the ticket's implementer through
`SendMessage`; after its own compaction the main session rebuilds the state
from the tickets on `spec/<slug>` and `git worktree list`. The implementer
hands back a fixed seven-line block. Both skills gained `argument-hint`, and
lost the `agents/openai.yaml` of the verbatim copy, as `to-spec` did. Not
built: `implement` suggesting `/consolidate` (topic 1), until `consolidate`
exists (topic 7).

## 2026-12-01 — the flow's own skills take a `flow-` prefix

**`to-spec`, `to-tickets` and `implement` are renamed `flow-spec`,
`flow-tickets` and `flow-implement`; `check` and `consolidate` will be
`flow-check` and `flow-consolidate`.** Raised by the user once topic 3 closed:
a skill with mattpocock's name and different behaviour misleads whoever knows
the original, and someone with both plugins should not fear that one hides the
other. It already happened: in `diario_antigo`, where mattpocock 1.2.3 is
installed at local scope, the bare `/to-tickets` and `/implement` had become
the user's edited skills (a skill in `~/.claude/skills/` takes the bare name
from a plugin's; `harness-notes.md`), while that project's tickets live under
`.scratch/`. The prefix also lists the whole flow when the user types `/flow`.
Generic bare names such as `check` or `plan` were avoided: they collide more
easily with other plugins and with Claude Code's own skills. Recommended in the
conversation; the user approved the names. The folders, the `name:` fields,
the references between the three skills and the links in `~/.claude/skills/`
changed the same day.

**The six verbatim copies keep mattpocock's names.** They are identical to the
originals, so one hiding the other changes nothing; they call each other by
name (`grill-with-docs` and `grill-me` call `grilling`, `tdd` calls
`codebase-design`), so renaming them would mean editing them and comparing
them with upstream through the noise. This keeps the reason of 2026-11-25
("each copy keeps its name") for the copies, and drops it for the skills that
were never verbatim. None of the six names `to-spec`, `to-tickets` or
`implement` (checked by search), so nothing else changed.

**Earlier entries keep the names they were written with.** Read `to-spec`,
`to-tickets`, `implement`, `check` and `consolidate` above as the `flow-`
skills when they mean the user's, and as mattpocock's when they say so. Each
`LICENSE` still names the mattpocock skill its copy was derived from.

## 2026-12-01 — the knowledge the flow pulls (topic 5, closed)

The user took every recommendation. Two tests ran first, with their
transcripts read (`harness-notes.md`, Sub-agents): a sub-agent receives the
project's `CLAUDE.md`, and in auto mode it reads a vault note outside the
working directory without a prompt. Topics 1 to 3 settled that `/flow-spec`
proposes the list, the user confirms it and the spec records it; that a
ticket inherits or narrows it; and that Implement and every check load it
before starting. Nothing below reverses them.

**The list's format: one line per item, four kinds, each spelled so a reader
without the conversation finds it.** `skill` by the name the skill list
shows (`<plugin>:<skill>` for a plugin's), or the path of its `SKILL.md` when
the list lacks it; `MCP server` by the name between `mcp__` and the next `__`
in its tools; `doc` by its path from the repository's root; `vault note` by
its full path, so no reader needs to know where the vault is. The section
opens with a fixed sentence: the list is the minimum, and a skill's
description may call for more. This settles topic 2's assumption. Rejected: a
table; vault notes by a path from the vault's root, which would rest on
`~/.claude/CLAUDE.md` reaching every sub-agent (untested).

**An implementer's brief carries the list itself.** The main session resolves
it (the ticket's items, or the spec's when the ticket inherits them) and
writes it into the brief as the first instruction. The brief is not a file,
so the copy cannot drift, which was the objection to tickets copying the list
(2026-12-01); and the main session needs the resolved list to check the
loads. Rejected: the brief pointing at the ticket, as before.

**A load is confirmed from the sub-agent's transcript, not from its
account.** After each hand-back and before the review, the main session lists
the sub-agent's `Skill`, `Read` and `Bash` calls (`agent-<id>.jsonl`, found by
the id the Agent tool returns) and compares them with the brief's list; a
missing item goes back to the implementer through `SendMessage`, to load it
and revise the diff against it. It is the one evidence that does not come
from the agent being checked, and until `flow-check` exists nothing else
catches a skill that was not loaded. A session that builds itself says in one
line what it loaded. Cost: one command per ticket, tied to the transcript
format of Claude Code 2.1.333. Rejected: the account alone; transcripts read
only in topic 12's evaluations.

**A missing item never stops the work.** Only an unambiguous match is loaded
in its place, and the substitution said: the same skill name with or without
a `<plugin>:` prefix (what the switch to plugin installation, topic 13, does to
every linked skill), or a note with the same file name at exactly one place in
the vault. Anything else is reported as not loaded, in the hand-back and the
final report, and the work goes on. The agent never edits the spec's list:
the user confirmed it (topic 1) and corrects it from the report. The rename of
2026-12-01 is why matching stops there: in `diario_antigo` the old bare
`to-spec` came to open a different skill, so a name that merely resembles the
listed one can load the wrong knowledge silently. `/flow-spec` still marks an
item it cannot find `(not found)`, and now names it at the approval stop.
Rejected: no resolution, as before; a sixth stop, which would halt an
orchestrated run over a renamed skill; correcting the spec's line in the same
commit, which changes a list the user confirmed without the user seeing it.

**A vault note is context, not a rule, including for a technology with no
skill.** It enters the list as a `vault note` and the implementer reads it;
the check raises no finding from a note. What the task must obey from it
becomes a criterion, a one-way door or an assumption in the spec, since only
those bind. Reason: the vault explains and never rules (`content-map.md`); a
rule reaches a skill after three uses. Rejected: the note binding like a
skill; listing only notes that explain a skill already in the list.

**Only the vault's pointer is fixed; everything else stays in the list.**
`~/.claude/CLAUDE.md`, created with the user's approval, holds where the vault
is, what it holds, and that its own `CLAUDE.md` is the contract. Style skills
and `design-patterns` stay in each spec's list, where Implement and the check
find them; outside the flow their descriptions already load them. This
narrows topic 5's own recommendation, which put the style skills in a
`CLAUDE.md`: that would have broken topic 1's reason for the list ("what it
loads comes from the knowledge lists"), restated the skills' descriptions
(invariant 6), and sent the check outside the list for its review section.
Rejected: no fixed file; the topic's wider cut; the language and style skill
in each project's `CLAUDE.md`.

**The vault's path lives in `~/.claude/CLAUDE.md` only.** `flow-spec` now
reads "the vault your CLAUDE.md names, if it names one" and carries no path,
so `dev-flow` names none and runs for a user with no vault, and the
conversation mode of `flow-implement` now knows the vault exists.
`content-map.md` and `harness-notes.md` still name the path, as records of
this machine. Rejected: the path kept in `flow-spec`, a personal path inside a
plugin and invisible to the conversation mode.

**What a knowledge plugin owes the flow is written in
`language-skill-guide.md`, step 4,** in the two rows that already required it:
the description, by which `/flow-spec` proposes a skill, and the review
section, which `flow-check` applies. This is where 2026-11-30 said it would
be written down. What that section must hold for `flow-check` is topic 6's;
plugins that are not a language's, topic 10's. Rejected: a new invariant in
this repository's `CLAUDE.md`; a document of its own.

**Edited now: `flow-spec` and `flow-implement`; the checker waits for topic
6.** The rules above bind the checker as they bind the implementer (the brief
carries the list, the loads are read from the transcript, a missing item is
reported, a note is context), and `flow-check` is written with them. The
provisional `code-review` in `flow-implement` still loads no list, a gap
recorded in topic 6. `flow-tickets` is unchanged: a narrowed list already
uses the spec's format. Rejected: the main session loading the list before
its provisional review, since whether the built-in `code-review` applies a
loaded skill is unknown; editing nothing until topic 6.

**Chosen while writing, not discussed; the user may reverse any.** The
hand-back's `Not loaded:` line became `Knowledge:`, which also carries
substitutions (`<item>: loaded as <name>`); the block stays seven lines. The
loads are listed with one `grep` over the transcript, run on three sub-agent
transcripts of this project on 2026-12-01. A `Read` of the path, or a command
that reads it, counts as reading a doc or note.

The user also asked for a setup that leaves `CLAUDE.md` and the plugin's other
base files configured beforehand; it is topic 14.

## 2026-12-01 — a setup for the flow's base files (topic 14, closed)

Raised by the user when topic 5 closed, and settled in the same conversation
at their request; the user took every recommendation and added the remark on
vaults below. Two facts were measured first (`harness-notes.md`, Sub-agents):
reading the vault asks in the default (`manual`) permission mode, and the
vault in `permissions.additionalDirectories` removes the prompt for the
session and its sub-agents; and `url2kindle` still has no git, while no skill
of the flow checked for it.

**`flow-setup`, one user-invoked skill in `dev-flow`, writes what the flow
relies on outside its plugin.** Each step looks at what exists, shows what it
would write, and writes only on the user's yes; a step already satisfied is
skipped in one line, so it can run again. The machine steps always run, the
project steps on the current directory. Reason: `dev-flow` names no path
(topic 5), so the user's paths have to be asked for and written somewhere,
and files outside a repository are written only with the user's yes. Rejected:
a script, which can neither ask for a path nor add to an existing `CLAUDE.md`;
a command with a `machine` or `project` argument; two skills.

**Each topic that closes adds or adjusts the step its outcome needs outside
the plugin,** at the user's request: the setup is built now and grows with
the topics. The rule is in `topics.md`'s closing line, and topics 7, 8, 9 and
13 carry what they will add or must not.

**The first version has three steps:** the vault pointer in
`~/.claude/CLAUDE.md`; each vault's absolute path in
`permissions.additionalDirectories` of `~/.claude/settings.json`, added to
the list and never replacing the file; and, in a project, git, with
`git init` offered and the first commit left to the user. Every mode of
`flow-implement` commits each unit. Rejected: the machine steps only; the
pointer only.

**The flow no longer assumes a vault's layout; it reads the vault's contract
file.** The user's remark: later vaults may be structured differently, and an
`AGENTS.md` inside a vault lets the model learn its layout and write to it
accordingly. So the pointer names, for each vault, its path, what it holds in
a few words and its contract file (`AGENTS.md` or `CLAUDE.md` at its root),
and tells every session to read that file before reading or writing the
vault; it may name several vaults. `flow-spec` finds notes "as that vault's
contract file says", no longer "through the vault's `wiki/index.md`", which
refines topic 5's entry above. The setup leaves out a vault with no contract
file, since an agent could not tell where a note belongs. The `Software`
vault's contract stays its `CLAUDE.md`; nothing in the vault changed.

**Plugins stay out of the setup.** It runs from inside `dev-flow` and cannot
install itself, and naming the other plugins would break topic 1's rule that
`dev-flow` names no other skill. The switch from links to plugin installation
stays with topic 13, which may add a step that names none. Rejected: listing
the installed marketplaces' plugins at run time and asking which to install.

**Chosen while writing, not discussed; the user may reverse any.** The
pointer's block and its heading, `# Knowledge vaults`. A vault with both
contract files: the user picks one. The project steps skip the home directory
and a directory with no code. `jq empty` checks that `settings.json` still
parses. `flow-spec` says in one line that `/flow-setup` adds a vault when
`~/.claude/CLAUDE.md` names none; `flow-implement` stops before starting
outside a git repository and suggests `/flow-setup`, a check before the run,
like the draft status, not a stop. The hand-written `~/.claude/CLAUDE.md` of
topic 5 was left as it is, so that the first `/flow-setup` run is the skill's
test: it should offer to replace that text with the block. `dev-flow`'s
description, in its `plugin.json` and in the marketplace, still named
`to-spec`, `implement-spec` and `setup-matt-pocock-skills`; both were
rewritten, and the plugin went to 0.2.0.

## 2026-12-02 — the check (topic 6, closed)

The user took every recommendation. One fact was measured first
(`harness-notes.md`, Skills): Claude Code's built-in `code-review`, run at
`low` through `claude -p` on a scratch repository with a bug planted in each
place it could look, launched one `general-purpose` sub-agent even at that
level. The sub-agent read only `git diff` of the range as given, flagged at
most four runtime bugs visible in a hunk, skipped test hunks, and loaded no
skill and read no spec. It found the bug inside the range and none outside
it, for US$ 0.12 at list price. Topics 1, 2, 3 and 5 settled that
`flow-check` is model-invocable, replaces `code-review` in the flow, is
called at the end at every level, runs per ticket in a fresh sub-agent before
the merge and once on the whole spec, launches no sub-agent, verifies
Criteria, One-way doors and Out of scope, and loads its knowledge as the
implementer does. Nothing below reverses them.

**`flow-check` is written; no `code-review` stands in for it.** It does what
neither does: it verifies the spec's binding sections, runs the project's
tests and tools, judges each criterion's test, and applies the review section
of each style skill in the knowledge list. The built-in reads no spec and
loads no skill (measured). mattpocock's launches two sub-agents of its own,
so it could run only in the main session, never as a ticket's checker, and
it runs nothing. This keeps 2026-11-24's "New: `check`". The provisional
section of `flow-implement` (2026-12-01) is gone, and the built-in with it; a
branch with no spec is still reviewed with the built-in (2026-11-25).
`CODING_STANDARDS.md` has no role in the flow: style skills reach the check
through the knowledge list (topic 5). Rejected: the built-in with a
`CODING_STANDARDS.md`; mattpocock's copied back and edited; `flow-check` plus
the built-in as an extra bug pass, which would give two reports in two
vocabularies.

**A fresh checker sub-agent checks in every mode, the conversation included.**
The main session launches it once the last unit is committed, as topic 1
requires. The author never judges its own work, and at the end the session's
context is at its fullest. This ends the temporary departure of 2026-12-01,
where the author reviewed outside the orchestrated mode. In the conversation
mode the brief's `Intent` lines, written by the session from what the
conversation settled, stand in for criteria. Rejected: the session itself at
the small level; the session itself outside the orchestrated mode.

**One procedure, two scopes.** A ticket's check covers its `Delivers`, the
doors and out of scope over its diff, and a review of its diff. The whole
check covers every criterion linked to a commit by its `Criteria:` trailer,
the suite and tools at the integration tip, doors and out of scope over the
whole diff, what crosses tickets (the same logic written twice, a later
ticket undoing an earlier one's criterion), and, line by line, only the merge
resolutions, which no ticket's check saw: `git show --cc` prints a merge's
resolution and nothing for a clean merge (measured, `harness-notes.md`, Git).
With no tickets the whole check is the only one, and reads everything.
Rejected: the final check repeating the whole procedure; the final check
reading nothing.

**No proof line in the spec.** The checker builds the criterion → test table
from the `Criteria:` trailers and the tests of each commit, and reports it.
This settles topic 2's open assumption; the spec template and `flow-tickets`'
"What to build" are unchanged. The one who judges a test is the one who
finds it, so no claim of the author's stands between them, and the checker
reads the test anyway. Rejected: the implementer
writing `Proof: <command>` under each criterion (the binding section edited
in every commit, parallel tickets editing one file); `/flow-spec` writing a
proof before the code exists, as tlc does, which could name only a seam.

**The checker confirms coverage and judges each test by reading it.** Each
criterion in scope needs a passing test, run alone so that a selector
matching nothing cannot pass. The checker reads it and says whether it would
fail if the criterion were false, at the criterion's values and its strong
case. A missing test, or an assertion looser than the criterion, is
`untested`. It runs the tests and edits nothing. From tlc's verifier and
pstack's `test-behavior-not-implementation`. Rejected: also breaking the code
and restoring it, and running examples of its own (tlc's full verifier),
which proves on the real artifact but edits the ticket's working copy;
coverage only.

**No gate is a script of the flow's.** The project's own commands decide: its
tests, type checker and linter, as its CI, manifest or `CLAUDE.md` run them.
A command the project lacks is reported, never invented, and a failure in a
file the change does not touch is reported as outside it. The trailer join is
one `git log` command written in the skill (measured 2026-12-01). Whether a
language skill names or ships a linter configuration for projects with none
is topic 9's. Rejected: a small script for the join; tlc's proofs file and
closing validator. Topic 2's premise that no script validates the format
holds.

**The report is a fixed block handed back in the chat, not a file.** Verdict
first (`pass`, `fail`, `stopped`), then the range and SHA, the tooling, one
line per criterion, the doors, out of scope, the findings, `Knowledge:` and
`Not verified:`. Findings carry the five labels of the style skills, plus
`spec` for a criterion wrong or contradictory, or a hard-to-reverse choice no
door holds. A `spec` finding stops for the user (topic 1: a wrong criterion
goes back to Plan). `bug`, `risk`, `untested` and `standard` go back to
whoever implemented: the implementer through `SendMessage` in the
orchestrated mode, the session in the others. The same checker then
re-checks only the fix commits, once, and a finding still raised is stop 3,
which now reads "the same failure survives two fixes, or a check's finding
survives its fix". `preference` goes only to the user. Rejected: the report
committed as `docs/specs/<slug>/check-<NN>.md` with the commit that closed
each finding (durable for the PR review, but files whose fate topic 7 has not
decided); no re-check.

**A style skill's review section holds, for `flow-check`, what
`python-style`'s already holds:** the two passes in order; the five labels,
with examples in the language's terms; a finding's form (label, `file:line`,
why in one sentence, the fix); when to load `design-patterns`; and nothing
about the flow, so the section works outside it. Written in
`language-skill-guide.md`, step 4; `python-style` is unchanged. `flow-check`
states each label in one line, because it runs with no style skill in the
list (`dev-flow` names no other skill) and a style skill runs without the
flow. The label names and their one-line meanings so live in two places: an
exception to invariant 6, kept until topic 11 decides whether the review
protocol moves to `standards-core`. Rejected: the section also naming the
language's verification commands (topic 9's); `flow-check` with no labels of
its own, which would leave a project with no style skill without a bug pass.

**`flow-setup` gains no step.** The check runs the commands the project
already has and reports what is missing; running tests needs the
permissions the implementer already needs.

**Edited now:** `flow-check` written; in `flow-implement`, the provisional
review replaced by a `Check` section and a checker brief, steps 4 and 7 of
the orchestrated mode, stop 3, and "Checking the loads", which now covers the
checker; `language-skill-guide.md`, step 4; `dev-flow` to 0.3.0. `flow-spec`,
`flow-tickets`, `flow-setup` and `python-style` are unchanged.

**Chosen while writing, not discussed; the user may reverse any.** The
checker reads the ticket's `## Notes` last and never as evidence: they are
the author's account (tlc's verifier skips the builder's handoff). A working
copy with uncommitted changes, or whose `HEAD` is not the tip, makes the
checker hand back `stopped`; the session puts it right and asks it to go on.
In the one-ticket mode, the ticket that closes the spec's last open ticket is
followed by a whole check; topic 1 named the whole check only for the
orchestrated mode, and without it tickets run one at a time would never be
checked together. Its base, and the spec mode's after a compaction, is the
parent of the first commit whose `Spec:` trailer names the slug (measured).
Pass 2 runs only with a style skill in the list, and `flow-check` names no
skill: loading `design-patterns` is left to the style skill's review section,
which says when. A plan section the diff leaves stale is `standard`; a
tooling failure inside the change is labelled by what it shows. The brief
carries `Base:` and `Tip:` apart; the checker diffs with three dots and lists
commits with two, since the built-in's two-dot diff showed a commit made on
the base after the fork as a deleted file. Without a brief, `flow-check` asks
for the spec and the range, and refuses work the session wrote. No `LICENSE`
beside `flow-check`: no text was copied, and the ideas taken from tlc and
pstack are credited here.

## 2026-12-13 — the two typed grill commands take the `flow-` prefix

**`grill-me` and `grill-with-docs` are renamed `flow-grill` and
`flow-grill-docs`; their bodies stay verbatim.** Raised by the user: the names
point straight at mattpocock's plugin, and they are the entry to the flow, yet
`/flow` did not list them. Each is seven lines, a description and one call
(`grilling`, or `grilling` and `domain-modeling`), and nothing calls them by
name, so only the folder, the `name:` field and the `LICENSE` header changed;
the header now says "unchanged except its name". This narrows 2026-12-01's
"the six verbatim copies keep mattpocock's names" to the four the user never
types: `grilling`, `domain-modeling`, `tdd` and `codebase-design` keep theirs,
since they call each other by name and their names are generic. A copy that
is later edited is renamed then, by the 2026-12-01 rule. Rewriting the four as
the user's own was declined for now. The MIT notice stays beside every copy,
whatever its name. `dev-flow` goes to 0.4.0.

## 2026-12-13 — the `docs/` of a project, and `flow-consolidate` (topic 7, closed)

The case in front was `url2kindle` (`~/coding/html_to_epub`), whose first
spec had been delivered, merged and left in `docs/specs/`. Checked on its
disk first: every criterion of that spec has a `Criteria:` trailer on
`main`; the spec was already false of the code (its Problem in the present
of before the change, four fixtures where a fifth was in progress, the arxiv
golden rewritten after the merge); and it cited "the review" and "item 3 of
the review", which no file held, so a later review had to rebuild them and
guessed two names. Already settled, not reopened: the glossary and ADR layout
(2026-11-25); `/flow-consolidate` user-invoked, run once when the user accepts
the work, at the medium and large levels only (2026-11-24). The user answered
sixteen questions, mostly with the recommendation; the departures are said
below.

**A consolidated spec and its tickets are deleted; git is the archive.** The
consolidating commit carries `Spec: <slug>`, each ADR ends with
`git show <sha>:docs/specs/<slug>/spec.md`, and each citation of the spec
elsewhere in the repository is rewritten to point there. Reason: a spec
describes a change in the present of before it, so it stops being true of the
code the day it ships; on `url2kindle` it was false within a week. What still
holds moves to the files below. Rejected: kept as a dated record with a status
banner (ai-memory; a grep for a module returns old specs, and an agent that
skips the banner reads an old plan as current); kept as a living document
checked by a drift report (egm; rewriting each spec's Problem and Criteria
does the architecture's job twice); moved to `docs/specs/done/`.

**The Status line gains no state after `approved`.** A spec still in
`docs/specs/` is, by being there, not consolidated, and the end is its
deletion. The existing states stay as they are (`draft` and `approved` for a
spec, `open`, `done` and `split` for a ticket), which the user confirmed. An
abandoned spec also leaves through `/flow-consolidate`, with no ADR and the
reason in the commit. Rejected: `shipped`, `superseded by`, `abandoned`.

**The check's criterion → test table is not kept.** The `Criteria:` trailers
survive the deletion and rebuild it, and the criteria's text is at the commit
the ADRs cite. This settles what topic 6 left to this topic. Rejected: the
table in the architecture's Tests section; in the consolidating commit's
message.

**Beside the glossary and the ADRs, a project gets `docs/architecture.md`, the
shape that holds today, edited in place, and `docs/roadmap.md`, the work
decided and not yet specced; its commands go in its `CLAUDE.md`,** which also
points at the docs (below). `content-map.md` changed with it: the project's
`CLAUDE.md` no longer holds the architecture. The roadmap is what
`url2kindle` lacked: the work its spec deferred went to a review that lived
only in the chat. Rejected: the architecture only; the architecture inside
`CLAUDE.md`, which costs context in every session; a README per directory
(egm's `egm-bootstrap`).

**The architecture lives in the repository, not in the vault.** The user asked
whether it could go to the vault at the user's choice. It stays: `flow-check`
flags it stale (below) and the fix goes in the commit that changed the code; a
clone or a machine without the vault would lack it; the vault holds the why
that outlives one repository (topic 8). It is one file for now. The user's
concern that one file grows too large, and whether it becomes a folder, is
topic 15.

**`docs/architecture.md` has a fixed template:** one paragraph on what the
system does and where one enters it, then `Modules`, `Flow`, `Boundaries`,
`Tests` and `Constraints`. Headings in English, prose in the project's
language, modules by the name the code gives them and no file paths (topic
2's reason: paths go stale), every section present, `None — <why>` complete.
Rejected: the same with file paths; free form.

**`docs/roadmap.md` is one table in order: `Spec` (the proposed slug), `What it
resolves`, `Depends on`, `Origin`.** `/flow-consolidate` removes the shipped
spec's row and adds each Out of scope row that defers work; a row that
excludes for good stays out. A future spec is named by its slug, never by a
number: `url2kindle`'s review used "spec 1" for two different specs.
`/flow-spec` takes a roadmap row's slug for its spec, so the row can be found
when it ships. Rejected: a loose list; GitHub issues (`gh` is not installed).

**Between consolidations, `flow-check` keeps the architecture true:** a claim
of `docs/architecture.md` that the diff made false and left is `standard`,
like a stale plan section, and whoever implemented fixes it in the same cycle.
A change made without a spec is never consolidated, so nothing else would.
Rejected: `/flow-consolidate` alone; a drift report on demand (egm).

**A repository that already has code gets its whole `docs/architecture.md`
from its first consolidation,** read from the code, not only what that spec
touched: a file that covers half the code reads as if the other half did not
exist. Cost: that first run reads the whole repository. Rejected: growing
spec by spec; `flow-setup` writing it before any spec.

**A one-way door earns an ADR when it passes `domain-modeling`'s three
tests.** A door is hard to reverse and carries a real alternative by
definition, so the test left is whether a reader of the code would wonder
why. A row of Rejected in the conversation earns one by the same test, when
its rejection is not obvious. On `url2kindle`: D2 (the exception hierarchy)
and D3 (the golden's format) do, D1 (pytest as a dev dependency) does not.
This drops topic 7's earlier recommendation of one ADR per door, whose
conflict with `domain-modeling` 2026-11-25 had noted. Rejected: every door;
every door and every rejected row.

**In the flow only `/flow-consolidate` writes ADRs; the interview writes
none.** An ADR then records a decision that shipped, never one that fell
midway, and covers the doors that arose in `/flow-spec` or at Implement's
stop 2, which never passed through an interview. `flow-grill-docs` gained a
paragraph: in the interview, `domain-modeling` keeps the glossary and writes
no ADR; its description no longer promises ADRs. So that copy is no longer
verbatim: its `LICENSE` header says what changed, and its
`agents/openai.yaml` went, as the other edited copies' did (2026-12-01).
`domain-modeling` stays verbatim, so outside the flow a user who asks it for
an ADR still gets one. Rejected: the interview as the only writer, which
leaves undocumented the doors it never saw.

**An ADR that a later spec reverses leaves `docs/adr/` and is kept in
`docs/adr/superseded/`.** The user chose deletion over marking it superseded
in place, on the condition that the deleted ones stay in one place; the folder
is chosen while writing, not discussed. `/flow-consolidate` moves it with
`git mv` and adds `Superseded by ADR-<NNNN> (spec <slug>).` under its title;
the new ADR cites it. Numbers are never reused: the next one is the highest in
both folders, plus one. `domain-modeling`, verbatim, scans only `docs/adr/`,
so if a user asks it for an ADR outside the flow it may reuse the number of a
moved one. Rejected: marked superseded in place (recommended); edited in
place.

**`/flow-consolidate` also proposes glossary terms, and writes only those the
user accepts at its stop.** The user's choice, against the recommendation
that it leave the glossary to the conversation. Only terms specific to the
project, in `domain-modeling`'s glossary format. The glossary so has two
writers, `domain-modeling` in a conversation and this skill with the user's
yes; "never both" was about ADRs.

**`/flow-consolidate` stops once, before committing.** It shows each ADR, the
diff of the architecture, the roadmap and `CLAUDE.md`, the glossary terms, the
citations rewritten, each document the spec cites that is not in the
repository, and what stays only in git, with the command that reads the spec
again; it commits on the user's yes. Deleting the spec and writing an ADR
outlast the session. Rejected: writing and committing straight away.

**`flow-setup` gains a project step: a `# Project docs` block in the project's
`CLAUDE.md`** naming `GLOSSARY.md`, `docs/adr/` (with `superseded/`),
`docs/architecture.md`, `docs/roadmap.md` and `docs/specs/`, and how to find a
consolidated spec in git. The files themselves are created when something is
written in them. Reason: the project's `CLAUDE.md` reaches every session and
its sub-agents (measured in topic 5), so even a session outside the flow
finds the docs. Not an `AGENTS.md`: whether Claude Code reads one beside a
`CLAUDE.md` is still unverified (`harness-notes.md`). Rejected: empty files
from the templates; nothing in the setup. The user approved it and wants to
come back to the architecture being a single file (topic 15).

**A spec cites only what is on disk.** `flow-spec` gained the rule, and its
reviewer's first question now counts each document the spec cites that is not
in the repository. `/flow-consolidate` names such a document at its stop,
since what it held is gone with the spec. Rejected: relying on the roadmap
alone; checking only at the consolidation, which on `url2kindle` would have
come after the spec, the tickets and the merge.

**Chosen while writing, not discussed; the user may reverse any.**
`/flow-consolidate` takes the slug, runs on the current branch, and refuses a
spec with an open ticket or a criterion with no `Criteria:` trailer reachable
from `HEAD`, unless the user says the work was abandoned. Where the spec, the
ticket notes and the code disagree, it writes what the code does now. It
loads `domain-modeling` with the Skill tool for both formats; a door's
decision, shape and reason make the ADR's paragraph, its alternative the
Considered Options. When the deferred work is already listed in another
document of the repository, the roadmap row cites it, and the stop offers to
move that list into the roadmap: the conversation's question on
`url2kindle`'s review was left unanswered, so the run asks it rather than
deciding. The commands the work introduced go into the project's `CLAUDE.md`;
with none, it creates one with them and suggests `/flow-setup`. Citations of
the spec are found with `git grep` on the slug and the path. `flow-implement`
suggests `/flow-consolidate <slug>` once the whole check passes, in every mode
with a spec. No `LICENSE` beside `flow-consolidate`: no text was copied; the
spec that dies comes from the user's plan and tlc, the stale-document check
from egm's drift report, and the archive that loses nothing from ai-memory.
`dev-flow` goes to 0.5.0.

## 2026-12-13 — the architecture's files, and a spec's lessons for the vault (part of topics 15 and 8)

Asked by the user once topic 7 closed: which files make up the architecture,
what goes to the vault, what stays in the repository. The `Software` vault's
own contract already answered the last two: "Documentação de um repositório
(setup, specs, ADRs) fica no repositório; aqui entra só a lição
reaproveitável, em `raw/projects/`." The user took every recommendation.

**The architecture is one file until a section outgrows it; that section
then moves to `docs/architecture/<section>.md`, and the file keeps its heading
with one line pointing there.** Every reader still starts at one path, and only
what grew is split. `/flow-consolidate` proposes the move at its stop and never
splits on its own; `flow-check`, `flow-spec` and `flow-setup`'s block count the
section files as part of the architecture. The threshold is fixed after two or
three more projects have been measured (topic 15, narrowed to it). The first
file, `url2kindle`'s, is 79 lines and 1,781 words for eleven modules.
Rejected: a folder with one file per section from the start; a folder per area
of the system; a README per code directory with the file as a map (egm).

**What is true only of a repository stays in it; a lesson that would serve
another project goes to the vault.** What must change in the commit that
changes the code stays in the repository. A repository's architecture never
goes to the vault; a lesson drawn from it may.

**`/flow-consolidate` proposes a delivered spec's lessons at its stop, and
writes those the user accepts into the vault,** in the folder and format that
vault's contract gives for a project's lessons (`raw/projects/` in
`Software`), after the repository's commit. Committing or syncing the vault is
the user's. The skill names no vault path or folder: it reads the contract of
the vault `~/.claude/CLAUDE.md` names (topic 14). This settles two of topic 8's
questions for the medium and large levels: the lessons are drawn at the end of
Consolidate, and the agent writes them after the user's yes. Topic 8 keeps
the lessons of work never consolidated, what happens to a lesson after
`raw/projects/`, and provenance. Rejected: a separate skill run on demand
(topic 8's recommendation); leaving it all to topic 8.

**The first run's commit keeps the single file;** a later consolidation
reorganises it if the threshold calls for it.

**Chosen while writing, not discussed; the user may reverse any.** The lessons
sit in step 6 beside the glossary and the commands, one note per lesson,
saying where it was learnt and whether it was measured or only inferred; with
no vault named, one line says so. On `url2kindle` the fresh session ran
before this step existed, so its lessons were drafted by the session that
wrote the skill.

## 2026-12-13 — the flow leaves `dev-standards` for a repository of its own

**`dev-flow` now lives in `ai-dev-workflow`; `python-standard` and
`standards-core` stay in `dev-standards`.** Asked by the user: the standards
are the user's own compositions for the flow, and may be a repository apart.
Nothing in the plugins tied them: no file of `dev-flow` names `python-style`,
`design-patterns` or `standards-core`, no style skill names the flow, and
`dev-flow` declares no dependency (checked by search). It carries 2026-11-30's
cut, process in one plugin and knowledge in others, to the repositories: the
flow changes when the way of working changes, the standards when a technology
does; the flow carries the mattpocock MIT copies, the standards only the
user's work; and the flow is the part another person could use as it is.

**How it was split; chosen while applying, not discussed, and the user may
reverse any.** `ai-dev-workflow` is a clone of `dev-standards` at the topic 7
commit, so both keep the shared history; its `origin` is the GitHub
repository `ismaHenzel/ai-dev-workflow`, which already held that history.
`dev-standards` lost its `origin`, which pointed at the same repository, and
waits for a GitHub repository of its own. Each file went to the side whose
plugin it governs: `decisions.md` by entry, `topics.md` by topic (8 and 15
here, 9 to 13 there), `docs/sources/` by the topic each source is behind
(`pstack` file by file, its `LICENSE` in both), `harness-notes.md` and
`sdd-workflow.md` here, `content-map.md` and `language-skill-guide.md` there.
The marketplace here is named `ai-dev-workflow`, so the plugin is installed as
`dev-flow@ai-dev-workflow`; the standards keep the `dev-standards` marketplace
and their ids. Rejected: one repository; rewriting each history with
`git filter-repo`, which is not installed and would trim two shared commits.

**What still crosses the line.** A knowledge plugin owes the flow a
description `/flow-spec` can propose and a review section `flow-check` can
apply. That contract stays where it was written (2026-12-01), in
`dev-standards`' `language-skill-guide.md`, step 4; `flow-check` still states
the five labels in one line each (2026-12-02), now across two repositories.
Topic 11 there (what moves to `standards-core`) inherits this.

**The README credits its sources.** At the user's request, `README.md` links
each repository the flow was built from, names mattpocock's skills as the main
inspiration and the copies as copies, and says what differs: the spec
consolidated into the project's docs and then deleted, the knowledge carried
into every task, a spec kept as small as the work, and tickets only for very
large work.

## 2026-12-19 — fixes from a review of the plugin

An analysis of the whole plugin, pasted by the user, was read against the
code. The user asked for the fixes the reviewing session agreed with; what it
did not apply is listed at the end, with why.

**A failure is judged against the base, never by the file it is in.** This
reverses 2026-12-02's "a failure in a file the change does not touch is
reported as outside it". A change to one module can break a test in a file it
never touched, and since the verdict counts only findings, the check then
passed over a red suite. For each test that fails at the tip, and each
type-checker or linter error, the checker runs the same at the base in a
worktree of its own, made with `git worktree add --detach` outside the working
copy and removed before it hands back: the one exception to "change nothing".
Passing at the base makes the failure a finding; failing there too is
reported as `fails at the base too`, with no finding; not running there makes
the verdict `stopped`. The cost falls only on a check that met a failure.
Rejected: the implementer running the suite at its start and handing the
result over, which is the author's account the check never takes as
evidence; the whole suite at the base on every check.

**What the verdict rests on and could not be run makes it `stopped`:** the
suite, a criterion's test (`not run`, never `holds`), or a failing test at
the base. On `url2kindle`'s consolidation run the permissions denied
`uv run pytest` (Open, below); a checker in that state would have passed.
`flow-implement` stops for the user with the checker's `Not verified:` line
as stop 4, work blocked by something outside it, so there is no new stop and
no new verdict. A type checker or linter that cannot run goes to
`Not verified:` only. Rejected: a fourth verdict, `inconclusive`.

**Merge resolutions are read with `git show --remerge-diff`, not `--cc`.**
`--cc` prints nothing for a conflict resolved by taking one side whole,
exactly as for a clean merge, so 2026-12-02's "measured" claim held only for a
hunk resolved by hand (`harness-notes.md`, Git, corrected). `--remerge-diff`
also shows an edit a merge added that neither side had. It needs git 2.36 or
later.

**In the one-ticket mode, `**Status:** done` is committed once the check
passes.** Before, the ticket's last commit set it, ahead of the check: a
session that ended after a failed check left a ticket reading `done`, which
`/flow-consolidate` and the next ticket's session take as checked. An
implementer sub-agent still sets it in its last commit, since its branch
reaches `spec/<slug>` only through the merge after the check passes: the
orchestrated frontier already read only checked tickets. The states stay
`open`, `done` and `split` (2026-12-13). Rejected: the review's states
`in_progress`, `implemented`, `checking` and `blocked`.

**`flow-implement` and `flow-consolidate` look at the working copy before
starting.** Uncommitted changes are named and the user is asked:
`flow-implement` asks whether they belong to the work, since the checker
stops on a working copy that is not clean; `flow-consolidate` asks for them
to be committed or set aside, and its commit now adds each file by path where
it used to commit "everything". A repository with no commit yet makes
`flow-implement` ask for the first one, since the check's base is a commit;
`flow-setup`, which leaves that commit to the user (2026-12-01), now says so.
Each is a check before the run, like the draft status, not a stop.

**The spec's Test seams are the confirmation `tdd` asks for.** `tdd`, which
stays verbatim, says to confirm the seams with the user before any test.
`flow-implement` now says not to ask again. In the conversation mode it uses
the seams the conversation settled, or chooses them and names them in the line
that says what it loads. The reason is the five stops (2026-11-24); an
implementer sub-agent cannot ask anyway.

**The flow assumes the work reaches the main branch through merge commits.**
A squash merge drops the trailers and the per-ticket merges. Both READMEs say
so, and `flow-consolidate` names a squash instead of asking whether work
whose code is on the branch is in progress or abandoned. Not decided, and the
user's call: how a squash workflow would be supported, whether by
consolidating on the pull request's branch before the squash or by reading
the trailers from the branch the work was built on.

**Not applied from the review.**

- Splitting `flow-implement` into reference files. It is about 2,450 words,
  and the orchestrated mode has never run; a split waits for that run.
- Vault notes by a logical path (`ia://…`) and a required kind of knowledge.
  Both reverse 2026-12-01 without its reasons: the vault-relative path rests
  on a sub-agent receiving `~/.claude/CLAUDE.md` (untested, Open), and a
  required item would halt an orchestrated run over a renamed skill.
- Scripts for the deterministic steps. That reverses 2026-12-02's "no gate is
  a script of the flow's". The git one-liners already are deterministic;
  what they lack is a test, which `claude plugin eval` cases could give
  (topic 12, in `dev-standards`).
- The review's layout with `skills/` at the root. It would put `docs/sources/`
  inside the plugin, which `plugins/dev-flow/` already keeps out.
- GitLab CI, an Antigravity manifest and a package registry. They depend on a
  goal of distribution to teams that no topic has set.
- `/flow-status` and a report for merge requests; `/flow-reflect`, which is
  topic 8's own recommendation and waits for that topic.

Found and not fixed: a spec that `/flow-spec` revises after its tickets were
cut has no step that reconciles each ticket's `Delivers` with the criteria
struck or added. Where mattpocock-skills 1.2.3 is still installed
(`diario_antigo`), which `tdd` a bare name opens is still untried
(`harness-notes.md`).

**Chosen while writing, not discussed; the user may reverse any.** The
worktree in a folder `mktemp -d` makes, set up as the project sets up a
checkout. The labels `fails at the base too` and `not run` in the report.
`flow-tickets`' status line saying where `done` lands. In the conversation
mode, seams chosen without asking. `dev-flow` goes to 0.6.0.

## 2026-12-22 — the cost of the flow (topic 16, closed)

Raised by the user after a run on another project: about 30% of its tokens
went before Implement, each ticket re-read the same subjects, there were many reviews in between, and in a harness with many
plugins the flow loaded more than the work needed. The user accepted every
recommendation below, added that a spec and its tickets must rank what the
harness offers and have the user approve it, and asked that the last check
cover everything the spec and the tickets asked for.

**Where the tokens go.** Reckoned from the figures of `url2kindle`'s ticket 02
(`harness-notes.md`, Session transcripts and Cost), at Opus 5.5 list prices:
about US$ 7 for its implementer, of which about 48% is the context read again on each of 82
turns, 30% output and 22% cache writes. The skills it loaded are about 3%;
all it was told to load, with the spec and the documents, about 17%. Its
checker cost about half as much again, and found four bugs and a
contradiction in the spec with the suite green. So reviewing pays and
repeating it does not, and the size of a ticket weighs more than its list.
Not known: what made up the user's 30%, since no transcript of it was read.

**One check, when everything is built.** This reverses 2026-11-24 ("each
ticket is checked before its merge") and the division of 2026-12-02 between
the two scopes. The `whole` scope now finds, runs and judges the test of
every criterion, goes through every ticket (nothing open, nothing its What to
build promises missing, no criterion in no ticket), and reviews the whole
diff; before, it only confirmed that each criterion had a test, because each
ticket's check had judged it. mattpocock's `implement-spec` and tlc's
verifier also review once. The price is that an error in one ticket is found
after others are built on it, so a ticket may be marked
`**Check:** before merge` when a later one relies on a door, a stored shape
or a contract it sets. Rejected: no exception; a check per ticket with less
in it, which still pays for a fresh agent each time.

**Between tickets, a gate and no agent.** The main session runs the project's
own tests, type checker and linter on the ticket, with the output sent to a
file, and confirms that each criterion of its `Delivers` is in a trailer.
This is not 2026-12-02's rejected script of the flow's own: the commands are
the project's.

**The spec records that it was checked.** `done` on a ticket now says only
that its gate passed, so a `**Checked:** pass at <sha>, <date>` line under the
spec's status says the rest. `flow-consolidate` asks before closing a spec
without it, and `/flow-implement` on a spec already built and not checked goes
straight to the check.

**Tickets are cut at each verification point.** This reverses 2026-12-01's
"criteria are grouped, not split, by default". Its reason, that a second
implementer reads the same code again, is true and cheaper than one
implementer re-reading a context of 200k tokens on every turn; and with no
check per ticket, a cut no longer adds a review. Two groups are joined when
neither can be verified alone or both are a few lines in the same functions,
since starting an agent has a fixed cost. Still no token number, as the user
decided then; "more than about six criteria" is only a sign to look again.

**No ticket inherits the spec's list.** This reverses 2026-12-01. Each names
its own items or says `None — <why>`. The spec's sentence "the list is the
minimum, and a skill's description may call for more" is gone: with many
plugins installed it asks for excess. An item beyond the list needs a
criterion that needs it, and is reported.

**Items carry a role and are ranked.** `plan`, `implement` and `check` say who
loads an item; a `plan` item never reaches the spec's list. The ranking asks
what in the work uses the item, whether the spec could say it in a sentence
instead, whether another item already gives it, and what goes wrong without
it; what is left is `needed` or `optional`. The user sees one table with a
recommendation and what was left out, and a plain yes takes the needed. It
lives in one file, `flow-spec/knowledge.md`, which `flow-setup` reads too.

**A profile per project, `docs/flow.md`.** It holds the gate's commands, the
items the project's work usually needs, each with its role and when, and what
was left out so that it is not proposed again. `flow-setup` writes it from
what the machine has installed, ranked against what the project is made of;
`flow-spec` starts from it and proposes rows. It is a file of its own because
`CLAUDE.md` reaches every session and sub-agent, and only the flow needs it.
The spec's list stays what binds, so 2026-12-01's reason for keeping style
skills out of a `CLAUDE.md` holds, and so does its rule that the plugin names
no other plugin's skill: the names are written in the project.

**An engine with a profile, rather than a closed plugin per kind of project.**
The user asked whether a plugin that does one field end to end would serve
better. What it would bring is knowledge chosen beforehand instead of by the
model among everything installed, and the profile brings that. It would leave
the re-read context and the repeated reviews as they were, and each copy of
the flow would drift (2026-11-30, kept). A second flow is still justified by a
different process. Not measured: the same spec run through both.

**The planning starts light.** `/flow-spec` called at the end of a grill or an
exploration writes `docs/specs/<slug>/brief.md` (the request in the user's
words, decided, rejected, open, facts), suggests `/clear`, and stops; called
again with the slug, it reads the brief as the conversation. The brief is
never committed and goes when the spec is approved. It loads only `plan`
items. It sits in `flow-spec` and not in the grill commands, so that any long
conversation gets it and the copies stay as they are.

**`flow-implement` is three files.** `SKILL.md` holds the modes, the gate and
the check; `building.md` is all an implementer reads; `orchestrated.md` only
the orchestrating session. 2026-12-19 left this for after the orchestrated
mode had run, which it since has. An implementer used to read the whole
skill, about 2,650 words, for the 1,000 that concern it.

**Findings go to a fresh implementer,** in the orchestrated mode, not to the
one that built the ticket: waking that one writes its whole context to the
cache again (a sub-agent's cache lasts five minutes) and re-reads it on each
turn, and a finding already carries its file and its fix. The re-check stays
with the same checker, whose judgement is what is being closed.

**Chosen while writing, not discussed; the user may reverse any.** At most
three `implement` and two `check` items before each extra one is justified.
`/flow-tickets` suggested past about ten criteria. The gate run once before
the work, so that an old failure is not blamed on it. The checker reading the
diff by parts and leaving lock files and fixtures at their `--stat` line. A
ticket's Notes kept to a few lines and written only by the implementer, since
`flow-tickets` had put planning notes there (Open, 2026-12-21). A skill's
cache path written with `*` for the version. After a `spec` finding is
decided, the other findings fixed as on `fail`. A spec written before roles
still runs. `dev-flow` goes to 0.7.0.

## 2026-12-23 — the grill asks less, and the flow measured (topic 17, closed)

The user asked for an interview whose questions are more pertinent, that from
the second round on asks only extremely pertinent ones unless told to go
deeper, and that leaves what the model assumed written in the docs; and for
the plugin to be measured against no plugin on a medium program, with a
simulated user, and corrected by what the numbers showed. The user delegated
the decisions for the night. The method, the numbers and their limits are in
`docs/benchmark.md`; those below are from it unless another source is named.

**`grilling` is rewritten as `flow-grilling`.** This reverses 2026-12-01's
"`grilling` stays unchanged" and 2026-12-13's "rewriting the four was
declined", for this one; an edited copy is renamed, by the 2026-12-01 rule. A
question has to be the user's to decide, to fork the result, and to be one the
model could well get wrong; each states what would be built otherwise. At most
seven in round 1 and three after it, where the bar rises to "a wrong guess
would make the user reject the result"; `deep` lifts all of it. The old one
asked 26 and 27 questions in two runs, the new one 6 to 9 in six.

**What is not asked is shown and written down.** Each round lists the
assumptions the user could want otherwise, for them to overrule by number. In
the runs that surfaced most of the rules the old grill had asked about. The
first version missed one twice in four (everyone pays an equal share): it was
a premise of the request, so nothing pointed at it. The skill now has the
model look for premises, and the interviews on that request since then all
named it.

**An answer that can be read two ways is a question.** "Whoever left takes no
part in a new expense" was taken in one run as decided by the day the expense
is entered, and shown as an assumption the user accepted without noticing; in
another the grill saw it clash with an earlier answer and asked. The reviewer
marked the first reading as the worst defect of two programs. With the rule in
place, the next interview put the case to the user with an example.

**`/flow-spec` without an interview does the interview's job.** Started
straight from the request, its first message asked its questions and kept what
it was assuming for the spec's table, so two rules never came up. The message
now follows the interview's bar and format, assumptions included, and puts the
user's decisions before the test seams and the knowledge.

**An assumption has a home for as long as nobody has chosen it:**
`docs/assumptions.md`, written by `/flow-implement` for work without a spec and
by `/flow-consolidate` from a spec's table. An ADR did not fit: it records a
decision, and this is the absence of one. The brief is written by the
interview itself, in a format shared by the skills that read it
(`flow-spec/brief.md`).

**A brief is enough for one session's work.** The interview ends by suggesting
`/flow-implement`, and `/flow-spec` only when the work does not fit one
session, changes stored data or a contract others use, or needs the approval
of someone who was not there. On the second task, which had all three, the spec
cost US$ 2.77 more than the short path and gave the better program, in both
blind reviews. Through the full flow, the same request cost
US$ 5.06 and 18 minutes before any code: a spec of 51 criteria and 5,400
words, and ten tickets, for a program one session built in 19 turns. A spec
now aims for twenty criteria and 2,000 words.

**As few tickets as the work allows.** This reverses 2026-12-22's cut at each
verification point, whose reason (one implementer re-reading 200k tokens on
every turn) came from a ticket of 82 turns. The implementers measured since
took 8 to 19 turns; the smallest cost US$ 0.40, most of it reading what it
needed to start, while re-reading the context through the whole build of the
program cost US$ 0.33. A ticket is now as much as one session builds, some
3,000 lines with tests (2,700 were built with the context at 250k tokens and
no compaction); the verification point says where to cut, not when.
"More than ten criteria suggests tickets" goes for the same reason.

**The check stops.** One checker went four rounds over a quoted statement
field that spans two lines, each fix opening the next finding, and cost more
than the build. Its first pass was worth it: an open quote that silently hid
later lines was in all three programs reviewed that had had no check. So: a finding has to
be one that somebody would meet, or that loses data; the fixes are read once,
and never a third time; fixes that only add tests are left to the gate; a
question that comes up late becomes an assumption instead of a stop.

**The fixes go to a fresh checker, with a scope of its own.** This reverses
2026-12-22's "the re-check stays with the same checker". On `url2kindle`,
waking it after its cache had expired cost US$ 1.18 of a second look of
US$ 1.62.

**The checker's probes have bounds.** One wrote its own mutation run; mutants
that looped ate the machine's memory, and three background sessions were
killed. On `url2kindle` a probe of hostile inputs was what found a crash on a
damaged image, so probes stay, with a time limit, a memory limit and few cases.

**A new program ends with a README.** The first program built through the flow
was the only one without it.

**What the flow is for, after this.** Without it a medium program costs half
and takes half the time, and fails first on the same unstated rules every
time. The interview is what fixes that; the rest buys tests, commits, a second
reader and a record of what nobody chose. So the default is the short path,
and the spec is for work with stored data, a contract or more than one
session. Two tickets on work one session holds gave the best program of all,
for 40% more than building it whole and twice the time; what no session holds
was not measured.

**A missing test found by the second look goes to the report.** In that run it
opened another round, on a test for a server stopped half-way through a
request, after the race itself had been fixed.

**The benchmark runs each session in a box.** Folders of their own were not
isolation: two sessions that could not reproduce a complaint searched the
neighbouring runs, and two wrote the same script name in `/tmp`.

## 2026-12-24 — one conversation, from the interview to the code (topic 17, reopened)

The user asked why the plugin cost so much more than the others, and then for a
version that does not clear the context, with a shorter spec: "o que importa é
chegar o mais perto de um gasto eficiente, e com uma qualidade boa".

**The plugin had been tuned against the wrong opponent.** Until 0.8.1 it was
measured only against no plugin. Against Claude Code's own plan mode, on the
second program, it lost: plan mode got 57 of 57 at the first delivery in four
runs of four, for US$ 1.25 to 6; the spec path got 57 for US$ 13.39 and the
tickets 57 for US$ 18.68. Compared with one plan-mode run, the spec run spent
US$ 2.18 more on planning, 3.71 on building and 3.37 on checking, in five
contexts instead of one (eleven with tickets): each fresh session reads again
what the one before already held.

**`/flow-grill` ends in a plan, and a yes builds it there.** This reverses
2026-12-22's and 2026-12-23's "write the brief, clear, start fresh": the reason
given then, not re-reading a long conversation on every turn, cost less than
learning the code twice. The brief stays for work the user wants to build
later.

**The plan says what each entry accepts and refuses.** The rules that plan
mode's runs got right and the short path missed were in that part: a field the
request did not name, one person acting for another, somebody who lost access.

**The author looks once, hard, before the user does.** It replaces the checker
sub-agent in work planned and built in one conversation. A single self-review
took a run without the plugin from 47 to 56 of 57 for US$ 1.70; the checker
cost a third to a half of the build. The checker is offered where a mistake is
costly, and stays automatic with tickets. This narrows 2026-12-02's "the
author never checks", which holds wherever there is a checker.

**A spec is for a reader who was not there.** At most 1,300 words and fifteen
criteria, down from 2,000 and twenty; read once by its author, and by a
sub-agent only when it will be cut or handed over. Changing stored data is no
longer a reason for one: the plan covers it.

**A spec, and tickets, past some 5,000 new lines, not 3,000.** 3,000 is what
one ticket holds, so cutting pays only from two up. Not measured: the largest
work measured so far had 2,300 lines in one session, at 228 thousand tokens of
context and no compaction.

**The next benchmark is another one.** 47 of the 57 checks never failed for
anybody, and the work fits one session, so it measured the interview and not
the engineering. The new tasks, and why the old ones were set aside:
`docs/trajetoria.md` in the `coding-agent-benchmark` repository.

## 2026-12-25 — the hard look, corrected by what it missed (topic 17)

0.9.0 costs what plan mode costs, but its last look by the author let three
things through on the diary task (`benchmark.md`, "0.9.0 against plan mode").
0.9.1 changes `flow-implement/here.md` and nothing else:

- **Who can open what the work writes.** Both runs left the exported file
  readable by every user of the machine, though the diary it came from is
  encrypted. The look now asks it of every file written.
- **Three lines broken on purpose in each new module.** Of 30 planted faults
  its suite noticed 17, against 24 for plan mode's, and 11 of the 13 missed were
  in the module that draws the document: the tests saw that it ran, not
  what came out. Asking "which test fails if this line is broken?" by reading
  did not find that; breaking the line does.
- **The gate after the last edit.** The linter failed because code was written
  after the gate had run.

**This is tuning on a task that also measures it.** The three rules are general
and name nothing of the diary, but a better result there is expected and proves
little; the game is the fairer test of the three, and a new task the only
clean one.

Rejected: a checker sub-agent by default. It would likely find the same, for a
third to a half of the build.

**Measured on 2026-12-27, and still open:** the same diary through a spec, and
through a spec and tickets, cost 1.6 and 3.7 times as much and noticed 18 and 21
planted faults of 30, against 30. Both build from `building.md`, which has none of
the three rules above. To settle: whether they go there, to the checker, or to
one file all paths read.

## Open

- 0.7.0 has run only on toy projects (2026-12-22, `claude -p` with Sonnet, in
  copies of one repository of about 20 lines). Seen: a spec already built,
  with three faults planted behind a green suite (a boundary no test covers,
  a line a ticket promised and nobody wrote, a guard the second ticket undid
  together with its test), had all three found by the whole check, fixed by
  one fresh implementer and passed on the re-check. The orchestrated mode ran
  two tickets from the start, one marked `before merge`, to a recorded pass,
  with each implementer and checker loading only its ticket's items.
  `/flow-spec` and `/flow-setup` each ranked this machine's skills, proposed
  one, said what they left out and stopped. A grill, then `/flow-spec`, wrote
  the brief and stopped. `/flow-tickets` joined three small criteria into one
  ticket. Untested: all of it on a real project; whether it costs less there,
  which is the point; how the whole check copes with a diff of dozens of
  files; the ranking in a harness with many plugins; `/flow-spec` from a brief
  to an approved spec; the gate failing; tickets in parallel.
- Whether agent types of the flow's own, with fewer tools than
  `general-purpose`, would start each sub-agent smaller in a large harness
  (`harness-notes.md`, Cost). Not discussed with the user.
- `flow-check`'s worktree at the base ran once in a real check (2026-12-21,
  `url2kindle`'s ticket 02): the checker made it detached in its scratch
  folder, ran `uv run` there to compare behaviour at the base and the tip,
  and removed it. No test failed at the tip, so the rule for a failing test
  has not run. Untested: a project whose fresh worktree needs more setup
  (`node_modules`), and what that costs a check.
- Of the spec workflow's own skills, `flow-spec`, `flow-tickets`,
  `flow-implement` and `flow-check` have run in `url2kindle`: the first
  spec's tickets and checks on 2026-12-07 (session `528532f0`), and the
  second spec, `portar-o-nucleo-do-wip`, from 2026-12-19 (below). `flow-setup`
  ran there on 2026-12-22 (0.7.0): it proposed three rows for `docs/flow.md`,
  ran the suite before writing the command down, and wrote what the user
  accepted. `flow-consolidate` has run once,
  without its commit (below). Mattpocock copies sit beside
  them, and the plugin is installed (2026-12-01). `sdd-workflow.md` still describes
  the mattpocock flow, and `content-map.md` still lists a project's
  `CODING_STANDARDS.md`, which the flow no longer uses (2026-12-02).
- `flow-consolidate` ran once, on `url2kindle`'s first spec (2026-12-13), in
  a fresh `claude -p` session in a worktree, on the branch
  `consolidate/teste-de-caracterizacao-e-erros-do-pacote`, allowed to edit
  and to read git but not to commit: 61 turns, about 6½ minutes, US$ 2.73.
  It found the work delivered, loaded `domain-modeling` and read both
  formats and every module, and wrote two ADRs (D2 and D3; none for D1), a
  `docs/architecture.md` of 79 lines and 1,781 words whose figures matched
  the code where checked, a roadmap of ten rows and a `CLAUDE.md` with the
  commands. It rewrote four citations of the spec, three of them "spec 1",
  found by reading rather than by its search; named the review that was
  never saved; proposed twelve glossary terms; and stopped before its commit.
  Untested: the commit step, the abandoned path, an ADR reversed, an
  existing architecture edited in place. The run's permissions denied it
  `uv run pytest` and `pandoc --version`, so the test counts it wrote rest on
  the ticket notes.
- `flow-implement`'s orchestrated mode has run twice, its tickets in
  sequence (2026-12-07; 2026-12-21, below). `SendMessage` reaches a checker
  that has already handed back: it re-checked and handed back again
  (2026-12-22, two toy runs).
  Untested: whether the Agent tool's
  `isolation: "worktree"` applies to a `general-purpose` sub-agent (a summary
  of the docs tied it to forks); where a sub-agent's worktree goes and what
  its branch is called.
- `flow-check` has run three times on 2026-12-07 and twice on 2026-12-21.
  Each checker found every criterion's test from the trailers. On ticket 01
  it proved a test would fail by changing one character in a scratch copy of
  a golden, and passed (17 turns, 16k output tokens, about 5 minutes). On
  ticket 02 it stopped on a `spec` finding (D2 against criterion 12) and
  four bugs, each confirmed by running at the base and the tip, with the
  suite green at 107 passed (52 turns, 57k output and 8.0M cache-read
  tokens, about 14 minutes).
- `flow-grill-docs` has not run. The Skill tool reaches a plugin's skill by
  its bare name (2026-12-01), so it should reach `grilling` and
  `domain-modeling`.
- Whether a sub-agent receives `~/.claude/CLAUDE.md`, as it receives the
  project's: observed for the sub-agent the built-in `/code-review` launches
  (2026-12-02, `harness-notes.md`), not for one launched with the Agent tool.
  The vault's pointer leans on it.
- Reading a vault note asks for permission in the default (`manual`) mode and
  not in auto mode; the vault in `permissions.additionalDirectories` removes
  the prompt for the Read tool, in the session and in its sub-agents
  (`harness-notes.md`, 2026-12-01). No settings file holds it yet.
- The check of the loads from a transcript ran on 2026-12-21: the main
  session read each sub-agent's transcript before acting on its hand-back.
  `python-standard` and `standards-core` were not loaded on that machine, so
  every sub-agent read their `SKILL.md` by the cache path the spec gave, and
  said so in its `Knowledge:` line.
- Whether `design-patterns` loads when `/flow-spec` writes a spec's Shape, as its
  description says it should: untested.
- Whether an implementer sub-agent is compacted or fails when its context runs
  out, and what it sees in either case: untested. The overflow rule of
  2026-12-01 leans on it. On 2026-12-21 the ticket 02 implementer reached
  313k tokens without compacting, past the 304k at which the main session
  had compacted (`harness-notes.md`).
- Seen in the 2026-12-21 run; all three changed on 2026-12-22, and none seen
  since on a real project. A knowledge item named by its
  path in the plugin cache carries the plugin's version
  (`python-standard/0.2.0/`), so it breaks at the next version. `flow-tickets`
  wrote planning notes under a ticket's `## Notes`, the section
  `flow-implement` leaves to the implementer and `flow-check` reads as the
  author's account; the implementer added its own below them.
  `flow-implement` does not say what becomes of the other findings of a
  check `stopped` on a `spec` finding once the user has decided; in the run,
  the session sent them all to the ticket's implementer.
