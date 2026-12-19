---
name: flow-check
description: Check work that /flow-implement built - one ticket, a whole spec, or a change made without a spec - against the spec's criteria, one-way doors and out of scope, the project's own tests and tools, and the review section of each style skill in its knowledge list. Run by a checker sub-agent from its brief, never on work you wrote.
---

# Check

Judge work you did not write, and report. The author's account is not
evidence; the code, the tests you run and git are.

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

| Step | `ticket <NN>` | `whole`, with tickets | `whole` without tickets, `conversation` |
|---|---|---|---|
| 3. Tooling | yes | yes | yes |
| 4. Each criterion's commit and test found | its `Delivers` | every criterion | every criterion, or `Intent` line |
| 4. Each test run and judged | its `Delivers` | no: each ticket's check did | every one |
| 5. Doors and out of scope | over its diff | over the whole diff | over the whole diff |
| 6. Review, two passes | its diff | merge resolutions, what crosses tickets | the whole diff |

## Steps

### 1. Load the knowledge

Load each item of the brief's list: each skill with the Skill tool, each doc
and note read. In place of an item you cannot find, load only an unambiguous
match, and say so: the same skill name with or without a `<plugin>:` prefix,
or a note with the same file name at exactly one place in the vault. Report
any other item as not loaded, and go on. A vault note is context: raise no
finding from one.

### 2. Read the work

```bash
git status --short
git rev-parse HEAD "$tip"
git log --format='%h %s' "$base..$tip"
git diff "$base...$tip"
```

If the working copy holds uncommitted changes, or its `HEAD` is not the tip,
hand back `Verdict: stopped` and say which in `Checked:`: the tests would run
on other code.

Read the spec whole, and the ticket. Leave the ticket's `## Notes` for last:
they are the author's account, never evidence.

### 3. Run the tooling

Find the project's own commands: its CI configuration, its manifest
(`pyproject.toml`, `package.json`, a `Makefile`), its `CLAUDE.md` or
`AGENTS.md`, the spec's Test seams. At the tip, run the full test suite, the
type checker and the linter, as the project runs them. A command the project
lacks is reported as `none`, never invented. A command it has that you
cannot run (refused, a tool missing, an environment the suite needs) is
`not run` in `Tooling:` and named in `Not verified:`; with the test suite
among them, the verdict is `stopped`.

A failure is judged against the base, never by the file it is in: a change
to one module can break a test in a file it never touched. For each test
that fails at the tip, and each type-checker or linter error, run the same
at the base, in a worktree of your own outside the working copy, set up as
the project sets up a checkout:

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
- **Run that test alone,** and read in the output that it ran and passed: a
  selector that matches nothing must not pass for one that did. A test you
  cannot run is `not run`, never `holds`.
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

### 5. One-way doors and out of scope

- Each door the diff touches is built in its literal shape; a departure is
  `bug`.
- A hard-to-reverse choice the diff makes that no door holds (a stored
  schema, a contract someone consumes, a new dependency, a backfill, a
  pattern new to the codebase) is `spec`.
- An out-of-scope row the diff builds is `bug`.
- A plan section the diff departs from and leaves uncorrected is `standard`.
- So is a claim of `docs/architecture.md`, or of a section file it points
  to in `docs/architecture/`, that the diff made false and left as it was: no consolidation reaches a change made without a spec, so this
  is where the file is kept true.

### 6. Review the diff

Two passes, behaviour first: a tidy change that does the wrong thing is still
wrong.

- **Pass 1, behaviour.** Trace every changed path, the error paths included:
  `bug`, `risk`, `untested`.
- **Pass 2, the standard.** Apply the review section of each skill in the
  list that has one, to the files it covers; such a section may tell you to
  load another skill. With no such skill in the list, say so under
  `Findings:` and skip this pass.

In the `whole` scope with tickets, each ticket's diff was reviewed by its own
check. Read only what none of them saw. A merge's resolution:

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
Then read the whole diff for what one ticket could not see: the same logic
written in two tickets, two modules answering the same question, a later
ticket undoing an earlier one's criterion.

## Labels

Each finding carries one label. The first five are the style skills' own: a
loaded style skill's review section says what each means in its language,
and without one these lines are all there is. A departure from a standard is
never `bug`.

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
Scope: ticket <NN> | whole | conversation
Checked: <base>...<tip> at <sha>, in <working copy>
Tooling: <command>: pass | fail | fails at the base too: <what> | not run, ... | none found
Criteria:
- <n>: <test> (<sha>) — holds | does not hold: <why> | in the suite | not run: <why> | no test | no commit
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
- **Criteria:** `in the suite` in the `whole` scope with tickets, where the
  test is found but not judged again. In the `conversation` scope, one line
  per `Intent` claim, numbered as the brief gives them.
- **Findings:** `spec` first, then pass 1, then pass 2; `none` when there are
  none. Each `bug` says how it was confirmed: traced, or run.

## Re-check

When the session sends you fix commits, check only those commits, from the
tip you checked to the new one, against your findings; run the tooling again;
hand back the same block, without each finding the fix closed and with each
one it opened.
