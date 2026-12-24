---
name: flow-consolidate
description: Close a delivered spec - move what still holds into the project's docs (ADRs, docs/architecture.md, docs/assumptions.md, docs/roadmap.md, GLOSSARY.md, the commands in CLAUDE.md), propose its lessons for the knowledge vault, and delete docs/specs/<slug>/, leaving git as its archive. Run once the user has accepted the work, usually after the pull request's review.
argument-hint: "<spec path or slug>"
disable-model-invocation: true
---

# Consolidate

A spec describes a change, in the present of before it: the day the change
ships, it stops being true of the code. So what still holds moves into the
project's docs, the spec's folder is deleted, and git keeps the spec as it
was approved. Run this once per spec, on the branch the work was merged into,
after the user has accepted it: until then the pull request's review reads
the spec.

## The project's docs

| File | Holds | Written by |
|---|---|---|
| `docs/adr/NNNN-<slug>.md` | A decision hard to reverse that a reader would wonder about | This skill, from a spec's one-way doors |
| `docs/adr/superseded/` | The ADRs a later spec reversed | This skill |
| `docs/architecture.md`, and `docs/architecture/<section>.md` for a section moved out of it | The shape that holds today | This skill; between consolidations, whoever changes the code, flagged by `flow-check` |
| `docs/assumptions.md` | What the code does because nobody was asked | This skill, from a spec's assumptions; `/flow-implement`, for work without a spec |
| `docs/roadmap.md` | Work decided and not yet specced, in order | This skill |
| `GLOSSARY.md` | The project's domain terms | `domain-modeling` in a conversation; this skill, with the user's yes |
| `CLAUDE.md` | The commands a session needs, and where these files are | This skill adds commands; `/flow-setup` writes the pointer |
| `docs/flow.md` | What the flow loads here, and the commands that judge a change | `/flow-setup`, and `/flow-spec` with the user's yes; this skill corrects a command the work changed |

Each file is created when there is something to write in it. Headings stay as
below, in English; prose follows the project's language. Modules go by the
name the code gives them, never by file path: paths go stale with every move.

What is true only of this repository stays in these files. A lesson that
would serve another project goes to the knowledge vault (step 6), never the
repository's own docs: a vault is outside the repository's git, so it cannot
change in the commit that changes the code.

## Process

### 1. Check that the work is delivered

Find `docs/specs/<slug>/spec.md` from the argument; if it is ambiguous, ask.
If `git status --short` lists changes, name them and ask the user to commit
or set them aside first: the consolidating commit holds only what this run
writes. Read the spec and every ticket beside it. Note the commit that holds them:

```bash
sha=$(git rev-parse --short HEAD)
```

The work is delivered when every ticket's `**Status:**` is `done` (a split
ticket counts when its last remainder is), and every criterion that is not
struck through has a `Criteria:` trailer reachable from `HEAD`:

```bash
git log --format='%(trailers:key=Criteria,valueonly,separator=%x2C)' \
  --grep="^Spec: $slug\$" HEAD | tr ',' '\n' | tr -d ' ' | grep -v '^$' | sort -nu
```

If it is not delivered, name each open ticket and each criterion with no
commit, and ask: still in progress, or abandoned? In progress, stop: a consolidated spec
cannot be built further. Abandoned, go on, writing no ADR and changing no
architecture for what did not ship; the commit says why it was abandoned.

Delivered work is also checked when the spec holds a `**Checked:**` line: a ticket's
`done` says only that its tests passed. `pass` is a checker's word; `by its
author` is the last look of whoever built it in the conversation that planned
it, and it is enough: say which of the two it was, and go on. Without the
line, say that nobody has read the work whole, suggest `/flow-implement
<slug>`, which goes straight to the check, and stop unless the user says to
go on without it.

The flow assumes the work reached this branch through merge commits. A
squash merge, or a rebase that rewrote the messages, leaves the code here and
no commit carrying the spec's trailers. If that is what the log shows, say
so instead of asking, since neither answer fits, and let the user decide how
to go on.

Done when the work is delivered and checked, or the user said it was
abandoned or to go on unchecked.

### 2. Read what the work left

Read the spec's Criteria, One-way doors, Rejected in the conversation, Out of
scope, Assumptions, Shape, Interface and Test seams; each ticket's `## Notes`;
the commits (`git log --grep="^Spec: $slug\$"`); and, in the code as it is
now, every module the Shape names. Read the project's docs of the table that
exist.

