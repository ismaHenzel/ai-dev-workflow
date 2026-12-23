# Choosing the knowledge

How `/flow-setup` and `/flow-spec` decide what a piece of work loads. A
harness may hold dozens of skills and servers, and most of them match a task
by subject without changing anything in it. Each item loaded is paid for by
every agent that loads it and read again on each of its turns, so an item
earns its place; being installed is not a reason.

## Where candidates come from

In this order, stopping when the work is covered:

1. `docs/flow.md`, the project's profile: each row whose `When` fits this
   work. A row under `Left out` is not proposed again.
2. The repository's own docs that the code or the request points to.
3. The installed skills, and the MCP servers the task has to call.
4. The notes of each vault your CLAUDE.md names, found as that vault's
   contract file says.

Judge a candidate by its name and description. Do not open it to decide.

## Ranking

Ask these of each candidate, in order. The first that settles it ends it.

1. **What in this work uses it?** Name the behaviour, the module or the hard
   choice. If you can name none, it is out: matching the subject is not a
   use.
2. **Could the spec say it instead?** When what the item gives fits in a
   sentence or two (a limit, a format, an order, a message to keep), it goes
   into the spec as a criterion, a door or an assumption, and the item is at
   most a `plan` item: one agent reads it so that the others need not.
3. **Does an item ranked above already give it?** Then it is out.
4. **What goes wrong without it?**
   - The result would be wrong, or would break a standard the user holds:
     **needed**.
   - The result would be right, and might be better: **optional**.

Rank the needed ones by how much of the work each touches, the widest first.
Then look at the size: aim for at most three `implement` items and two
`check` items. One beyond that is shown with what fails without it, so the
user can judge. A large doc is named with the section to read.

## Roles

An item is loaded only by who has a use for it:

- `plan`: what only the planning reads: an ADR, a design note, a guide whose
  conclusions end up in the spec. It is not written in the spec's list.
- `implement`: what changes how the code is written: the style skill of the
  language, the skill or server of a tool the code uses, code to be ported.
- `check`: what the work is judged against beyond the spec: a style skill
  whose description says it covers reviewing. Never a vault note.

The flow's own skills are in no list: each step calls the ones it uses.

## Showing it to the user

One table, the needed first, then the optional, and one line for what was
left out:

| # | Item | Role | What in this work uses it | Recommendation |
|---|---|---|---|---|
| 1 | skill `<name>` | implement, check | <the use> | needed |
| 2 | vault note `<path>` | plan | <the use> | optional: <what it would add> |

Left out: `<name>` (<why>), `<name>` (<why>).

A plain yes takes the needed ones and leaves the optional ones out; the user
adds or drops by number. Name in `Left out` only what a reader would have
expected to see, not the whole harness.

## Writing an item

One per line, with its roles and its use:

```markdown
- skill `<name>` [implement, check] — <what in this work uses it>
```

Each kind is spelled so a reader without this conversation finds it:

- `skill`: the name your skill list shows, `<plugin>:<skill>` for a plugin's
  skill; for a skill absent from the list, the path of its `SKILL.md`, with
  `*` in place of a plugin's version folder, which changes at each update.
- `MCP server`: the name between `mcp__` and the next `__` in its tools.
- `doc`: the path from the repository's root, and the section when the doc is
  long.
- `vault note`: the note's full path, so the reader need not know where the
  vault is.

A vault note explains; it does not bind. What the task must obey from one
becomes a criterion, a one-way door or an assumption.
