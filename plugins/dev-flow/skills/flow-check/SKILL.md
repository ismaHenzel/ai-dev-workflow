---
name: flow-check
description: Check work that /flow-implement built - a whole spec with every one of its tickets, a single ticket marked for an early check, or a change made without a spec - against the spec's criteria, one-way doors and out of scope, the project's own tests and tools, and the review section of each style skill in its knowledge list. Run by a checker sub-agent from its brief, never on work you wrote.
---

# Check

Judge work you did not write, and report. The author's account is not
evidence; the code, the tests you run and git are. This is usually the only
review the work gets before the user's: no agent read the tickets as they
were built, so what you do not look at, nobody has.

You run in a checker sub-agent that `/flow-implement` launched with a brief
naming the scope, the spec, the base and the tip, the working copy and the
knowledge to load. Without a brief, ask the user for the spec and the range;
if you wrote the work in this conversation, do not check it, and say that a
fresh sub-agent must.

Change nothing in the working copy: no edit, no commit, no branch switch.
The one exception is step 3's worktree at the base, made outside it and
removed before you hand back. Launch no sub-agent. Run every command in the
working copy the brief names, with `base` and `tip` set from it.

## What binds

Criteria, One-way doors and Out of scope bind, and are what you verify.
Shape, Interface and Test seams are the plan: the code may depart from them,
and the commit that departs corrects the section. In the `conversation` scope
there is no spec: the brief's `Intent` lines stand in for criteria, and there
are no doors or out-of-scope rows.

## Scope

A spec has tickets when its folder holds `<NN>-<slug>.md` files beside it.
One check covers one spec. The `fixes` scope is another job, described at the
end.

| Step | `whole` | `ticket <NN>` | `conversation` |
|---|---|---|---|
| 3. Tooling | yes | yes | yes |
| 4. Criteria: found, run and judged | every criterion of the spec | its `Delivers` | every `Intent` line |
| 5. Tickets | every ticket | this one | none |
| 6. Doors and out of scope | over the whole diff | over its diff | over the whole diff |
| 7. Review, two passes | the whole diff, merge resolutions, what crosses tickets | its diff | the whole diff |

A ticket in the brief's `Already checked` passed a check of its own: its
criteria are only confirmed to be in the suite, and its diff is read again
only where a commit after its SHA changed the same code.

## Steps

### 1. Load the knowledge

Load each item of the brief's list, and nothing more: each skill with the
Skill tool, each doc read. In place of an item you cannot find, load only an
unambiguous match, and say so: the same skill name with or without a
`<plugin>:` prefix, never a name that merely resembles it. Report any other
item as not loaded, and go on.

### 2. Read the work

```bash
git status --short
git rev-parse HEAD "$tip"
git log --format='%h %s' "$base..$tip"
git diff --stat "$base...$tip"
```

If the working copy holds uncommitted changes, or its `HEAD` is not the tip,
hand back `Verdict: stopped` and say which in `Checked:`: the tests would run
on other code.

Read the spec whole, and each ticket in scope. Leave a ticket's `## Notes`
for last: they are the author's account, never evidence.

Then read the diff by parts, `git diff "$base...$tip" -- <paths>`, following
the Shape: a module with its tests, then the next. What you read stays in
your context and is read again on every later turn, so take each part once,
and leave a lock file, generated code and a recorded fixture at their
`--stat` line unless a criterion rests on them. With tickets, one ticket's
diff is `git diff <merge>^1 <merge>`; judge the code as it stands at the tip,
since a later ticket may have changed it.

### 3. Run the tooling

Find the project's own commands: `docs/flow.md`, under `## Gate`; without
that file, its CI configuration, its manifest (`pyproject.toml`,
`package.json`, a `Makefile`), its `CLAUDE.md` or `AGENTS.md`, the spec's
Test seams. Send a long output to a file and read its end and its failures.

At the tip, run the full test suite, the type checker and the linter, as the
project runs them. A command the project lacks is reported as `none`, never
invented. A command it has that you cannot run (refused, a tool missing, an
environment the suite needs) is `not run` in `Tooling:` and named in
`Not verified:`; with the test suite among them, the verdict is `stopped`.

