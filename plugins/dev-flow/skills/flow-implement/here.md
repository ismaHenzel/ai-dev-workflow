# Building in the conversation that planned it

For work this conversation planned and the user approved. The plan binds: its
rules, what it accepts and refuses, and what it leaves out. Where the modules
go is yours to change.

## Before the first line

- `git status --short`: name any change that is not yours and ask whose it is.
  Outside a repository, or with no commit yet, ask for the first one.
- Note `git rev-parse HEAD` as the base, and run the gate once: the project's
  tests, types and linter, as `docs/flow.md` names them under `## Gate`, or as
  its own configuration runs them. What fails already is not yours.
- Load the style skill of the language, or the rows of `docs/flow.md` whose
  `When` fits. Nothing else.

## Build

- **Test first, one rule at a time,** entering where the plan said. Every line
  of the plan ends with a test that would fail without it: each rule, assumed
  ones included, and each refusal with its message or status.
- Data from an earlier version is tested with data that version made, not with
  rows the new code writes.
- Follow what the code does already: its names, its errors, the place for each
  thing. A rule lives in one function, whoever calls it.
- Make independent reads and edits in one turn. Run single test files as you
  go, and the whole gate when a part is done. Send long output to a file and
  read its end.
- Commit each part when its tests pass, in the project's convention.
- What comes up now and nobody settled: take the answer you would recommend,
  and add it to the assumptions. Stop to ask only over data that would be
  lost, or a rule of the plan that cannot hold.

**Documents.** The README gets, for what is new: an example of each command or
route that runs as written, the fields that come back, each error, the rules
the user settled, and what upgrading does and how to go back.
`docs/assumptions.md` gets what was decided without asking, as
[../flow-spec/brief.md](../flow-spec/brief.md) says under "Where an assumption
is kept".

## One hard look, before the user's

When everything is built and committed, read `git diff <base>` whole, as
somebody who wants to refuse it:

1. The plan, line by line: which test fails if this line is broken? Write the
   ones missing.
2. Use it for real, on a copy of the data: each README example, then what
   nobody tried: the same thing twice, two at once, stopped half-way, hostile
   input, data from before, somebody without access. For each file it writes
   (an export, a copy, a temporary, a log), look at who else can open it: no
   more people than can open the data it came from.
3. The tests: in each new module, break three lines on purpose, one at a time
   (a comparison turned round, a number changed, a call left out), and run its
   test file. A break no test notices is a missing test. Start where the tests
   only see that something ran: a generated document, a drawing, a message.
   Put each line back before the next.
4. The code: a rule written twice, two names for one thing, a function that
   decides and also reads or writes, something nobody uses.

Fix what you find, with a test for each fault. Once: do not look again over
your own fixes.

**The gate comes after the last edit,** whatever that edit was: a fix, a
document, a comment, a correction the user asked for later. Run it whole, from
a clean working copy, and edit nothing between it and the report.

## Report

Short: what works now, what the last look found and fixed, what was assumed
while building, and what you could not verify. Then, only where a mistake
would be costly (money, access, data that cannot be rebuilt), offer a check by
somebody who did not write it, and say what it costs: a third to a half of
the build. On a yes, launch it as [SKILL.md](SKILL.md) says under "Check", in the
conversation scope, with the plan's lines as its `Intent`.
