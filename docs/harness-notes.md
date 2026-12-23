# Harness notes

Facts about Claude Code and about this machine that the standards rely on,
each with how it was established. Checked on 2026-11-16; re-check before
building on one.

## Skills

From `code.claude.com/docs/en/skills`, read through a fetch agent:

- **Frontmatter fields:** `name`, `description`, `when_to_use`,
  `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`,
  `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context`, `agent`,
  `background`, `hooks`, `paths`, `shell`, `metadata`, `license`,
  `compatibility`. All optional; an unrecognised field is ignored silently.
- **`paths` restricts.** "When set, Claude loads the skill automatically only
  when working with files matching the patterns." Patterns are relative to the
  working directory. It is not an extra trigger. A style skill must load when
  a project is created, before any matching file exists, so it does not use
  `paths`.
- **`disable-model-invocation: true`:** the description stays out of context,
  the user can still run `/name`, and Claude is blocked from invoking the skill
  unless `/name` is in the user's message. Such a skill cannot be preloaded
  into a sub-agent.
- **Arguments:** `/name a b` fills `$ARGUMENTS` (the whole string), `$0`, `$1`,
  and `$name` for names listed in `arguments`. `${CLAUDE_SKILL_DIR}` expands to
  the skill's folder.

Observed here:

- A skill linked into `~/.claude/skills/` appears in the running session as
  soon as the link exists (`design-patterns` did).
- A plugin's skill appears in the skill list the model sees as
  `<plugin>:<skill>`, for example `mattpocock-skills:tdd`; a skill linked into
  `~/.claude/skills/` appears under its bare name (`design-patterns`). Read in
  the session's own skill list, 2026-11-24.
- **A skill in `~/.claude/skills/` takes the bare name from a plugin's skill of
  the same name.** With a throwaway `~/.claude/skills/to-spec/` (user-invoked,
  told to reply with one fixed line) and `mattpocock-skills` 1.3.1 enabled at
  user scope, `/to-spec` opened the user's skill. Run by the user in a new
  session in an empty folder, 2026-11-24, Claude Code 2.1.331. Not recorded:
  what the autocomplete menu listed, and whether `/mattpocock-skills:to-spec`
  still reaches the plugin's skill. Not tried with a plugin's skill against
  another plugin's.
- One skill telling the agent to load another by name has not been observed
  working on a real task.
- Claude Code's built-in `code-review` (2.1.333) is in the skill list the
  model sees. Its description says it reviews "the current diff, or a PR
  number/branch/path target", and that its max and ultra levels "start many
  reviewer subagents". Searching the binary's strings did not find its prompt.
- **Even at `low`, the built-in `code-review` runs in a sub-agent.** Measured
  2026-12-02 on 2.1.333: `claude -p "/code-review low spec/x..spec/x-01"
  --permission-mode auto` in a scratch repository with a bug planted in each
  place a review could look. The session's own model never ran (`num_turns`
  0); the command launched one `general-purpose` sub-agent (Opus 5.5,
  foreground, its transcript under `subagents/`) and its answer came back as
  a local command's output. Cost: US$ 0.12 at list price. The sub-agent's
  prompt, read in its transcript, is fixed per level; `low` is "1 diff pass
  (bugs) → no verify → ≤4 findings": one `git diff`, "No subagents, no
  full-file reads", test and fixture hunks skipped (`test/`, `spec/`,
  `*_test.*` …), "Do not flag style, naming, perf, missing tests", each
  finding one line labelled `important`, `pre_existing` or `nit`. It loads no
  skill and reads no spec. Its request carried `~/.claude/CLAUDE.md` and the
  skill list.
- **A range target is used as given, with two dots.** The sub-agent ran
  `git diff spec/x..spec/x-01` and reported only the bug committed in that
  range. Not reported: the bug on the fork's base, the bug committed to
  `main` after the fork, the uncommitted bug in the checked-out branch, and a
  bug committed to `spec/x` after `spec/x-01` forked, which the two-dot diff
  showed as a deleted file. With no target, its prompt says to read
  `git diff origin/HEAD...HEAD; git diff HEAD`, or `git diff main...HEAD`
  (not run). Not tried: the levels above `low`; the Skill tool calling it
  from a model's turn, as `flow-implement` does, instead of the user typing
  it.

## Sub-agents

From `code.claude.com/docs/en/sub-agents`:

- A sub-agent "doesn't see your conversation history, the skills you've already
  invoked, or the files Claude has already read".