A failure is judged against the base, never by the file it is in: a change
to one module can break a test in a file it never touched. One that the
brief's `Failed before the work` names is `fails at the base too`. For each
other test that fails at the tip, and each type-checker or linter error, run
the same at the base, in a worktree of your own outside the working copy, set
up as the project sets up a checkout:

```bash
wt=$(mktemp -d)
git worktree add --detach "$wt" "$base"
# in "$wt": set it up, then run what failed at the tip
git worktree remove --force "$wt"
```

- **Passes at the base:** the change broke it. A finding, labelled by what
  it shows; a test it broke is `bug`.
- **Fails at the base too:** it was failing before. `fails at the base too`
  in `Tooling:`, not a finding.
- **Cannot run at the base:** its origin is unknown, so it is not judged
  outside the change: name it in `Not verified:`, and the verdict is
  `stopped`.

**Probes keep bounds.** Read first; a probe of your own (a script, a hostile
input, a line broken on purpose to see a test fail) settles a doubt you can
name. Give each a time limit (`timeout 60 <command>`) and, where the runtime
allows, a memory limit (`ulimit -v` in the same shell), a handful of cases, and
a few processes at a time: broken code loops, and a mutant that eats the
memory takes down the machine the user is working on. Before the report, stop
every process you started and remove every folder and worktree you made.

### 4. Criteria

Each commit names, in its `Criteria:` trailer, the criteria whose test first
passes in it:

```bash
git log --format='%h %(trailers:key=Criteria,valueonly,separator=%x2C)' "$base..$tip"
```

Each criterion in scope appears once; a struck-through one, never. For each:

- **Find its test,** among the tests its commit adds or changes
  (`git show --stat <sha>`): the one asserting the criterion's values. A
  criterion no commit names is still looked for. With no test it is
  `untested`; with the behaviour missing, `bug`.
- **See it run.** Run the criteria's tests together, listed by name (`-v` or
  the runner's equivalent), and read each one in the output: a selector that
  matches nothing must not pass for one that did. A test you cannot run is
  `not run`, never `holds`.
- **Judge whether it would fail if the claim were false.** It asserts the
  value the criterion fixes, on every case the criterion names (each example
  of a rule, the strong case included), through the seam the spec agreed.
  Look hardest at a bound shifted by one, a sign, an order, a filter, a
  condition. An assertion looser than the criterion, a rule proved on some of
  its examples, an expected value computed by the code under test: `untested`.
- **Read the code against the criterion** beyond the test's cases: a wrong
  result is `bug`.
- **A criterion that is wrong,** or contradicts another or the code it relies
  on, is `spec`; do not judge the code against it.

### 5. Tickets

The criteria are the spec's; the tickets say how they were shared out, and
something may have fallen between two of them. For each ticket in scope:

- in `whole`, its `**Status:**` is `done`, or `split` with its last remainder
  `done`; one still open is `bug`, since its work is missing. In the `ticket`
  scope the status says nothing: this check may come before or after it;
- its `## What to build` against the code: a behaviour it promises that the
  code does not have is `bug`, even when no criterion names it;
- a ticket that delivers no criterion did what its `Delivers` says it makes
  possible.

Then the other way: every criterion that is not struck through is in the
`Delivers` of a ticket. One in none is still judged in step 4, and named.

### 6. One-way doors and out of scope

- Each door the diff touches is built in its literal shape; a departure is
  `bug`.
- A hard-to-reverse choice the diff makes that no door holds (a stored
  schema, a contract someone consumes, a new dependency, a backfill, a
  pattern new to the codebase) is `spec`.
- An out-of-scope row the diff builds is `bug`.
- A plan section the diff departs from and leaves uncorrected is `standard`.
- So is a claim of `docs/architecture.md`, or of a section file it points
  to in `docs/architecture/`, that the diff made false and left as it was: no
  consolidation reaches a change made without a spec, so this is where the
  file is kept true.

### 7. Review the diff

Two passes, behaviour first: a tidy change that does the wrong thing is still
wrong.

- **Pass 1, behaviour.** Trace every changed path, the error paths included:
  `bug`, `risk`, `untested`.
- **Pass 2, the standard.** Apply the review section of each skill in the
  list that has one, to the files it covers; such a section may tell you to
  load another skill. With no such skill in the list, say so under
  `Findings:` and skip this pass.

In the `whole` scope with tickets, read as well what no ticket's diff shows.
A merge's resolution:

