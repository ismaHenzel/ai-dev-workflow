---
name: flow-setup
description: Prepare this machine, and the project in the current directory, for the dev-flow skills - the knowledge vaults in ~/.claude/CLAUDE.md, their read permission, git, a pointer to the project's docs in its CLAUDE.md, and docs/flow.md, the project's profile of what the flow loads and which commands judge a change. Shows each change and asks before writing; safe to run again.
disable-model-invocation: true
---

# Setup

Write what the flow relies on outside its own plugin. These files belong to
the user and other tools read them too, so every step looks at what exists,
shows what it would write, and writes only after the user says yes. A step
already satisfied says so in one line and is skipped: running this again is
safe.

The machine steps always run. The project steps run on the current
directory, unless it is the home directory or holds no code.

## Machine

### 1. The vault pointer

`/flow-spec` proposes notes only from vaults that `~/.claude/CLAUDE.md` names,
and that file reaches every session.

Read `~/.claude/CLAUDE.md`. Show the vaults it names, if any, and ask which
to add, correct or keep. For each vault the user names:

- Take its absolute path, and check that the folder exists.
- Find its **contract file**: `AGENTS.md` or `CLAUDE.md` at its root, saying
  how the vault is laid out and where each kind of note goes. With both, ask
  which one is the contract. With neither, say so and leave that vault out:
  an agent could not tell where a note belongs.
- Read the contract, and write in a few words what the vault holds; the user
  confirms them. `/flow-spec` judges a vault's relevance by those words.

Then write the block below into `~/.claude/CLAUDE.md`, or edit the block
already there. Keep the rest of the file as it is, and never write the block
twice. If the file names a vault in another form, show that text and offer to
replace it with the block.

```markdown
# Knowledge vaults

The user's knowledge bases outside any repository. Before reading or writing
one, read its contract file: it says how that vault is laid out and where each
kind of note goes.

- `<name>`: `<absolute path>`. <What it holds, in a few words>. Contract: `<AGENTS.md | CLAUDE.md>`.
```

Done when the file names every vault the user wants, or the user declined.

### 2. Read permission for each vault

In the default permission mode, every read of a vault, which lies outside the
working directory, asks the user; with the vault in
`permissions.additionalDirectories`, the session and its sub-agents read it
without asking.

Read `~/.claude/settings.json`. For each vault of step 1 missing from
`permissions.additionalDirectories`, show the entry, and on yes add the
vault's absolute path to that list, creating the keys if they are absent.
Edit the file in place, keeping every other key, then check that it still
parses:

```bash
jq empty ~/.claude/settings.json
```

Without `jq`, read the file back and check it by eye.

Done when every vault of step 1 is in the list, or the user declined.

## Project

### 3. Git

Every mode of `/flow-implement` commits each unit it builds, and its
orchestrated mode works on branches.

Run `git rev-parse --show-toplevel`. Inside a repository, name it in one line;
a project nested in another repository shows the outer one, and the user
should see that. Outside one, offer `git init`. The first commit is the
user's: what it holds is their call. Say that `/flow-implement` asks for one
before it starts, since a check's base is a commit.

Done when the directory is in a repository, or the user declined.

### 4. Where the project's docs are

`/flow-spec` reads the project's glossary, ADRs, architecture and roadmap,
and `/flow-consolidate` writes them; the project's `CLAUDE.md` reaches every
session and its sub-agents, so a session outside the flow finds them too.

Read the `CLAUDE.md` at the repository's root. Show the block below, and on
yes add it, or edit the block already there; keep the rest of the file as it
is, and never write the block twice. With no `CLAUDE.md`, create one holding
the block. Create none of the files it names: each is created when there is
something to write in it.

```markdown
# Project docs

Read what exists before planning a change; a file is missing until there is
something to write in it.

- `GLOSSARY.md`: the domain's terms.
- `docs/adr/`: decisions hard to reverse, and why; `docs/adr/superseded/`
  holds the ones a later spec reversed.
- `docs/architecture.md`: the shape that holds today; a long section may
  sit in `docs/architecture/`. A change that makes it false corrects it in
  the same commit.
- `docs/assumptions.md`: what the code does because nobody was asked. Read it
  before asking the user why, or changing it.
- `docs/roadmap.md`: work decided and not yet specced, in order.
- `docs/specs/<slug>/`: specs not yet consolidated, and their tickets. A
  consolidated spec is in git: `git log --grep="^Spec: <slug>$"`.
- `docs/flow.md`: what the `flow-*` skills load here, and the commands that
  judge a change. Only those skills need it.
```

Done when the block is in the project's `CLAUDE.md`, or the user declined.

### 5. The project's profile

A machine may hold dozens of skills and servers, and a spec that chooses
among all of them tends to load too much. `docs/flow.md` narrows the choice
once: `/flow-spec` starts from it, and every gate and check takes its
commands from it.

- **Gate.** Find the commands for the full test suite, the type checker and
  the linter in the CI configuration, the manifest and `CLAUDE.md`. Offer to
  run each once, and write only what ran; one the project lacks is `none`.
  Never install or invent one.
- **Knowledge.** Read `../flow-spec/knowledge.md`, beside this skill's
  folder. Look at what the project is made of (its languages, frameworks,
  the external systems it talks to, its own docs) and rank by it what this
  machine has installed. Here the question "what in this work uses it?" is
  asked of the work this repository usually gets, and each row says `When`: a
  row that fits every change is rare, and usually the language's style skill.
  Show the table, what was left out and why, and write what the user accepts.

When the file exists, show only what changed since: a row whose item is no
longer installed, a command that no longer runs, a new skill that fits.
Rows the user wrote stay.

```markdown
# Flow profile

What the `flow-*` skills load in this repository, and the commands that judge
a change. `/flow-setup` writes it, `/flow-spec` proposes rows; edit it freely.

## Gate

- Tests: `<command>`
- Types: `<command>` | none
- Lint: `<command>` | none

## Knowledge

| Item | Role | When |
|---|---|---|
| skill `<name>` | implement, check | <the change that uses it> |
| doc `<path>` | plan | <the change that uses it> |

## Left out

| Item | Why |
|---|---|
| skill `<name>` | <why it is not proposed here> |
```

With no code yet, write nothing: there is nothing to rank by.

Done when the file holds what the user accepted, or the user declined.

## Report

End with one line per step: already done, written now, declined, or skipped,
and why.
