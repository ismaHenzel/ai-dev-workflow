---
name: flow-spec
description: Write a short spec at docs/specs/<slug>/spec.md for work that somebody outside this conversation will approve, build or check, then build it here or cut it into tickets.
argument-hint: "[slug or path of a brief]"
disable-model-invocation: true
---

# To spec

Turn what the conversation, or its brief, settled, and what the code shows,
into a spec. It is for a **reader who was not here**: whoever approves it,
builds a part of it or checks it. When nobody like that exists, the plan of
`/flow-grill` does the same job for less: say so in one line and offer it.

Facts you look up in the code. Decisions you ask: scope, product behaviour, a
trade-off. What the conversation already settled you synthesize, without
asking again.

## Process

### 1. Start from what is here

Go on in this conversation: what it read and what the user said are already
paid for. Do not write a brief or suggest `/clear`.

- The conversation holds a plan the user corrected (`/flow-grill`): the spec
  is that plan plus what a stranger needs. Skip to step 4.
- The argument names a brief (`docs/specs/<slug>/brief.md`): read it. What it
  lists as decided the user decided; what it lists as assumed they did not.

### 2. Explore

Read the code the change crosses that this conversation has not read, and,
where they exist, the project's `GLOSSARY.md`, `docs/flow.md`, the ADRs in
`docs/adr/` whose titles touch the change, `docs/architecture.md` (with the
section files the change reaches), `docs/assumptions.md` and
`docs/roadmap.md`. Write in the project's vocabulary and conform to its ADRs.
When the work is a row of the roadmap, take that row's slug for the spec.

Done when every module the Shape will name is one you have read, so each
`(exists)` you write is true: that module already does what the criteria will
ask of it.

### 3. Ask once, before writing

Send the user one message holding four things:

- **Open decisions:** those that are the user's and that nothing settled yet,
  with your recommendation. With no brief, this message stands in for the
  interview: read "Prepare", "What earns a question" and "A round's format" in
  [../flow-grilling/SKILL.md](../flow-grilling/SKILL.md), and ask up to seven.
  With a brief, at most three, only where a wrong guess would make the user
  reject the result or redo work, and never what it lists under `Assumed`,
  unless the code contradicts it.
- **What you are assuming instead,** as that format shows it: one line each,
  for the user to overrule by number, the premises of the request included.
  This is where a rule they forgot to mention comes out; a spec that shows it
  only once written shows it too late. With a brief, only the new ones.
- **Test seams:** where the tests will enter. Prefer seams that already exist,
  take the highest one, and keep them few across the codebase; one is ideal.
- **Knowledge:** read [knowledge.md](knowledge.md), rank what this work could
  load, and show the table it gives, with your recommendation. With no
  `docs/flow.md`, say in one line that `/flow-setup` writes one, so the next
  spec starts from it; when your CLAUDE.md names no vault, say that it adds
  one.

Done when the user has confirmed the seams and the list and answered every
decision. "You pick" is an answer: it becomes an assumption confirmed `y`,
with the rationale "user delegated".

Then load the `plan` items only: each skill with the Skill tool, each doc and
note read. An `implement` item is loaded here only when the Shape cannot be
drawn without it. Tell the user which item of any role you could not find,
and mark it `(not found)` in the list.

### 4. Write the spec

Write `docs/specs/<slug>/spec.md` from the template below, with
`**Status:** draft`. The slug is the title in kebab-case.

When that folder already holds a `spec.md`, this run revises it: edit it in
place, keep every number (a dropped criterion keeps its number, struck
through, with the reason), set the status back to `draft`, and remove a
`**Checked:**` line, since what it vouched for has changed.

Done when every section is present and each sentence of the request, read
again one at a time, lands on a criterion, an out-of-scope row or an open
question.

### 5. Read it as a stranger

Reread the file alone, once, and answer four questions. Fix what the code or
the conversation settles; the rest becomes an open question.

1. What would a reader have to guess? A document cited that is not in the
   repository counts.
2. Which criterion could no test decide?
3. Which criteria contradict each other, or the code they rely on?
4. Which hard-to-reverse choice is not in One-way doors?

Only when the work will be cut into tickets, or built by somebody else, launch
one `general-purpose` sub-agent with the review brief below instead: it finds
what you no longer see, and costs about a quarter of the planning.

### 6. Present and stop

Tell the user, in this order: the spec's path; the open questions; the
assumptions marked `n` they would most likely want otherwise, one line each;
what each new command or route refuses; the one-way doors; anything that
changes stored data or a contract someone consumes; each knowledge item marked
`(not found)`; each row this spec would add to `docs/flow.md`, when it exists:
an item the user accepted that other work here would use too, or one they
turned down for the whole project. Say what comes next: building it here,
unless the work will not fit one session (past some 5,000 lines with its
tests) or has parts to build at the same time; then `/flow-tickets`. Then stop: this is
the user's one stop before the code.

Apply the changes the user asks for, and show only what changed.

### 7. Record the approval, and build

Each answer to an open question goes into the spec in the turn it arrives, as
a criterion, an assumption confirmed `y` or an out-of-scope row: a compaction
keeps the file, not the chat.

When every open question is answered and the user approves, set
`**Status:** approved YYYY-MM-DD — user: "<their words>"`, quoting the message
that approved. The line holds only words the user wrote; until then the
status stays `draft`. Then delete the brief, if there was one, and commit the
spec folder and the rows accepted for `docs/flow.md`.

Then, on the same yes:

- **It fits one session, and the user is the one building:** read
  [../flow-implement/here.md](../flow-implement/here.md) and build in this
  conversation, with the criteria as the plan. Each commit carries the
  `Spec:` and `Criteria:` trailers, as
  [../flow-implement/building.md](../flow-implement/building.md) shows under
  "Commits". After the hard look, commit under the spec's `**Status:**` line
  `**Checked:** by its author at <sha>, YYYY-MM-DD`.
- **It does not fit, or somebody else builds it:** suggest `/clear`, and then
  `/flow-tickets <slug>` or `/flow-implement <slug>`.

## Writing the spec

- **Every section is present.** `None — <why>` is a complete answer, so a small
  spec stays small and an omission shows.
- **At most 1,300 words and fifteen criteria.** Count them (`wc -w`) before
  presenting; past that, cut, and only then say what makes this one longer. An
  edge case is an example under its rule, not a criterion. A rule is written
  once: a section that would repeat another points to it. What only a
  programmer would notice (an exit code nobody fixed, the order of a list, the
  wording of a message) is the implementer's, unless someone consumes it.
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
  after the spec is consolidated, and so is the brief. Save it first, or write what the spec needs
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
verify. `y` means the user said so in the conversation. Every row under a
brief's `Assumed` comes in, marked `n`: the brief is deleted, and this table is
then the only record that nobody chose it.

**Shape** is the path, one line per hop, through modules marked `(exists)` or
`(new)`; where a new module goes is the implementer's call. Add a mermaid
diagram when the path branches or fans out, or when stored data changes.

**Knowledge** holds the `implement` and `check` items the user confirmed, in
the format of [knowledge.md](knowledge.md). What only the planning read is
not in it.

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

<What is consumed outside this change: for each command, route or file, what it
accepts, what comes back, and what it refuses, with the status or message: a
field nobody named, one person acting for another, somebody without access.>
Or: None — nothing consumed outside.

## Test seams

<Where the tests enter, as agreed with the user; the existing tests to copy
from.>

## Knowledge

Load the items marked with your role, and no others.

- <skill | MCP server | doc | vault note> `<exact name or path>` [implement, check] — <what in this work uses it>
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