- The `skills` frontmatter field preloads the full content of the listed skills
  at start-up. Without it the sub-agent can still find and invoke skills
  through the Skill tool.

No sub-agent file has been defined in this repository.

Observed here on Claude Code 2.1.331, 2026-11-24, with `general-purpose`
sub-agents launched for the test and their transcripts read afterwards:

- **A sub-agent loads a skill its brief names.** Told to load `design-patterns`
  with the Skill tool, it made that one call and received the skill's content,
  with no file read. Not tried with a skill that has
  `disable-model-invocation: true`.
- **A sub-agent can spawn another.** It had the Agent tool; the nested
  sub-agent ran and answered. The launch is asynchronous: the sub-agent handed
  back its report before the nested one finished, the nested result reached it
  afterwards, and only one hand-back is delivered, so its correction came as a
  separate message. A sub-agent that spawns must wait for the nested result
  before handing back.

Observed on Claude Code 2.1.333, 2026-12-01, with `general-purpose`
sub-agents launched from this repository and their transcripts read
afterwards:

- **A sub-agent receives the project's `CLAUDE.md`.** Asked something only
  `CLAUDE.md` answers (the language to reply in), it answered with no tool
  call. Its transcript holds the file's text in an `instructions` attachment
  and in the request sent to the model, together with the project's
  auto-memory index (`MEMORY.md`). Its skill list holds the model-invocable
  skills (`design-patterns`, `python-style`) and not `flow-spec`. Not tried:
  `~/.claude/CLAUDE.md` (none exists), a `CLAUDE.md` in a subfolder.
- **A sub-agent reads a vault note outside the working directory without a
  prompt, in auto mode.** One read `wiki/index.md` with `grep` through Bash,
  accepted by auto mode's classifier; another with the Read tool, accepted by
  the mode itself. Both got the text. The session's mode was `auto`, and no
  settings file sets `additionalDirectories`.
