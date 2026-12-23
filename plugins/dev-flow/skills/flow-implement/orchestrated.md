# Orchestrated

The main session builds nothing itself. It launches the implementers, runs
each ticket's gate, merges, keeps the tickets' state, and launches the check
at the end. Only the main session launches sub-agents.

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
   implementer brief below, its knowledge filled in from the ticket's items
   marked `implement`. In sequence, it works in this checkout. In parallel,
   launch each with `isolation: "worktree"`: two agents in one directory
   overwrite each other.
4. **When one hands back:**
   - `done`: check its loads, then run the gate in its working copy, with
     `spec/<slug>` as base and its branch as tip. On a failure, send the
     failing lines to that implementer with SendMessage; a second failure of
     the same thing stops for the user. If the ticket's `**Check:**` says
     `before merge`, launch its check now, and have a fresh implementer fix
     what it finds (step 7); the `done` on its branch counts only once merged.
     Then merge (step 5).
   - `overflowed`, or ended with no report: write the remainder on the
     ticket's branch, in its working copy, as `building.md` says under
     "Writing a remainder", and launch a fresh implementer on that branch. A
     branch checked out in one worktree cannot be checked out in another, so
     remove the old worktree first. One gate and one merge cover a ticket and
     its remainders.
   - `stopped`, or a gate that cannot run: launch nothing new, let the
     running implementers finish, then stop for the user with the event.
5. **Merge** from `spec/<slug>`:
   `git merge --no-ff spec/<slug>-<NN> -m "Merge ticket <NN>: <title>"`. On a
   conflict, `git merge --abort` and send the ticket back to its implementer
   (a fresh one if it overflowed) to merge the tip of `spec/<slug>` into its
   branch, resolve, and run the full suite; then merge again: the final check
   reads the resolution. If resolving would change what another ticket's
   criterion asserts, stop for the user.
6. Repeat from step 2 until every ticket is done.
7. **The check.** Launch the whole check (`SKILL.md`, Check). On `fail`, give
   the findings to one fresh implementer with the fix brief below, not to the
   ones that built the tickets: waking one re-reads all it had loaded, and a
   finding already names its file and its fix.
8. **Report,** once it passes: remove the worktrees and delete the merged
   ticket branches with `git branch -d`. Then the integration branch and its
   base; one line per ticket, from
   `git log --first-parent --oneline <base>..spec/<slug>`; that
   `git diff <merge>^1 <merge>` shows one ticket's diff; the checker's
   report; each knowledge item not loaded, loaded under another name, or
   loaded beyond the list (the flow's own skills aside), by any sub-agent, for the user to correct the
   spec's list or `docs/flow.md`; what was not verified; and the
   `/flow-consolidate` suggestion. Push and the pull request are the user's.

If your own context is compacted, re-read the spec's criteria and the tickets
on `spec/<slug>`, and `git worktree list`: a merged ticket is done, and an
unmerged ticket branch is in progress.

## Implementer brief

```text
You are implementing ticket <NN> of the spec at <spec path>. You were not in
the conversation that planned it: the ticket, the spec and the code are what
you have.

Before anything else, load this knowledge and nothing more, each skill with
the Skill tool and each doc and note read:
<the ticket's items marked implement, one per line | none>

Read <path of building.md>: it is your instructions, for the ticket at
<ticket path>. Launch no sub-agent.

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
Knowledge: all loaded | <item>: not found | <item>: loaded as <name> | <item>: beyond the list, for criterion <n>, ...
```

## Fix brief

```text
You are fixing what a check found in the spec at <spec path>. You did not
write the code: the findings, the spec and the code are what you have.

Before anything else, load this knowledge and nothing more, each skill with
the Skill tool:
<the style skills marked implement in the spec, one per line | none>

Read <path of building.md>, except "One ticket" and what follows it. Launch no
sub-agent. Work on <branch>, in <working copy>.

Findings, each to be fixed as it says, with the test that would have caught
it; if one is wrong, say so instead of fixing it:
<the checker's findings but preference, as it wrote them>

Hand back exactly:
Outcome: done | stopped
Fixed: <finding>: <sha>, ...
Not fixed: <finding>: <why>, ... | none
Stop: <the event and its evidence> | none
```
