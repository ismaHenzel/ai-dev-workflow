# Building

How work is built from a file, by a session of `/flow-implement` that was not
in the planning, and by each implementer sub-agent.

- **Load the knowledge first, and only it:** an implementer sub-agent, the
  list in its brief; otherwise the items marked `implement` in the ticket's
  `## Knowledge`, or in the spec's when there are no tickets. Each skill with
  the Skill tool; each doc and note read, at the section the item names. In
  the conversation mode, take the rows of `docs/flow.md` whose `When` fits
  the change, or without that file the style skill of the language; say in
  one line what you load, and do not ask.
- **Something beyond the list** is loaded only when you can name the
  criterion that needs it, and goes in your report. A skill or a tool being
  installed is not a reason. The flow's own skills that these instructions
  call, such as `tdd`, are not beyond the list and need no report.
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
  section in the same commit, so no later reader meets a stale plan. A vault
  note explains; only the spec binds.

**Keep the context small.** Every turn reads the whole context again, and
that is the largest cost of a long build. Make independent reads and edits in
one turn. Read the part of a large file you need, and nothing twice. Send
noisy output to a file and read its end or its failures.

## From a brief

In the conversation mode with a `docs/specs/<slug>/brief.md`, `Decided` and
`Assumed` are what to build, and `Rejected` what not to. An entry under `Open`
is asked before starting. In the last commit, move the assumptions to
`docs/assumptions.md`, as [../flow-spec/brief.md](../flow-spec/brief.md) says
under "Where an assumption is kept", and delete the brief. A brief in the
working copy is not a pending change: it belongs to this work.

With or without a brief, a choice you make here that the user would notice and
nobody settled gets its row too. So does a question that only comes up while
building or checking, unless it is one of the five stops below: take the
answer you would recommend, write the row, and name it in the report. Asking
then costs the user a wait for something they can overrule by reading a line.

**A new program ends with a README:** what it does, how to install and run it,
and the rules the user settled. In a project that has one, correct what the
work made false.

## Commits

Subject and body follow the project's convention. With a spec, the message
ends in one block of trailers with no blank line inside it, since git reads
only the last paragraph as trailers:

```text
Spec: <slug>
Ticket: <NN>
Criteria: <n>, <n>
Co-Authored-By: <as usual>
```

`Ticket:` only when working a ticket. `Criteria:` lists the criteria whose
test first passes in this commit, and is left out when none does: it is how
what is done gets read from git when a report is lost, and how the check
finds each criterion's test.

## Stops

**Stop for the user** on these five events only, naming the event and its
evidence; an implementer sub-agent hands back `stopped` instead:

1. a criterion is wrong, or contradicts another or the code;
2. a hard-to-reverse choice that the spec's One-way doors do not hold: a
   stored schema, a contract someone consumes, a new dependency, a backfill, a
   pattern new to the codebase (in the conversation mode, suggest
   `/flow-spec`);
3. the same failure survives two fixes;
4. the work is blocked by something outside it;
5. a remainder of one criterion overflows again.

## Compaction

If you are continuing from a summary of earlier context, your context was
compacted. In the spec mode, re-read the spec, load its `implement` items
again, and resume from the last green commit. Working a ticket, the ticket
has overflowed (below).

## One ticket

The `/flow-implement <slug> <NN>` session and each implementer sub-agent
follow this.

1. Read the ticket, the spec, and the `## Notes` of the tickets that block it.
2. Build its criteria as above; a ticket that delivers no criterion is done
   when the full suite stays green.
3. In the last commit, replace `None.` under `## Notes` with what the next
   reader needs, in a few lines: each departure from the plan (already
   corrected in the spec), what a dependent ticket must know, and what was
   left to a later one. Not a log of the work: the diff and the commits hold
   it. An implementer sub-agent also sets the ticket's `**Status:** done` in
   that commit: its branch reaches `spec/<slug>` only through the merge,
   after the ticket's gate passes.
4. In this session, run the gate, and the ticket's own check if its
   `**Check:**` says `before merge`. When they pass, commit the ticket's
   `**Status:** done` on its own. If it was the spec's last open ticket, run
   the whole check; then stop.

`done` says that the ticket's gate passed, not that a checker read it: the
spec's `**Checked:**` line says that.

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
  `None — continues <NN> on its branch`. Knowledge, Modules and Check as in
  `<NN>`; What to build narrowed to what is left.
- In `<NN>`: `Delivers` keeps the criteria delivered, and `Status` becomes
  `split → <NN>b`.
- Commit both on the ticket's branch.

A ticket blocked by `<NN>` now waits for `<NN>b` too, so no other file
changes.
