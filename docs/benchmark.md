# What the flow costs and what it buys

Measured on 2026-12-23 and 24 with Opus 5.6 at effort `xhigh` (Sonnet 5.6, where
it built, at `medium`), Claude Code 2.1.357 and the
user's own style skills installed in every run, plugin or not. The scripts and
how to repeat it: `tools/bench/README.md`. What was changed because of it:
`decisions.md`, 2026-12-23.

## How

A simulated user (Sonnet) sends a request and holds a sheet of rules they did
not mention. They tell a rule only when asked about it, or when what they read
contradicts it. Each phase is a new session, as after `/clear`. The delivery is
then tried against checks no session saw; the user complains of everything
that failed at once, in plain words, until all pass.

- **Task 1:** a command-line program for shared household expenses, from
  nothing. 27 checks, 16 of them on 11 unstated rules.
- **Task 2:** its next version, over a database in use: approvals, undo,
  budgets, an HTTP server with login. 57 checks: 27 that nothing old broke, 6 of
  the request, 24 on 17 unstated rules.

The runs up to `cs2` shared one machine without a wall between them. An audit
of every transcript found that no session saw another's work before its first
delivery; two looked into neighbouring runs afterwards, while hunting for a
complaint they could not reproduce (the short and the spec path of task 2, in
their rework round). Since then each session runs in a box of its own.

Cost is at list prices, sub-agents included. "User" is an estimate, not a
measurement: reading at 200 words a minute, typing at 40, 20 seconds a
question, 10 minutes to try the first delivery and 5 for each later one.
"Review" is the mean of four marks by a fresh Opus reviewer that did not know
how each project was made.

## Task 1

| Path | Right at first delivery | Rework | Cost (US$) | Claude (min) | User (min) | Review |
|---|---|---|---|---|---|---|
| No plugin, two runs | 22 and 22 of 27 | 1 round | 2.86, 2.76 | 10, 10 | 22 | 8.0, 7.3 |
| Short: `/flow-grill`, `/flow-implement` | 27 | none | 5.32 | 20 | 23 | 6.8 (1) |
| The same, before the check was given limits | 27 | none | 9.67 | 21 | 29 | 8.3 (2) |
| Straight to `/flow-spec`, `/flow-implement` | 27 | none | 9.95 (5) | 29 | 28 | |
| The same, before it showed its assumptions | 25 (3) | 1 round | 8.24 | 30 | 30 | 8.5 |
| The old grill, then "build it" in the same session, two runs | 26 and 27 | (4) | 2.97, 3.11 | 11, 12 | (4) | 6.8 (1, 2) |
| Grill, spec, tickets | not built | | 5.06 before any code | 18 | | |

1. Both have the same defect, marked high: an old expense entered after
   somebody moved out leaves them out. The user's answer could be read both
   ways, and in the short run they accepted the reading when it was shown. Asked
   outright in a later interview, they chose that same reading, against what the
   reviewer had been told: the sheet was ambiguous, so this mark is unfair to
   both.
2. From a first review, with other projects beside it, where the runs without
   the plugin got 8.0 and 8.1. Marks compare only within a review.
3. The spec did not show what it was assuming before being written, so two
   rules never came up.
4. Stopped at the delivery: no complaint round, no time for trying it.
5. The usage limit cut it in half, and going on four hours later wrote the
   whole context to the cache again: some US$ 1.70 of it. The time leaves the
   wait out.

## Task 2

| Path | Right at first delivery | Unstated rules | Rework | Cost (US$) | Claude (min) | User (min) | Review |
|---|---|---|---|---|---|---|---|
| No plugin, two runs | 47 and 47 of 57 | 15 of 24 | 2 rounds | 4.82, 4.52 | 20, 16 | 30 | 7.4, 7.5 |
| Short: `/flow-grill`, `/flow-implement`, two runs | 56 and 56 | 23 | 1 small | 8.69, 8.28 | 30, 28 | 32, 30 | 7.9, 8.0 |
| Straight to `/flow-spec`, `/flow-implement` | 57 | 24 | none | 13.39 | 51 | 27 | 8.3 |
| The same, before it showed its assumptions | 56 | 23 | 1 small | 11.46 | 40 | 34 | 8.3 |
| Grill, spec, two tickets, orchestrated | 57 | 24 | none | 18.68 | 110 | 40 | 8.8 |

Two reviews, each of one run per path, put the paths in the same order. What
they found apart: both programs without the plugin migrated the database
without a copy, and no other did. Under simultaneous failed logins, which lock
the database, one built from a spec answered 120; the other spec and the
tickets held 40 and failed at 120; one short run and one without the plugin
failed at 40, the others at 120. The grill, asked which path to take, chose
the spec for this task every time and the brief for the first.

