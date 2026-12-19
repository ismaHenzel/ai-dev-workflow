---
name: flow-implement
description: Build a piece of work test-first, commit it, and have a checker sub-agent check it - what the conversation settled, a spec at docs/specs/<slug>/spec.md, one of its tickets, or all of its tickets through implementer sub-agents.
argument-hint: "[spec path or slug] [ticket number]"
disable-model-invocation: true
---

# Implement

Build the work test-first, in commits that say which of the spec's criteria
they deliver; then a checker that did not write it checks it. The argument
picks the mode:

| Argument | Mode |
|---|---|
| None, and no spec in the conversation | **Conversation:** the change the conversation settled |
| A spec whose folder holds no ticket | **Spec:** every criterion, in this session |
| A spec and a ticket (`<slug> <NN>`, or the ticket's path) | **One ticket:** that ticket, in this session, then stop |
| A spec whose folder holds tickets | **Orchestrated:** every ticket, each by an implementer sub-agent |

If the reference is ambiguous, ask.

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
- One ticket: if the conversation already holds other work, say in one line
  that a ticket is sized for a fresh session and `/clear` gives it one; then
  go on.

## Building

Every mode, and every implementer sub-agent, builds this way.

- **Load the knowledge first:** an implementer sub-agent, the list in its
  brief; otherwise the ticket's `## Knowledge`, or the spec's when the ticket
  inherits it. Each skill with the Skill tool; each doc and note read. A vault
  note explains; only the spec binds. In the conversation mode, say in one
  line what you load, and do not ask.
- **An item you cannot find does not stop the work.** Load in its place only
  an unambiguous match, and say so: the same skill name with or without a
  `<plugin>:` prefix, or a note with the same file name at exactly one place
  in the vault. A name that merely resembles it may be another skill. Say
  which items you could not load, and go on. Leave the spec's list as it is:
  the user confirmed it, and corrects it from your report.
- Call the Skill tool with `tdd` at the seams the spec agreed: its Test
  seams are the confirmation `tdd` asks for, so do not ask again. In the
  conversation mode, use the seams the conversation settled; where it
  settled none, choose them and name them in the line that says what you
  load.
- Type-check and run single test files often; the full suite at the end of
  each unit. Each unit ends in green tests and a commit; do not stop between
  units.
- **Criteria, One-way doors and Out of scope bind. Shape, Interface and Test
  seams are the plan:** depart from them when the code asks, and correct the
  section in the same commit, so no later reader meets a stale plan.

**Commits.** Subject and body follow the project's convention. With a spec,
the message ends in one block of trailers with no blank line inside it, since
git reads only the last paragraph as trailers:

```text
Spec: <slug>
Ticket: <NN>
Criteria: <n>, <n>
Co-Authored-By: <as usual>
```

`Ticket:` only when working a ticket. `Criteria:` lists the criteria whose
test first passes in this commit, and is left out when none does: it is how
what is done gets read from git when a report is lost.

**Stop for the user** on these five events only, naming the event and its
evidence; an implementer sub-agent hands back `stopped` instead:

1. a criterion is wrong, or contradicts another or the code;
2. a hard-to-reverse choice that the spec's One-way doors do not hold: a
   stored schema, a contract someone consumes, a new dependency, a backfill, a
   pattern new to the codebase (in the conversation mode, suggest
   `/flow-spec`);
3. the same failure survives two fixes, or a check's finding survives its
   fix;
4. the work is blocked by something outside it;
5. a remainder of one criterion overflows again.

**Compaction.** If you are continuing from a summary of earlier context, your
context was compacted. In the spec mode, re-read the spec, load its knowledge
again, and resume from the last green commit. Working a ticket, the ticket
has overflowed (below).

## One ticket

The `/flow-implement <slug> <NN>` session and each implementer sub-agent follow
this.

1. Read the ticket, the spec, and the `## Notes` of the tickets that block it.
2. Build its criteria as above; a ticket that delivers no criterion is done
   when the full suite stays green.
3. In the last commit, replace `None.` under `## Notes` with what the next
   reader needs: each departure from the plan (already corrected in the
   spec) and what was left to a later ticket. An implementer sub-agent also
   sets the ticket's `**Status:** done` in that commit: its branch reaches
   `spec/<slug>` only through the merge, after the ticket's check passes.
4. In this session, run the check (below). When it passes, commit the
   ticket's `**Status:** done` on its own, then stop: a ticket marked done
   before its check would read as checked if the session ended first.

**Overflow.** When your context has been compacted, the ticket overflows.
Start no new criterion; leave the branch at its last green commit, with
nothing uncommitted. A sub-agent hands back `overflowed` with the criteria
still open. In this session, write the remainder (below), then stop,
suggesting `/clear` and `/flow-implement <slug> <NN>b`. Carrying on in the
compacted context is what overflowed it.

## Writing a remainder

A ticket's open criteria move to a remainder ticket, which continues on the
same branch. The user is not asked: a ticket's size is plan.

- `<NN>b-<same slug>.md` beside the ticket (`c`, `d` for a remainder's
  remainder), titled `<NN>b: <title> (rest)`, laid out like the ticket.
- Its `Delivers`: the criteria still open, read from the report or, without
  one, from the `Criteria:` trailers on the branch. `Blocked by`:
  `None — continues <NN> on its branch`. Knowledge and Modules as in `<NN>`;
  What to build narrowed to what is left.
- In `<NN>`: `Delivers` keeps the criteria delivered, and `Status` becomes
  `split → <NN>b`.
- Commit both on the ticket's branch.

A ticket blocked by `<NN>` now waits for `<NN>b` too, so no other file
changes.

## Check

In every mode, a checker sub-agent that did not write the work checks it
with `flow-check`: an author judging its own work reapplies the thinking that
left the gap. Only the main session launches it; an implementer never does.

**Launch** one `general-purpose` sub-agent with the checker brief below, once
the last unit is committed:

| Mode | Scope | Base … tip | Working copy |
|---|---|---|---|
| Conversation | `conversation` | the commit you started from … `HEAD` | this checkout |
| Spec | `whole` | the commit you started from … `HEAD` | this checkout |
| One ticket | `ticket <NN>`; then `whole`, if it was the spec's last open ticket | the commit you started from … `HEAD`; for `whole`, see below | this checkout |
| Orchestrated, each ticket | `ticket <NN>` | `spec/<slug>` … `spec/<slug>-<NN>` | the implementer's working copy |
| Orchestrated, at the end | `whole` | the branch you started from … `spec/<slug>` | this checkout |

When a compaction lost the commit you started from, and for a `whole` check
over tickets built in earlier sessions, the base is the parent of the first
commit naming the spec in its `Spec:` trailer:

```bash
first=$(git log --reverse --format=%H --grep="^Spec: $slug\$" | head -1)
git rev-parse "$first^"
```

In the conversation mode, write in the brief's `Intent` what the conversation
settled, one claim per line, each one a test could decide.

**When it hands back,** check its loads (below), then act on its verdict:

- `pass`: done.
- `fail`: fix every finding but `preference`, in commits as above (in the
  orchestrated mode, the ticket's implementer fixes them); then ask the
  checker with SendMessage to re-check from the tip it checked to the new
  one. A finding the re-check still raises is stop 3.
- `stopped`: with a `spec` finding, stop for the user with each one (stop 1
  or 2). Over the working copy, put it right and ask the checker to go on.
  Over what it could not run (the suite, a criterion's test, a failing test
  at the base), stop for the user with its `Not verified:` line: the work is
  blocked by something outside it (stop 4).

Tell the user the checker's criteria lines, which name each criterion's test,
its `preference` findings and its `Not verified` line.

**After the whole check passes,** in every mode with a spec, end by
suggesting `/flow-consolidate <slug>` for when the user accepts the work,
usually after the pull request's review: the review still reads the spec,
and the consolidation deletes it. In the one-ticket mode that is after the
ticket that closed the spec's last open ticket; the conversation mode has no
spec to consolidate.

## Orchestrated

The main session builds nothing itself. It launches the implementers and the
checkers, merges each ticket, and keeps the tickets' state. Only the main
session launches sub-agents.

1. **Integration branch.** Create `spec/<slug>` from the current commit, which
   holds the spec and its tickets, and stay on it; if it exists, switch to it
   and resume. Each ticket works on `spec/<slug>-<NN>`; git refuses
   `spec/<slug>/<NN>` beside `spec/<slug>`.
2. **Frontier.** Every `open` ticket whose blockers are `done` on
   `spec/<slug>`. A ticket split into remainders counts as done when its last
   remainder is. If the frontier holds two or more tickets, ask once whether
   tickets with no blocker between them may run in parallel; the answer holds
   for the run.
3. **Launch** one `general-purpose` sub-agent per frontier ticket with the
   implementer brief below, its knowledge filled in: the ticket's items, or
   the spec's when the ticket inherits them. In sequence, it works in this
   checkout. In parallel, launch each with `isolation: "worktree"`: two agents
   in one directory overwrite each other.
4. **When one hands back:**
   - `done`: check its loads (below). Then launch the ticket's checker
     (Check, above). On `fail`, send its findings but `preference` to that
     implementer with SendMessage, and when it reports them fixed, ask the
     checker to re-check. On `pass`, merge (step 5).
   - `overflowed`, or ended with no report: write the remainder on the
     ticket's branch, in its working copy, and launch a fresh implementer on
     that branch. A branch checked out in one worktree cannot be checked out
     in another, so remove the old worktree first. One check and one merge
     cover a ticket and its remainders.
   - `stopped`, or a checker's `stopped` over a `spec` finding or over what
     it could not run: launch nothing new, let the running implementers
     finish, then stop for the user with the event.
5. **Merge** from `spec/<slug>`:
   `git merge --no-ff spec/<slug>-<NN> -m "Merge ticket <NN>: <title>"`. On a
   conflict, `git merge --abort` and send the ticket back to its implementer
   (a fresh one if it overflowed) to merge the tip of `spec/<slug>` into its
   branch, resolve, and run the full suite; then merge again, with no second
   check: the final check reads the resolution. If resolving would change what another ticket's criterion asserts,
   that is stop 1.
6. Repeat from step 2 until every ticket is done.
7. **The whole.** Launch the final checker (Check, above). On `fail`, have
   one fresh implementer fix its findings but `preference` on `spec/<slug>`,
   and ask the checker to re-check. Remove the worktrees and delete the
   merged ticket branches with `git branch -d`. Report the integration branch
   and its base; one line per ticket, from
   `git log --first-parent --oneline <base>..spec/<slug>`; that
   `git diff <merge>^1 <merge>` shows one ticket's diff; the final checker's
   report, whose criteria lines name each criterion's test; each knowledge
   item not loaded or loaded under another name, by any implementer or
   checker, for the user to correct the spec's list; what was not verified;
   and the `/flow-consolidate` suggestion (Check, above). Push and the pull
   request are the user's.

If your own context is compacted, re-read the spec and the tickets on
`spec/<slug>`, and `git worktree list`: a merged ticket is done, and an
unmerged ticket branch is in progress.

**Checking the loads.** After each implementer's or checker's hand-back, and
before acting on it: its account of what it loaded is not evidence; its
transcript is. Find it by the agent id the Agent tool returned, and list its
calls:

```bash
f=$(find ~/.claude/projects -name "agent-<id>.jsonl")
grep -o '"name":"\(Skill\|Read\|Bash\)","input":{[^}]*}' "$f" | sort -u
```

Each skill of the brief needs a `Skill` call with its name, or with the
substitute its hand-back names; each doc and note a `Read` of its path or a
command that reads it; a checker also a `Skill` call with `flow-check`. Send
a missing item back with SendMessage: an implementer loads it and revises its
diff against it, a checker loads it and checks again. The transcript's format
is Claude Code's own: if the file is missing or the listing is empty, say so
in the report instead of guessing.

## Implementer brief

```text
You are implementing ticket <NN> of the spec at <spec path>. You were not in
the conversation that planned it: the ticket, the spec and the code are what
you have.

Before anything else, load this knowledge, each skill with the Skill tool and
each doc and note read:
<the ticket's knowledge items, or the spec's when it inherits them, one per line>

Read <path of this SKILL.md>. Its sections "Building" and "One ticket" are
your instructions, for the ticket at <ticket path>. Launch no sub-agent.

Branch: <create spec/<slug>-<NN> from spec/<slug> | switch to the existing
spec/<slug>-<NN>>, whatever your working copy started on: a worktree starts on
the remote's default branch, not on spec/<slug>. Before your last commit,
merge the tip of spec/<slug> into your branch and run the full suite.

Hand back exactly:
Outcome: done | overflowed | stopped
Branch: spec/<slug>-<NN>
Working copy: <absolute path>
Criteria delivered: <n>, ... | none
Criteria open: <n>, ... | none
Stop: <the event and its evidence> | none
Knowledge: all loaded | <item>: not found | <item>: loaded as <name>, ...
```

## Checker brief

Its knowledge: the ticket's items, or the spec's when the ticket inherits
them; the spec's for `whole`; in the conversation mode, what you loaded.

```text
You are checking work you did not write: <ticket <NN> of the spec at <spec
path> | the whole of the spec at <spec path> | a change made without a spec>.
You were not in the conversation that planned or built it: the spec, the
code and git are what you have.

Before anything else, load this knowledge, each skill with the Skill tool and
each doc and note read:
<the knowledge items, one per line | none>

Then call the Skill tool with `flow-check` and follow it. Launch no
sub-agent, and change no file.

Scope: ticket <NN> | whole | conversation
Spec: <spec path> | none
Ticket: <ticket path> | none
Base: <ref>
Tip: <ref>
Working copy: <absolute path>
Intent: <conversation scope: what the conversation settled, one claim per line> | none

Hand back the report block that `flow-check` ends with.
```
