---
name: flow-spec
description: Turn the current conversation into a spec at docs/specs/<slug>/spec.md, reviewed by a fresh sub-agent, for the user to approve before /flow-implement.
disable-model-invocation: true
---

# To spec

Turn what the conversation settled, and what the code shows, into a spec. The
implementer, the checker and the PR reviewer all read it without having seen
this conversation, so write for that **fresh reader**: the spec passes when
someone holding only this file and the repository can build the change and
check it.

Facts you look up in the code. Decisions you ask: scope, product behaviour, a
trade-off. What the conversation already settled you synthesize, without
asking again.

## Process

### 1. Explore

Read the code the change crosses, and, where they exist, the project's
`GLOSSARY.md`, `docs/adr/`, `docs/architecture.md` (with the section files
it points to) and `docs/roadmap.md`.
Write in the project's vocabulary and conform to its ADRs. When the work is
a row of the roadmap, take that row's slug for the spec.

Done when every module the Shape will name is one you have read, so each
`(exists)` you write is true: that module already does what the criteria will
ask of it.

### 2. Ask once, before writing

Send the user one message holding three things:

- **Test seams:** where the tests will enter. Prefer seams that already exist,
  take the highest one, and keep them few across the codebase; one is ideal.
- **Knowledge:** what the work must load, chosen for this task from four
  sources: the installed skills whose descriptions fit the languages and the
  kind of change; the MCP servers the task touches; the repository's own docs;
  the notes of each vault your CLAUDE.md names, found as that vault's contract
  file says (when it names none, say in one line that `/flow-setup` adds
  one). Written as under "Knowledge" below.
- **Open decisions:** each decision that is the user's and that the
  conversation left open, with your recommendation.

Done when the user has confirmed the seams and the list and answered every
decision. "You pick" is an answer: it becomes an assumption confirmed `y`,
with the rationale "user delegated".

### 3. Load the knowledge

Load each skill on the list with the Skill tool, and read each doc and note.
Tell the user which item you could not find, and mark it `(not found)` in the
list.

Done when every item is loaded or marked.

### 4. Write the spec

Write `docs/specs/<slug>/spec.md` from the template below, with
`**Status:** draft`. The slug is the title in kebab-case.

When that folder already exists, this run revises its spec: edit it in place,
keep every number (a dropped criterion keeps its number, struck through, with
the reason), and set the status back to `draft`.

Done when every section is present and each sentence of the request, read
again one at a time, lands on a criterion, an out-of-scope row or an open
question.

### 5. Fresh review

Launch one `general-purpose` sub-agent with the review brief below, `<path>`
filled in. Give it the brief alone: whatever it would miss without this
conversation, the implementer will miss too. Wait for its report.

Done when the report is in.

### 6. Resolve the findings

Sort each finding into one of three:

- the code or the conversation settles it: fix the spec;
- it is the user's decision: add it to the open questions, with your
  recommendation;
- it would change neither what is built nor how it is checked: set it aside,
  with one line saying why.

Done when every finding sits in one of the three.

### 7. Present and stop

Tell the user, in this order: the spec's path; each finding and what you did
with it; the open questions; the one-way doors; anything that changes stored
data or a contract someone consumes; each knowledge item marked
`(not found)`. If the spec looks too large for one session, suggest
`/flow-tickets`. Then stop: this is the user's one stop before
`/flow-implement`.

Apply the changes the user asks for and present again. The review runs once
per `/flow-spec` run.

### 8. Record the approval

Each answer to an open question goes into the spec in the turn it arrives, as
a criterion, an assumption confirmed `y` or an out-of-scope row: a compaction
keeps the file, not the chat.

When every open question is answered and the user approves, set
`**Status:** approved YYYY-MM-DD — user: "<their words>"`, quoting the message
that approved. The line holds only words the user wrote; until then the
status stays `draft`. Then commit the spec folder on its own and suggest
`/flow-implement`.

## Writing the spec

- **Every section is present.** `None — <why>` is a complete answer, so a small
  spec stays small and an omission shows.
- **Three sections bind, three are the plan.** Criteria, One-way doors and Out
  of scope bind: Implement stops when one is wrong, and Check verifies them.
  Shape, Interface and Test seams are the plan: Implement may depart from them,
  and corrects the section in the same commit.
- **A number is given once.** Criteria and doors keep their numbers for the
  life of the spec, because tickets and check reports cite them.
- **Modules go by the name the code gives them.** File paths and line numbers
  go stale; leave them to the diff. Literal code appears only as a door's
  literal shape, or as a snippet a prototype produced, marked as such.
- **Headings stay exactly as in the template, in English;** prose follows the
  project's language. Agents find sections by heading.
