---
name: flow-tickets
description: Break a spec at docs/specs/<slug>/spec.md into tickets beside it, each delivering a group of the spec's criteria and naming the tickets that block it, for the user to approve before /flow-implement.
argument-hint: <spec path or slug>
disable-model-invocation: true
---

# To tickets

Break a spec into **tickets**: files beside it, each a group of the spec's
criteria that one implementer builds in one fresh context window, declaring
the tickets that **block** it. An implementer reads only its ticket, the spec
and the code, so a ticket points into the spec instead of repeating it.

## Process

### 1. Read the spec

The argument is the spec's path or slug; without one, use the spec the
conversation names, or ask. Read it whole. If its status is still `draft`, ask
before going on: tickets cut from a spec that still changes are cut again.

Read each module its Shape names that you have not read in this conversation.

Done when you can say, for every criterion, which modules it passes through.

### 2. Draft the tickets

- **A ticket ends at a verification point:** a group of criteria whose tests,
  together, close one behaviour end to end, through every layer it crosses.
  Neither tokens nor effort draw the line; they measure the model, not the
  work.
- **Group, do not split.** Criteria that pass through the same modules stay in
  one ticket, because a second implementer would read the same code again.
  Split a group off only when it shares no module with the rest and can run
  in parallel with it. A ticket that turns out too large is split while it
  runs, by `/flow-implement`.
- **Every criterion lands in exactly one ticket;** a struck-through one in
  none.
- **Prefactoring goes first, inside the ticket that needs it.** It stands as a
  ticket of its own only when it unblocks tickets that run in parallel.
- **A wide refactor is the exception to grouping.** One mechanical change
  whose blast radius fans across the codebase (rename a column, retype a
  shared symbol) cannot land green as one slice: sequence it as
  expand–contract. Expand: add the new form beside the old, so nothing breaks.
  Migrate: move the call sites in batches sized by blast radius (per package,
  per directory), each its own ticket blocked by the expand, green batch to
  batch because the old form still exists. Contract: delete the old form, in
  a ticket blocked by every batch. Batches that cannot stay green one at a
  time are one ticket.
- **Blocking edges** name only the tickets that genuinely gate this one, each
  with why in a few words.

Done when every criterion has its ticket and every edge its reason.

### 3. Present and stop

Show the breakdown as a numbered list. For each ticket: title, the criteria it
delivers, what blocks it and why, the modules it touches. Ask:

- Does the granularity feel right?
- Is each edge a real gate?
- Should any tickets be merged or split?

Raise here any skill, doc or note a ticket needs that the spec's Knowledge
lacks; if the user agrees, add it to the spec's list, since a ticket only
narrows that list.

Apply what the user changes and show the list again. This is the user's one
stop; no reviewer runs.

Done when the user approves the breakdown.

### 4. Write and commit

Write one file per ticket, `docs/specs/<slug>/<NN>-<ticket-slug>.md`, from the
template below, numbered from `01` in dependency order (blockers first); the
ticket slug is its title in kebab-case. Commit the ticket files, and any
item added to the spec's Knowledge, on their own.

Then suggest `/clear`, and in the fresh session `/flow-implement <slug>` to run
every ticket, or `/flow-implement <slug> <NN>` to run one: each ticket starts in a
fresh context window.

## Writing a ticket

- **Cite criteria by number; never copy their text.** The spec is the one
  place a criterion is written, and `/flow-spec` may revise it.
- **Every section is present.** `None — <why>` is a complete answer.
- **Knowledge** is never empty: `Inherits the spec's list.`, or the items of
  the spec's list this ticket needs, in the spec's format. An empty section
  could be either an omission or an inheritance.
- **A ticket that delivers no criterion** (a prefactor, an expand, a migrate
  batch) says so in `Delivers`, and its verification point is the full suite
  staying green.
- **Modules go by the name the code gives them;** no file paths, no line
  numbers.
- **Headings stay in English;** prose follows the project's language.

**Status** is `open` when written. `/flow-implement` sets `done`, reaching
the branch the next ticket starts from only once the ticket's check has
passed, or `split → <NN>b` when the ticket overflows and a remainder takes
its open criteria.

## Template

```markdown
# <NN>: <Title>

**Status:** open
**Blocked by:** <NN> (<why>), <NN> (<why>) | None
**Delivers:** criteria <n>, <n> | none — <prefactor | expand | migrate>: <what it makes possible>
**Modules:** `<module>`, `<module>`

## What to build

<The behaviour this ticket closes end to end, from the user's side, ending at
its verification point: which tests, at which seam, pass when it is done.>

## Knowledge

Inherits the spec's list.

## Notes

None.
```
