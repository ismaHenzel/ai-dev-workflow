---
name: flow-implement
description: Build a piece of work test-first, commit it, and have a checker sub-agent check it once, at the end - what the conversation settled, a spec at docs/specs/<slug>/spec.md, one of its tickets, or all of its tickets through implementer sub-agents.
argument-hint: "[spec path or slug] [ticket number]"
disable-model-invocation: true
---

# Implement

Build the work test-first, in commits that say which of the spec's criteria
they deliver; then a checker that did not write it checks all of it, once.
The argument picks the mode, and the mode says which file beside this one to
read. Read no other: what you load is re-read on every later turn.

| Argument | Mode | Read |
|---|---|---|
| None, and no spec in the conversation | **Conversation:** the change the conversation settled | [building.md](building.md) |
| A spec whose folder holds no ticket | **Spec:** every criterion, in this session | [building.md](building.md) |
| A spec and a ticket (`<slug> <NN>`, or the ticket's path) | **One ticket:** that ticket, in this session, then stop | [building.md](building.md) |
| A spec whose folder holds tickets | **Orchestrated:** every ticket, each by an implementer sub-agent | [orchestrated.md](orchestrated.md) |

If the reference is ambiguous, ask. When everything the argument names is
already built and the spec has no `**Checked:**` line, go straight to the
check.

## Before starting

- If the directory is not in a git repository, stop and suggest
  `/flow-setup`: every unit ends in a commit. If the repository has no
  commit yet (`git rev-parse --verify -q HEAD` prints nothing), ask the user
  to make the first one: the check's base is a commit.
- If `git status --short` lists changes, name them and ask whether they
  belong to this work, before starting: each must end in a commit or be set
  aside, since the checker stops on a working copy with uncommitted changes.
- If the spec's `**Status:**` is still `draft`, ask before running it.
- Note the commit you start from (`git rev-parse HEAD`): it is the check's
  base.
- A spec or ticket written before items had roles (no `[implement]` mark, or
  `Inherits the spec's list.`) still runs: give each ticket the items its own
  criteria use and the checker the style skills, say which in one line, and
  read a missing `**Check:**` as `at the end`.
- Run the gate (below) once on that commit. What fails there already is
  known, and does not count against the work.
- Spec or one ticket: if the conversation already holds other work, say in
  one line that `/clear` gives this a fresh session, which costs less; then
  go on.

## The gate

Between units and between tickets no agent reviews: the project's own
commands decide. They are the full test suite, the type checker and the
linter, as `docs/flow.md` names them under `## Gate`; without that file, as
the project's CI configuration, manifest or `CLAUDE.md` runs them. A command
the project lacks is skipped, never invented.

Send the output to a file and read only its end, since a full log would stay
in the context:

```bash
log=$(mktemp)
<command> >"$log" 2>&1; echo "exit $?"; tail -n 20 "$log"
```

The gate passes when every command passes, or fails only in what already
failed at the start; when the working copy is clean; and, for a ticket, when
every criterion of its `Delivers` is in a trailer:

```bash
git log --format='%(trailers:key=Criteria,valueonly,separator=%x2C)' \
  "$base..$tip" | tr ',' '\n' | tr -d ' ' | grep -v '^$' | sort -nu
```

A command that cannot run (refused, a tool missing) is not a pass: stop for
the user, since the work is blocked by something outside it.

## Check

A checker sub-agent that did not write the work checks it with `flow-check`:
an author judging its own work reapplies the thinking that left the gap.
**It runs once, when everything is built,** and covers every criterion of
every ticket. Only the main session launches it; an implementer never does.

| Mode | When | Scope |
|---|---|---|
| Conversation | the last unit is committed | `conversation` |
| Spec | the last unit is committed | `whole` |
| One ticket | it was the spec's last open ticket; otherwise no check, and say that the check waits for the last one | `whole` |
| Orchestrated | every ticket is merged | `whole` |
| One ticket, or orchestrated | the ticket's `**Check:**` says `before merge`: once its gate passes: before the merge or, in this session, before the ticket is marked done | `ticket <NN>` |

**Launch** one `general-purpose` sub-agent with the checker brief below. The
base is the commit you started from; the tip is `HEAD`. When a compaction
lost that commit, or tickets were built in earlier sessions, the base is the
parent of the first commit naming the spec in its `Spec:` trailer:

```bash
first=$(git log --reverse --format=%H --grep="^Spec: $slug\$" | head -1)
git rev-parse "$first^"
```

In the conversation mode, write in the brief's `Intent` what the conversation
settled, one claim per line, each one a test could decide.

**When it hands back,** check its loads (below), then act on its verdict:

- `pass`: record it (below).
- `fail`: fix every finding but `preference` in one pass, in commits like the
  rest, and run the gate; the orchestrated mode says who fixes. Then ask the
  same checker, with SendMessage, to re-check from the tip it checked to the
  new one. A finding the re-check still raises stops for the user.
- `stopped` with a `spec` finding: stop for the user with each one. Once the
  user has decided and the spec says so, the other findings are fixed as on
  `fail`.
- `stopped` over the working copy: put it right and ask the checker to go on.
- `stopped` over what it could not run: stop for the user with its
  `Not verified:` line.

**Record a `whole` pass** in the spec, under its `**Status:**` line, in a
commit of its own with the `Spec:` trailer. `/flow-consolidate` reads it, and
a later session knows by its absence that the check is still due:

```markdown
**Checked:** pass at <sha>, YYYY-MM-DD
```

Tell the user the checker's `Tickets:` and criteria lines, which name each
criterion's test, its `preference` findings and its `Not verified:` line.
With a spec, end by suggesting `/flow-consolidate <slug>` for when the user
accepts the work, usually after the pull request's review: the review still
reads the spec, and the consolidation deletes it.

### Checking the loads

After a sub-agent's hand-back, and before acting on it: its account of what
it loaded is not evidence; its transcript is. Find it by the agent id the
Agent tool returned, and look for each item of the brief among its calls:

```bash
f=$(find ~/.claude/projects -name "agent-<id>.jsonl")
grep -o '"name":"\(Skill\|Read\|Bash\)","input":{[^}]*}' "$f" \
  | grep -F -e '<item>' -e '<item>' | cut -c1-200 | sort -u
```

Each skill needs a `Skill` call with its name, or with the substitute its
hand-back names; each doc and note a `Read` of its path or a command that
reads it; a checker also a `Skill` call with `flow-check`. Send a missing
item back with SendMessage: an implementer loads it and revises its diff
against it, a checker loads it and checks again. The transcript's format is
Claude Code's own: if the file is missing or nothing is listed, say so in the
report instead of guessing.

### Checker brief

Its knowledge is the items marked `check`: the spec's for `whole`, the
ticket's for `ticket <NN>`; in the conversation mode, each style skill you
loaded. No other item goes in, and a vault note never does.

```text
You are checking work you did not write: <the whole of the spec at <spec
path> | ticket <NN> of the spec at <spec path> | a change made without a
spec>. You were not in the conversation that planned or built it: the spec,
the code and git are what you have.

Before anything else, load this knowledge and nothing more, each skill with
the Skill tool and each doc read:
<the items marked check, one per line | none>

Then call the Skill tool with `flow-check` and follow it. Launch no
sub-agent, and change no file.

Scope: whole | ticket <NN> | conversation
Spec: <spec path> | none
Already checked: ticket <NN> at <sha>, ... | none
Base: <ref>
Tip: <ref>
Working copy: <absolute path>
Failed before the work: <what the gate showed at the start> | nothing
Intent: <conversation scope: what the conversation settled, one claim per line> | none

Hand back the report block that `flow-check` ends with.
```