- **Cite only what is on disk.** Every document the spec cites is a path in
  the repository or an item of Knowledge: a review or plan that lived only in
  the conversation is gone for the implementer, the checker and the reader
  after the spec is consolidated. Save it first, or write what the spec needs
  from it into the spec.

**Criteria.**

- One observable claim per criterion, with a concrete value: a status code, a
  field, a bound, a message. A criterion you cannot imagine a test for is not
  ready.
- A rule gets examples under it, one of them the **strong case**: the
  boundary, or the input where code fitted to the obvious example breaks.
- A failure mode is a criterion of its own, opening with "If".
- A promise that something will not happen names the mechanism that enforces
  it, or becomes a one-way door.

**One-way doors.** A **one-way door** is a choice whose reversal costs more
than a refactor: a persisted schema, a contract someone consumes, a new
dependency, a backfill, a pattern the codebase does not have yet. The width,
uniqueness and nullability of a stored field count. Each door gives its
literal shape, the thing the next person copies, and the alternative rejected
with what ruled it out. `Rejected in the conversation` holds the approaches the
user turned down that are not doors, with the user's reason. Both record only
alternatives that were really weighed.

**Risks** go where they can be acted on: a failure mode becomes an "If"
criterion, a limit an out-of-scope row, behaviour of an external system you
could not verify an assumption marked `n`.

**Assumptions** are choices you made without asking and facts you could not
verify. `y` means the user said so in the conversation.

**Shape** is the path, one line per hop, through modules marked `(exists)` or
`(new)`; where a new module goes is the implementer's call. Add a mermaid
diagram when the path branches or fans out, or when stored data changes.

**Knowledge** is one item per line: its kind, its exact name or path, and why
this task needs it. Each kind is spelled so a reader without this conversation
finds it:

- `skill`: the name your skill list shows, `<plugin>:<skill>` for a plugin's
  skill; for a skill absent from the list, the path of its `SKILL.md`.
- `MCP server`: the name between `mcp__` and the next `__` in its tools.
- `doc`: the path from the repository's root.
- `vault note`: the note's full path, so the reader need not know where the
  vault is.

A vault note explains; it does not bind. What the task must obey from one
becomes a criterion, a one-way door or an assumption.

## Template

```markdown
# <Title>

**Status:** draft

## Problem

<Present tense, no solution inside: what is true today that should not be,
who pays for it, what it costs.>

<One line: what is different for the user when this ships.>

## Criteria

1. <One observable claim with a concrete value.>
2. <A rule, then examples under it, one of them the strong case:>
   - <common input> → <result>; <the boundary> → <result>
3. If <unwanted condition>, <response with its concrete value>.

## One-way doors

| # | Door | Literal shape | Alternative rejected |
|---|---|---|---|
| D1 | <what> | <the literal the next person copies> | <option: what ruled it out> |

<Or:> None — <why nothing here is hard to reverse>.

## Rejected in the conversation

| Approach | Why the user rejected it |
|---|---|

<Or:> None.

## Out of scope

| Excluded | Why |
|---|---|

## Assumptions

| Assumption | Default chosen | Confirmed by the user |
|---|---|---|

Open questions: none.

## Shape

<One sentence: what this reuses instead of duplicating.>

1. <what enters> → `<module>` (exists) — <what it decides, what it hands on>
2. `<module>` (new) — <what it decides>

**Changes underneath:** <a term whose meaning changes, and who branches on it;
stored data: backfill, migrate on read, or nothing; each reader of the new
data>. Or: none.

## Interface

<What is consumed outside this change, with its errors.>
Or: None — nothing consumed outside.

## Test seams

<Where the tests enter, as agreed with the user; the existing tests to copy
from.>

## Knowledge

Load each item before starting; the list is the minimum, and a skill's
description may call for more.

- <skill | MCP server | doc | vault note> `<exact name or path>` — <why this task needs it>
```

## Review brief

```text
You are reviewing a spec before any code exists. You were not in the
conversation that produced it, and neither will be the people who implement
and check it: whatever you would have to guess, they will guess.

Read <path>, then the code it names. Your job is to read and report; leave
every file as it is.

Answer four questions:
1. What would you have to guess to implement this? Count each document the
   spec cites that is not in the repository.
2. Which criterion could no test decide?
3. Which criteria contradict each other, or the code they rely on?
4. Which hard-to-reverse choice does the change make that the "One-way doors"
   section does not hold? Hard to reverse: a stored schema, a contract someone
   consumes, a new dependency, a backfill, a pattern new to the codebase.

Report only findings that would change what gets built or how it is checked.
If there are none, reply with exactly `LGTM`. Otherwise reply with a numbered
list; each item names the question (1-4), the section or criterion number,
what is missing or wrong, and what it would cause.
```