**The code wins.** Where the spec, the notes and the code disagree, write
what the code does today: commits made after the merge may have changed it.

Done when every module the Shape names is one you have read in its current
state.

### 3. ADRs

For each one-way door, apply `domain-modeling`'s three tests for an ADR. A
door is hard to reverse and carries a real alternative by definition, so the
test left is whether a reader of the code would wonder why. If yes, it earns
an ADR. A row of Rejected in the conversation earns one by the same test,
when its rejection is not obvious, or joins the ADR of the door it belongs
to.

Call the Skill tool with `domain-modeling`, and write each ADR in its ADR
format: the door's decision, its literal shape and the reason make the
paragraph; the alternative rejected goes under Considered Options. End it
with the line:

```markdown
Source: spec `<slug>`, D<n>: `git show <sha>:docs/specs/<slug>/spec.md`
```

- **Numbering:** the highest number in `docs/adr/` and `docs/adr/superseded/`,
  plus one. A number is never reused, because other docs cite ADRs by number.
- **A door that reverses an ADR:** `git mv` the old ADR into
  `docs/adr/superseded/` and add, under its title,
  `Superseded by ADR-<NNNN> (spec <slug>).`; the new ADR cites the old one.
  The current set stays in `docs/adr/`, and the reversed ones stay readable.

This skill is the only one that writes an ADR in the flow: `/flow-grill-docs`
writes none, so a decision is recorded once it has shipped, never one that
fell in the middle.

Done when each door and each rejected row has earned an ADR or been left to
git.

### 4. Architecture

If `docs/architecture.md` exists, edit it in place, and each section file it
points to, to what holds after this work: each module the Shape marked
`(new)`, each change underneath, the boundaries and the test seams; remove
what the work removed.

If it does not exist, write it whole, from the code, and not only what the
spec touched: an architecture that covers half the code reads as if the
other half did not exist.

```markdown
# Architecture

<One paragraph: what the system does, and where one enters it.>

## Modules

- `<module>` — <what it decides>

## Flow

<The main path, one hop per line. A mermaid diagram only when it branches.>

## Boundaries

<Where I/O, external programs and configuration enter; where they are
translated into the project's own types and errors.>

## Tests

<The seams, the doubles, and what the suite records; the commands are in
CLAUDE.md.>

## Constraints

<What the code cannot show: versions that change the result, limits, the
environment the suite needs.>
```

Every section is present; `None — <why>` is a complete answer.

**A section grown too long to read with the rest** moves to
`docs/architecture/<section>.md` (`modules.md`, `boundaries.md`), and the file
keeps its heading with one line pointing there, so every reader still starts
at one path. Propose the move at the stop; never split on your own.

Done when every claim in the file is one you read in the code.

### 5. Roadmap

- Remove the row of this spec, if there is one.
- Each Out of scope row that defers work to later becomes a row, or joins
  the row of the spec that will do it. A row that excludes for good (no CI,
  a feature the user does not want) stays out.
- Name each future spec by the slug it is proposed to take, never by a
  number: numbers by position collide as soon as the order changes.
- When the deferred work is already listed in another document of the
  repository, cite that document as the row's origin rather than copying
  its text, and at the stop, offer to move that list into the roadmap,
  leaving a pointer behind.

```markdown
# Roadmap

Work decided and not yet specced, in the order to do it. `/flow-consolidate`
removes a row when its spec ships.

| Spec | What it resolves | Depends on | Origin |
|---|---|---|---|
| `<proposed-slug>` | <what changes, in one line> | `<slug>` or — | spec `<slug>`, out of scope; `<doc path>`; the user |
```