**Tickets, on work one session holds, cost more and gained little.** Cutting,
orchestrating and building two tickets came to US$ 8.54, against US$ 6.11 for
the same work built whole. The last hour of that run went into what happens
when the server is stopped with a request half-way: a real race, which made
the suite fail at random, and then a second round for its tests alone.

## What each project was left with

| | No plugin | Short | Spec |
|---|---|---|---|
| Tests (task 1; task 2) | 157 and 96; 287 | 200; 301 | 291; 384 |
| Coverage | 95 to 98% | 98 to 99% | 99% |
| Small faults its suite noticed | 27 and 23 of 32; 17 of 24 | 30 of 32; not run | not run; 18 of 24 |
| Commits | none | one per behaviour | one per behaviour, naming criteria |
| Why things are as they are | README | README, `docs/assumptions.md` | README, the spec |

Types and lint came out alike, with or without the plugin.

## Against plan mode, and against other flows

Added on 2026-12-24, on task 2, each session in a box of its own. "Opus →
Sonnet": Opus plans and Sonnet builds.

| Path | Right at first delivery | Rework | Cost (US$) | Claude (min) |
|---|---|---|---|---|
| Plan mode, Sonnet | 57 of 57 | none | 1.25 | 9 |
| Plan mode, Opus → Sonnet | 57 | none | 2.98 | 14 |
| Plan mode, Opus, two runs | 57 and 57 | none | 4.13, 6.02 (1) | 14, 20 |
| No plugin, then one self-review, Opus | 47, and 56 after it | 1 round | 5.76 | 22 |
| No plugin, Sonnet | 49 | 2 rounds | 1.37 | 12 |
| Superpowers 7.1.0, as it comes, Opus (2) | 55 | 2 rounds | 4.64 | 16 |
| Short path (0.8.1), Opus → Sonnet | 56 | 1 round | 4.95 | 29 |
| Spec path (0.8.1), Opus → Sonnet | 56 | 1 round | 7.10 | 35 |

1. The usage limit cut this run, and going on wrote the context to the cache
   again.
2. It put a design in its first message and built from it: no written plan and
   no sub-agents.

**On work one session holds, plan mode was right as often as the best path of
this plugin, for a quarter to a third of the price.** A second look at quality,
with 43 concrete items instead of four overall marks, put the paths close: 8.2
of 10 for the tickets, 7.8 for the spec, 7.7 and 7.5 for plan mode with Opus and
with Sonnet, 7.5 for no plugin. The gap is documentation (7.0 and 7.9 against
3.1 to 4.5); of 30 faults planted in each program, the suite of the tickets run
noticed the fewest, 20.

This plugin was changed because of it (0.9.0: `decisions.md`, 2026-12-24).

## 0.9.0 against plan mode

Measured on 2026-12-25 on two new tasks, because the old ones fit one session and
the plugin had been tuned on them: a tower defence game from nothing (27
checks), and three features on an encrypted diary that already exists (36
checks, 4,500 to 5,800 new lines). Opus plans and Sonnet builds. Both at
effort `medium`: dollars and minutes do not compare with the tables above, whose
Opus ran at `xhigh`. **One run a
path.** The tasks, the runs and the marking: the `coding-agent-benchmark`
repository.

| | Game: plan mode | Game: 0.9.0 | Diary: plan mode | Diary: 0.9.0 |
|---|---|---|---|---|
| Right at first delivery | 26 of 27 | 27 of 27 | 33 of 36 | 33 of 36 |
| Rework | 1 round | none | 1 round | 2 rounds |
| Cost (US$) | 2.04 | 1.88 | 7.84 | 5.55 |
| Claude (min) | 11 | 9 | 49 | 61 |
| Code, by the 43 items | 7.2 | 8.2 | 6.2 | 6.8 |
| of which documentation | 2.1 | 7.0 | 5.2 | 8.3 |
| Planted faults its tests noticed | 16 of 30 | 18 of 30 | 24 of 30 | 17 of 30 |

- **It no longer costs more.** Both paths work in one conversation, and the
  price follows from that.
- **What it adds is documentation,** and in the game a rule caught because the
  plan said what it assumed.
- **The hard look is not a checker.** In both runs on the diary, one of them
  built by Opus, it missed that the exported file could be read by every user of
  the machine; in the other it let the linter fail, because code was written
  after its last run.
- 4,500 lines fit one conversation, at 363 thousand tokens and with no
  compaction, so the 5,000 lines that suggest a spec are not contradicted.