- **Outside auto mode, reading the vault asks.** Run from this repository with
  `claude -p --permission-mode manual --permission-prompts none` (`manual` is
  the default mode's name in 2.1.333; `none` denies whatever would ask), a
  Read and a `head` of `wiki/index.md` were both refused, each listed in
  `permission_denials`. With `--add-dir <the vault>` added, the Read passed.
  So did it with the setting instead of the flag
  (`--settings '{"permissions":{"additionalDirectories":["<the vault>"]}}'`),
  both for the session and for a `general-purpose` sub-agent it launched,
  whose transcript shows its own Read accepted by the mode. Not tried: a Bash
  read with the directory added; a sub-agent in manual mode without the
  setting (its session was refused).

## Worktrees

From `code.claude.com/docs/en/worktrees` and `/sub-agents`, read through a
fetch agent on 2026-12-01:

- **A sub-agent's worktree starts on the remote's default branch,** not on
  the session's HEAD: "By default, the copy branches from your default branch
  rather than the parent session's `HEAD`." The setting `worktree.baseRef`
  takes `"fresh"` (default: the remote's default branch, falling back to the
  local HEAD when there is no remote) or `"head"` (the local HEAD); it cannot
  name a branch. `flow-implement` therefore has the implementer create its branch
  from the integration tip itself.
- `--worktree <name>` creates `.claude/worktrees/<name>/` on a branch
  `worktree-<name>` (seen in `~/coding/diario_antigo`). For a sub-agent's
  worktree the docs give neither the path nor the branch name, and do not say
  that either is reported back; `flow-implement`'s brief asks the implementer for
  its working copy's path.
- A worktree with no changes and no new commits can be removed at once; one
  with either stays until a periodic sweep (`cleanupPeriodDays`).
- `.worktreeinclude` at the project root, in `.gitignore` syntax, copies
  matching gitignored files (such as `.env`) into every worktree Claude Code
  creates.
- Unverified, from the fetch agent's summary rather than the page's text: the
  Agent tool's `isolation: "worktree"` parameter is described for forks. Not
  tried with a `general-purpose` sub-agent.

## Git

Measured on git 2.56.0 in a scratch repository, 2026-12-01:

- **Trailers are read from the message's last paragraph only.** With
  `Spec:`, `Ticket:` and `Criteria:` in the same block as `Co-Authored-By:`,
  `git log --format='%(trailers:key=Criteria,valueonly,separator=%x2C)'`
  prints `4, 7`; with a blank line between them and `Co-Authored-By:`, it
  prints nothing for them. Each `%(trailers:…)` value ends in a newline unless
  `separator=` is given.
- `git branch spec/x/03` fails while `spec/x` exists ("cannot lock ref").
- A branch checked out in one worktree cannot be checked out in another
  ("already used by worktree"); after `git worktree remove`, it can.
- **`git show --cc <merge>` hides a conflict resolved by taking one side
  whole; `git show --remerge-diff <merge>` shows it.** A merge whose
  conflict was resolved by hand printed the resolved hunk; two clean
  `--no-ff` merges printed nothing (2026-12-02). Corrected 2026-12-19, on
  git 2.47.3 in a scratch repository: a conflict resolved with
  `git checkout --theirs` printed only the header under `--cc`, exactly like
  a clean merge. `--remerge-diff` (git 2.36 or later) printed the conflict
  markers and the side kept, printed a file a `--no-commit` merge added
  that neither side had, and printed nothing for a clean `--no-ff` merge.
  `flow-check` uses it since.
- **A worktree at the base, from inside another worktree.**
  `git worktree add --detach "$(mktemp -d)" <base>` into the empty folder
  `mktemp -d` made, then `git worktree remove --force` with an untracked
  file inside, left `git worktree list` and `git status` as they were
  (git 2.47.3, 2026-12-19). Run from a second worktree, it worked the same. `git log --reverse --format=%H
  --grep="^Spec: <slug>$"` found the first commit carrying that trailer, and
  its parent was the commit the work started from. Measured 2026-12-02 in a
  scratch repository, for `flow-check` and `flow-implement`.
- The orchestrated mode's sequence ran end to end: an integration branch, one
  ticket merged with `--no-ff`, two parallel worktrees started on `main` and
  branched from the integration tip, a conflict aborted and resolved in the
  ticket's branch by merging the tip, a ticket continued in a second worktree
  after the first was removed, `git log --first-parent` listing one merge per
  ticket, `git diff <merge>^1 <merge>` showing one ticket's net diff, and
  `git branch -d` deleting the merged ticket branches.

## Session transcripts and context

Observed on Claude Code 2.1.333, 2026-12-01, by reading this project's
transcripts:

- Each session is a file `~/.claude/projects/<project key>/<session id>.jsonl`,
  where the key is the working directory's path with `/` turned into `-`. A
  sub-agent's transcript is `<session id>/subagents/agent-<id>.jsonl` beside
  it (the web-fetch agent of that day's session was there).
- Each model turn records `message.usage`. The context the model read on that
  turn is `input_tokens + cache_creation_input_tokens +
  cache_read_input_tokens`. The peak over this project's six main transcripts
  ranged from about 77k to 253k tokens.
- So the context a ticket consumed can be read after the run, and whether a
  sub-agent was compacted can be looked for in its transcript. Neither was
  done.
- What was in a session's context at start is in its transcript: each
  `CLAUDE.md` as an `attachment` of type `instructions`, the skill list as one
  of type `skill_listing`, and the whole request in an `api-request-blob`
  line. Each tool result's line carries a `permissionDecision`: who accepted
  the call (`source`) and on what ground (`reasonType`: `mode`, `classifier`).
  Read 2026-12-01.

Observed on Claude Code 2.1.356, 2026-12-19 to 2026-12-23, watching an
orchestrated run in `url2kindle` (session `210fcd48`, model
`claude-opus-5-5`) with `tools/transcripts/watch.py` and `summ.py`:

- **The main session compacted on its own at about 304k tokens**
  (`compact_boundary`, `trigger: auto`, `preTokens: 303606`, 62 s; session
  `7698df30`, 2026-12-19). **An implementer sub-agent reached 312,724 tokens
  and did not compact** (ticket 02, 2026-12-21). So a sub-agent's limit is
  not the one seen in the main session, and what it does at its limit is
  still unknown.
- **A sub-agent's hand-back reaches the main session as a user message**,
  "Another Claude session sent a message: `<agent-message from="<id>">`
  [Subagent hand-back] …", with the Agent tool called without
  `run_in_background`; the main session ends its turn while it waits.
- **The Skill tool refuses a skill whose plugin is not loaded** with
  "Unknown skill: … The plugin "python-standard" did not load in this
  session (not in its marketplace)"; the bare name fails the same way.
  Reading the `SKILL.md` by its path in `~/.claude/plugins/cache/` works.
- **A turn waiting on `AskUserQuestion` was not on disk while it waited.**
  From 03:24 on 2026-12-21 the transcript did not grow, yet after the
  user's answer on 2026-12-23 it held a text line at 03:15:11 and the
  question at 03:15:15. So a transcript that stops growing may be a pending
  question, not a hung tool call.
- **The cost of a large ticket is its context read again on every turn:**
  the ticket 02 implementer (13 criteria, 35 files) took 82 turns, 111k
  output tokens and 17.4M cache-read tokens, with its context between 200k
  and 313k for most of the run.

### Cost

Read on 2026-12-22 from this machine's transcripts, with the prices of
`platform.claude.com/docs/en/about-claude/pricing` that day (Opus 5.5 and 5.6,
per million tokens: input US$ 4, output US$ 20, cache read US$ 0.20, cache
write US$ 5 for five minutes and US$ 8 for one hour):

- **A `general-purpose` sub-agent starts at 19k to 31k tokens** before it
  reads anything, on Opus 5.5, depending on what the session had installed;
  an `Explore` one started at 15k and `web-fetch` ones at 4k (both on Haiku
  5.5, another tokenizer perhaps). So an agent type
  with fewer tools starts smaller. No agent type of the flow's own was tried.
- **Every cache write by a sub-agent was a five-minute one,** and every one by
  a main session a one-hour one. A sub-agent woken later than that writes its
  whole context again.
- **Coming back to a long session after the cache expired writes it all
  again:** 278k tokens in one turn after a night, 212k in another.
- `python-style` and `design-patterns` together added 7.2k tokens to the
  context.

- **`total_cost_usd` and `modelUsage` in `claude -p --output-format json` add
  up over a session's resumes;** `usage` is the one call's. Pricing the
  transcripts by the table above gives the same total (2026-12-23).
- **Starting an implementer costs about 50k tokens** of cache writes, spec,
  ticket and skills included, before it writes anything (2026-12-23).

**Running it without a window** (`claude -p`, 2026-12-23):

- It waits 10 minutes for background sub-agents after the last turn and then
  stops them; `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` waits as long as they
  take. A whole check takes longer than that.
- A session's background commands are killed when the machine runs short of
  memory while the session is idle. `systemd-run --user --scope -p
  MemoryMax=3G -p MemorySwapMax=0 <command>` keeps a runaway child inside its
  own limit.
- A skill with `disable-model-invocation` runs when the prompt is its command
  (`claude -p "/dev-flow:flow-implement <slug>"`), and `--resume <id>` goes on
  after a stop.

Not established: whether the model sees its own context usage while it works;
what a sub-agent does when its context runs out (compaction or failure;
`decisions.md`, Open). The main session, after a compaction, continues from a
summary of the earlier context, according to Claude Code's own instructions to
the model; not observed in a transcript.

## Plugins

- `claude plugin validate --strict` passes for `standards-core`,
  `python-standard` and the marketplace. It flags an unknown field in
  `plugin.json` and accepts `dependencies`.
- **This repository is a local marketplace, and its plugins are installed at
  user scope** (2026-12-01, Claude Code 2.1.333): `claude plugin marketplace
  add <this repository's path>` stored it in `~/.claude/settings.json` under
  `extraKnownMarketplaces` as `{"source": "directory", "path": …}`.
  Installing `python-standard` also installed `standards-core`, its
  `dependencies` entry (`installed_plugins.json` marks it `"auto": true`).
- **A plugin from a directory marketplace is read from its folder.**
  `claude plugin update dev-flow@dev-standards` answered "read from its
  folder … nothing to update. Edits there take effect at the next session
  start or /reload-plugins". A `claude -p` session started seconds after a
  line was appended to `design-patterns`' `SKILL.md` got that line back from
  the Skill tool, with no update and no version bump. A copy of the working
  tree, uncommitted files included, still lands in
  `~/.claude/plugins/cache/dev-standards/<plugin>/<version>/` at install, and
  `installed_plugins.json` names it `installPath`; the session did not read
  it. `/reload-plugins` was not tried.
- **Bare names still work for a plugin's skills.** The skill list shows
  `dev-flow:tdd`, `standards-core:design-patterns`,
  `python-standard:python-style`; the Skill tool called with `design-patterns`
  and with `tdd` launched them, and `/flow-tickets` typed bare opened
  `/dev-flow:flow-tickets` (`claude -p` sessions, transcripts read). Not tried:
  two installed plugins with a skill of the same name.
- `cc-plugin-agents-md@builtin` is enabled (`claude plugin list`); what it
  does was not read.
- **Whether `AGENTS.md` is read beside a `CLAUDE.md` is still unknown.** On
  2026-12-13 (2.1.346), `claude -p` in two fresh git folders under the
  session's scratch directory, one with only an `AGENTS.md`, one with both
  files, each holding a canary word, loaded neither project file: the
  session quoted only `~/.claude/CLAUDE.md`. So the test says nothing about
  `AGENTS.md`; a folder outside `/tmp`, or one already trusted, may behave
  otherwise. Not repeated.
- `${CLAUDE_PLUGIN_ROOT}` is the plugin's root folder in Claude Code, according
  to EGM's `execution-instructions.md` (`sources/egm/`). Not tried here.

Installed on this machine (read from `~/.claude/settings.json` and
`~/.claude/plugins/installed_plugins.json`, 2026-11-24):

- `mattpocock-skills@claude-plugins-official` 1.3.1 was enabled at user scope
  until 2026-11-25, when `claude plugin uninstall --scope user` removed it
  (topic 4). Its `to-spec`, `to-tickets`, `implement` and `implement-spec`
  carry `disable-model-invocation: true`, so they were missing from the skill
  list the model sees, though `/name` ran them. Its manifest exposes 27 of the
  38 skill folders it ships (the rest are in `in-progress/` and `misc/`); 11
  of the 27 are model-invocable, the eleven seen in the 2026-11-24 session.
- That "1.3.1" is commit `49dd158` (2026-10-09), which is later than the
  `v1.3.1` tag (`24fe0ef`): compare copies by commit, not by tag. Upstream is
  cloned at `~/coding/mattpocock-skills`; on 2026-11-25 its HEAD was 1.3.2,
  `6f7f783`. From `49dd158` to there, the copied skills changed in wording only
  (`grilling`, `implement-spec`: "a fresh context window"; examples in
  `domain-modeling`'s glossary format and `codebase-design`'s
  `DESIGN-IT-TWICE.md`; `setup-matt-pocock-skills`' tracker templates). Not
  merged.
- After the uninstall and the links, the next turn's skill list showed
  `grilling`, `tdd`, `domain-modeling` and `codebase-design` under their bare
  names and no `mattpocock-skills:` entry (2026-11-25, same session).
- `mattpocock-skills@mattpocock` 1.2.3 is still installed at local scope for
  `~/coding/diario_antigo` (and a worktree of it). Its manifest has ten of the
  eleven names linked on 2026-11-25 (not `implement-spec`), which include the
  six verbatim copies still linked, so in that project each of the six is
  expected under both names, the bare one being the user's link. Since the
  rename of 2026-12-01 the bare `to-spec`, `to-tickets` and `implement` there
  are the plugin's again, and the user's are `flow-spec`, `flow-tickets` and
  `flow-implement`. Not observed. Since the links gave way to `dev-flow`
  installed as a plugin (2026-12-01), the six copies there are two plugins'
  skills of the same name, `dev-flow:grilling` and `mattpocock-skills:grilling`;
  which one a bare `/grilling` opens was not tried.

## This machine

- Claude Code 2.1.331 (2026-11-24); 2.1.333 on 2026-12-01.
- git 2.56.0 (2026-12-01).
- Python 3.14.8, `uv` 0.13.6 and `node` are installed. `ruff`, `mypy`,
  `pyright` and `tsc` are not; `uvx ruff` works (0.17.5).
- `gh` is not installed (checked again 2026-12-01; nor `glab`). Public GitHub
  repositories are read through `curl` on `api.github.com` and
  `raw.githubusercontent.com`.
- The Obsidian CLI needs the desktop app open. Calling it with the app closed
  starts the app instead of answering.
- The vault `Software` is at `~/Documents/Obsidian_Vault/Software`.
- This repository is under git, with `origin` on GitHub,
  `ismaHenzel/ai-dev-workflow` (2026-12-13). `dev-standards`, from which it
  was split that day, has no remote. The vault is in git since 2026-12-13.
- Claude Code 2.1.346 (2026-12-13). Two directory marketplaces at user scope:
  `ai-dev-workflow` (`~/coding/ai-dev-workflow`), with `dev-flow`, and
  `dev-standards` (`~/coding/dev-standards`), with `python-standard` and
  `standards-core`. Moving `dev-flow` took `claude plugin uninstall
  dev-flow@dev-standards`, `claude plugin marketplace add` of the new folder
  and `claude plugin install dev-flow@ai-dev-workflow`; a fresh `claude -p`
  session then listed `dev-flow:flow-check`, `python-standard:python-style`
  and `standards-core:design-patterns` (the other `flow-*` skills are
  user-invoked, so absent from the model's list).