Done when every deferring row of Out of scope has a place.

### 6. Assumptions, glossary, commands and lessons

- **Assumptions.** Each row of the spec's Assumptions marked `n` that the
  code embodies, and that no ADR or architecture section holds, joins
  `docs/assumptions.md`, as [../flow-spec/brief.md](../flow-spec/brief.md)
  says under "Where an assumption is kept". Take out each row this work made
  false.
- **Glossary.** List the domain terms the spec defined or relied on that
  `GLOSSARY.md` lacks, in `domain-modeling`'s glossary format: only terms
  specific to this project, never a general programming term. Write none
  before the stop; the user accepts or drops each.
- **Commands.** The commands the work introduced that a later session needs
  (running the suite, regenerating what it records) go into the project's
  `CLAUDE.md`, under its commands, if it is not already there; one that
  replaced a command of `docs/flow.md` is corrected there too. With no
  `CLAUDE.md`, create one holding the commands, and suggest `/flow-setup` for
  the pointer to the docs.
- **Lessons.** What this work taught that would serve another project: a
  technique, how a tool behaves, a mistake worth not repeating. Not what is
  true only of this repository, which the files above hold. For the vault your
  CLAUDE.md names, read its contract file and draft each lesson as one note,
  in the folder and the format it gives for a project's lessons, saying where
  it was learnt and what was measured or only inferred. Write none before the
  stop; the user accepts or drops each. With no vault named, say so in one
  line.

Done when each term, command and lesson is written or listed for the stop.

### 7. What points at the spec

Find each citation of the spec outside its folder:

```bash
git grep -n -e "$slug" -e "docs/specs/$slug" -- ':!docs/specs'
```

Rewrite each one to point at the ADR or the architecture section that now
holds the point, or at `git show <sha>:docs/specs/<slug>/spec.md`. A citation
by another name (a number, a nickname) is not found by this search; mention
any you happen to read.

Then the other way: each document the spec cites that is not in the
repository. What it held exists nowhere once the spec goes, so name it at the
stop.

Done when every citation found is rewritten.

### 8. Present and stop

Tell the user, in this order:

1. each ADR, in full, and each one moved to `superseded/`;
2. the diff of `docs/architecture.md`, `docs/assumptions.md`,
   `docs/roadmap.md`, `CLAUDE.md` and `docs/flow.md`; an assumption the user
   confirms here leaves the file, since it is now their decision;
3. each glossary term and each lesson proposed, for a yes or a no;
4. each citation rewritten, and each document the spec cites that is not in
   the repository;
5. the offer to move another document's list of future work into the
   roadmap, if step 5 found one;
6. what stays only in git: the criteria, the check's criterion → test table
   (the `Criteria:` trailers rebuild it), the notes and assumptions that no
   longer hold, the rejected approaches that earned no ADR; and how to read
   the spec again: `git show <sha>:docs/specs/<slug>/spec.md`.

Then stop. Deleting the spec and writing an ADR outlast this session, so
nothing is committed before the user says yes. Apply the changes the user
asks for and present again.

### 9. Commit

On the user's yes, write the glossary terms accepted, delete the folder with
`git rm -r docs/specs/<slug>`, and commit in one commit on the current
branch what this run wrote and removed, each file added by its path, never
with `git add -A`. The subject and body follow the project's convention; the
body says where each part went and how to read the spec again, and the
message ends in one block of trailers with no blank line inside it:

```text
Spec: <slug>
Co-Authored-By: <as usual>
```

The `Spec:` trailer makes this commit one of the spec's, so
`git log --grep="^Spec: <slug>$"` lists it with the rest. Push and the pull
request are the user's.

Then write the lessons accepted into the vault, as its contract file says,
including any log it keeps. They are outside this repository and its commit;
committing or syncing the vault is the user's.

## Report

End with the commit, one line per file written, and what was not verified.
