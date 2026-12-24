# Measuring the flow

Builds the same program with and without the plugin, through a simulated user
who knows more than they said, and compares what comes out. The results so far
and what they do not show: `docs/benchmark.md`.

| File | What it is |
|---|---|
| `request.md`, `hidden/sheet.md`, `hidden/accept.py` | Task 1, a program from nothing: what the user asks; the rules they only tell when asked or contradicted; 27 checks the sessions never see |
| `request2.md`, `hidden/sheet2.md`, `hidden/accept2.py` | Task 2, the next version of that program, with data to migrate: 57 checks, 27 of them that nothing old broke |
| `hidden/ref/` | A program that passes task 1, to test the checks themselves |
| `drive.py` | Plays the user: answers, approves, tries the delivery, complains of what failed, until all passes. Each phase is a new session |
| `analyze.py`, `cost.py` | Accuracy, rework, time and an estimate of the user's; price from the transcripts, sub-agents included |
| `harness.py`, `mutate.py`, `judge.py` | What each project leaves behind; whether its suite notices small faults; a blind review of the code |

```bash
python3 tools/bench/hidden/accept.py tools/bench/hidden/ref   # 27/27
python3 tools/bench/drive.py plain p1                         # one run
python3 tools/bench/drive.py light l1
python3 tools/bench/analyze.py p1 l1; python3 tools/bench/cost.py p1 l1
TASK=2 python3 tools/bench/drive.py specd c1                  # task 2
```

Arms: `plain` (no plugin), `light` (`/flow-grill`, then `/flow-implement`),
`specd` (`/flow-spec`, then `/flow-implement`), `full` (grill, spec, and
tickets when suggested, or always with `TICKETS=1`), `spec` (a spec from the interview of
`START_FROM=<run>`), `grill` (the interview alone). `PLUGIN_REPO=<checkout>` runs
another version of the plugin.

- **It spends real usage:** US$ 3 to 12 a run at list prices.
- **Everything goes to `BENCH_HOME`** (`~/.cache/dev-flow-bench`). Sessions run
  in auto mode; give each run a memory limit, since a session tests what it
  builds: `systemd-run --user --scope -p MemoryMax=3500M -p MemorySwapMax=0 …`.
- **Task 2 needs `hidden/base/`,** the program its data was made with: a
  project task 1 produced that passes 27/27, without `.git` and `.venv`. It is
  not committed.
- **Each session runs in a box** (`bwrap`): its own run, its own `/tmp`, the
  plugin, and neither the other runs nor the checks. A session that cannot
  explain a complaint searches the whole machine. Notes about the benchmark
  that it could read, such as a knowledge vault's, go in `BENCH_HIDE`.
- **Read the transcripts** for the names of other runs before trusting one.