```bash
for m in $(git log --merges --format=%h "$base..$tip"); do
  git show --remerge-diff --format='== %h %s' "$m"
done
```

prints, under each merge's header, each conflict as git left it and what the
merge kept, a side taken whole included, and any edit the merge added that
neither side had; a clean merge's header stands alone. It needs git 2.36 or
later. Never use `--cc` here: it prints nothing for a conflict resolved by
taking one side whole, the same as for a clean merge.

And what one ticket could not see: the same logic written in two tickets, two
modules answering the same question, a later ticket undoing an earlier one's
criterion.

## Labels

Each finding carries one label. The first five are the style skills' own: a
loaded style skill's review section says what each means in its language,
and without one these lines are all there is. A departure from a standard is
never `bug`.

**Every label but `preference` and `spec` costs a round of fixes, so it has to
be worth one.** For a `bug`, a `risk` or an `untested`, name who would meet it
and how: someone using this as it is meant to be used, or anyone at all when it
loses, corrupts or exposes data. What takes an input nobody here produces, and
ends in an error or a wrong message, is a `preference`, with the input that
shows it: the user reads those and decides. A criterion that does not hold is
never a `preference`.

- `bug`: the code does other than the spec or the intent says: a criterion
  not met, a door not in its literal shape, an out-of-scope row built, a
  wrong result on a path you traced.
- `risk`: it works today and can hurt: a secret in a log, a call with no
  timeout, state shared between tasks, a resource never closed.
- `untested`: a criterion, or a changed path, whose break no test would
  catch.
- `standard`: a departure from a loaded style skill that makes the code
  harder to test or change; a plan section or `docs/architecture.md` left
  stale.
- `preference`: any other departure from a loaded style skill.
- `spec`: the spec has to change before the code can be judged: a criterion
  wrong, or contradicting another or the code; a hard-to-reverse choice no
  door holds. The user decides it.

## Report

Hand back exactly this block:

```text
Verdict: pass | fail | stopped
Scope: whole | ticket <NN> | conversation | fixes
Checked: <base>...<tip> at <sha>, in <working copy>
Tooling: <command>: pass | fail | fails at the base too: <what> | not run, ... | none found
Criteria:
- <n>: <test> (<sha>) — holds | does not hold: <why> | in the suite | not run: <why> | no test | no commit
Tickets: <NN>: done, criteria <n>, <n> | <NN>: <what is missing>, ... | none in this spec
Doors: <D1>: held | departed: <how>, ... | none touched
Out of scope: respected | <row>: built, ...
Findings:
1. <label> <file:line> — <why it matters, in one sentence> — <the fix>
Knowledge: all loaded | <item>: not found | <item>: loaded as <name>, ...
Not verified: <what you could not run or reach> | none
```

- **Verdict:** `pass` when no finding but `preference`; `fail` with any
  `bug`, `risk`, `untested` or `standard`; `stopped` with any `spec`, when
  the working copy was not the tip, clean, or when what the verdict rests on
  could not be run: the test suite, a criterion's test, or a test failing at
  the tip, at the base.
- **Criteria:** every criterion in scope has its line, so the user can see
  that none was skipped. `in the suite` only for a ticket already checked,
  whose test is found but not judged again. In the `conversation` scope, one line
  that counts the `Intent` claims that hold, and one line for each that does
  not, or has no test, in its own words.
- **Findings:** all of them, in one report, since they are fixed in one pass
  by someone who has only this text: `spec` first, then pass 1, then pass 2;
  `none` when there are none. Each `bug` says how it was confirmed: traced, or run.

## The `fixes` scope

Another checker read the work, and what it found was fixed. The brief gives
its findings, the tip it read as `base`, and the new tip. Load no knowledge,
and read only what the fixes touch:

- **Each finding:** closed when the fix does what the finding asked and a test
  would now catch it; otherwise it stays, in its own words, with what is
  missing.
- **The fixes themselves:** their diff, and the callers of what it changed.
  Something they broke is a finding of its own.
- **Tooling,** as in step 3.

Hand back the same block, with one line per finding under `Criteria:`
(`finding <n>: closed (<sha>) | open: <why>`), and `not in this scope` for
`Tickets:`, `Doors:` and `Out of scope:`.