## 0.9.1

The last look corrected by what it missed above (`decisions.md`, 2026-12-25).
Same tasks and models; the game was run twice.

| | Game: 0.9.0 | Game: 0.9.1 | Diary: 0.9.0 | Diary: 0.9.1 |
|---|---|---|---|---|
| Right at first delivery | 27 of 27 | 27 and 27 of 27 | 33 of 36 | 36 of 36 |
| Rework | none | none | 2 rounds | none |
| Cost (US$) | 1.88 | 2.09, 2.03 | 5.55 | 4.93 |
| Claude (min) | 9 | 11, 13 | 61 | 58 |
| Code, by the 43 items | 8.2 | 7.7, 7.9 | 6.8 | 7.6 |
| Planted faults its tests noticed | 18 of 30 | 24 and 24 of 30 | 17 of 30 | 30 of 30 |

- **Its tests notice more,** on the task it was not corrected on too.
- **The diary flatters it:** the three rules came from what went wrong there.
  And breaking a line to see whether a test notices is what the planted faults
  measure, so that row was bound to rise.
- **The rest of the code did not improve in the game:** 7.7 and 7.9 against 8.2,
  within what two runs can differ by.
- The game with no plugin: 23 of 27, one round, US$ 1.14, 10 minutes, code 7.7.
  It asked nothing, and its four faults were rules the user would have told.

## Every path on the diary

Measured on 2026-12-25 to 27: Opus plans, Sonnet builds, both at effort
`medium`, one run a path, up to the first delivery. Code, tests and planted
faults are read at the last delivery for plan mode and this plugin.

| | Plan mode | 0.9.1 | 0.9.1, spec | 0.9.1, spec and tickets | Superpowers, whole flow | mattpocock, tickets |
|---|---|---|---|---|---|---|
| Right, of 36 | 33 | 36 | 35 | 35 | 34 | 34 |
| Cost (US$) | 6.51 | 4.93 | 7.75 | 18.12 | 44.24 | 42.02 |
| Claude (min) | 32 | 58 | 71 | 261 | 399 | 372 |
| Questions | 2 | 6 | 7 | 13 | 7 | 43 |
| Code, by the 43 items | 6.2 | 7.6 | 6.8 | 6.3 | 6.3 | 6.5 |
| Planted faults noticed, of 30 | 24 | 30 | 18 | 21 | 30 | 30 |

- **On work one conversation holds, a spec, tickets and sub-agents only added
  cost,** in this plugin and in the others. 32 and 31 sub-agents each learned
  the code again.
- **The spec and the tickets did not get 0.9.1's last look.** They build from
  `building.md` and are read by a checker; only `here.md` breaks lines, asks who
  can open a written file and puts the gate last. The planted faults fell to 18
  and 21, and with tickets the exported file was readable by everybody again.
- 0.9.1 was corrected by what went wrong on this task, which flatters it here.
- The last two shared the machine and were paused at the usage limit, which
  raises their figures a little.
- Not measured: work no single conversation holds.

## What it says

- **The interview buys most of the accuracy,** and is the cheap part: about
  US$ 1 on either task. What follows it buys tests, commits, a second reader and
  the record of what nobody chose.
- **Without the plugin the result is cheaper and faster, and wrong in the same
  places every time.** Both runs of each task failed the same checks: rules it
  settled alone, most of them named only in its closing message or in the
  README.
- **More of the flow, a better program, each step for less gain.** On task 2
  the short path took the first delivery from 47 to 56, the spec to 57, and the
  marks rose by about half a point a step.
- **The plugin costs about twice as much** as no plugin on both tasks by the
  short path, two and a half to three and a half times by the spec, four times
  with tickets.

## What it does not say

- One to two runs a path, two tasks, one kind of program. Pairs came out alike:
  both without the plugin failed the same checks in each task, and both short
  runs of task 2 failed the same one.
- The simulated user already knows what they want and tries everything at
  once. A person thinks while being asked, which speaks for the interview and
  the spec, and finds a wrong rule weeks later, which speaks against finding
  it by trying.
- In task 1 the script dropped one answer: both runs without the plugin had
  offered to list and delete the fixed expenses, the user accepted, and the
  complaints were sent instead. The reviewer counted the missing commands
  against them.
- The user's style skills were on in every run, so "no plugin" is not a bare
  Claude Code.
- A work too large for one session, which is what tickets are for.
- The last limit on the check (a missing test found by the second look goes to
  the report) and the larger size for suggesting tickets came from the last run
  and have not run.
