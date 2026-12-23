# What the flow costs and what it buys

Measured on 2026-12-23 with Opus 5.6 (effort `high`), Claude Code 2.1.x and the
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
| Straight to `/flow-spec`, `/flow-implement` | 25 (3) | 1 round | 8.24 | 30 | 30 | 8.5 |
| The old grill, then "build it" in the same session, two runs | 26 and 27 | (4) | 2.97, 3.11 | 11, 12 | (4) | 6.8 (1, 2) |
| Grill, spec, tickets | not built | | 5.06 before any code | 19 | | |

1. Both have the same defect, marked high: an old expense entered after
   somebody moved out leaves them out. The user's answer could be read both
   ways, and in the short run they accepted the reading when it was shown. Asked
   outright in a later interview, they chose that same reading, against what the
   reviewer had been told: the sheet was ambiguous, so this mark is unfair to
   both.
2. From a first review, with other projects beside it, where the runs without
   the plugin got 8.0 and 8.1. Marks compare only within a review.
3. The spec did not show what it was assuming before being written, so two
   rules never came up. It does now; run again to that point, all five rules it
   had wrong were corrected in the user's first answer.
4. Stopped at the delivery: no complaint round, no time for trying it.

## Task 2

| Path | Right at first delivery | Unstated rules | Rework | Cost (US$) | Claude (min) | User (min) | Review |
|---|---|---|---|---|---|---|---|
| No plugin, two runs | 47 and 47 of 57 | 15 of 24 | 2 rounds | 4.82, 4.52 | 20, 16 | 30 | 7.4 |
| Short: `/flow-grill`, `/flow-implement` | 56 | 23 | 1 small | 8.69 | 30 | 32 | 7.9 |
| Straight to `/flow-spec`, `/flow-implement` | 56 | 23 | 1 small | 11.46 | 40 | 34 | 8.3 |

The reviewer ran each server under 120 simultaneous failed logins: the one
built from the spec answered them all, and the other two locked the database
and failed other people's requests. The one without the plugin was also the
only one to migrate the database without a copy. The grill, asked which path to
take, chose the spec for this task and the brief for the first.

## What each project was left with

| | No plugin | Short | Spec |
|---|---|---|---|
| Tests (task 1; task 2) | 157 and 96; 287 | 200; 301 | 291; 384 |
| Coverage | 95 to 98% | 98 to 99% | 99% |
| Small faults its suite noticed | 27 and 23 of 32; 17 of 24 | 30 of 32; not run | not run; 18 of 24 |
| Commits | none | one per behaviour | one per behaviour, naming criteria |
| Why things are as they are | README | README, `docs/assumptions.md` | README, the spec |

Types and lint came out alike, with or without the plugin.

## What it says

- **The interview buys most of the accuracy,** and is the cheap part: about
  US$ 1 on either task. What follows it buys tests, commits, a second reader and
  the record of what nobody chose.
- **Without the plugin the result is cheaper and faster, and wrong in the same
  places every time.** Both runs of each task failed the same checks: rules it
  settled alone, most of them named only in its closing message or in the
  README.
- **The spec earned its price on the task with a server and stored data,** not
  on the first one.
- **The plugin costs about twice as much** as no plugin on both tasks by the
  short path, two and a half to three times by the spec.

## What it does not say

- One to two runs a path, two tasks, one kind of program. The runs without the
  plugin were alike to the check; nothing says the others would be.
- The simulated user already knows what they want and tries everything at
  once. A person thinks while being asked, which speaks for the interview and
  the spec, and finds a wrong rule weeks later, which speaks against finding
  it by trying.
- The user's style skills were on in every run, so "no plugin" is not a bare
  Claude Code.
- Tickets were not measured to the end, nor a work too large for one session.
- The check's last limits ran on two builds; the last wording of the grill and
  of the spec's first message, only on the interviews.
