# Where each kind of content lives

One rule decides it: **the skill holds what changes the code the agent writes;
the Obsidian vault holds why, the study behind it and the history.** A rule
lives in one place. The vault explains a rule; it never restates it.

## The layers

| Layer | Holds | Loaded |
|---|---|---|
| Tooling (formatter, linter, type checker, tests) | Everything a tool can enforce | Run by hook or CI |
| User `~/.claude/CLAUDE.md` | What every session on this machine needs and no skill carries: which knowledge vaults exist, where, and each one's contract file (written by `/flow-setup`) | Every session |
| Project `CLAUDE.md` | Facts of one repository every session needs: its commands, and where its docs are (written by `/flow-setup` and `/flow-consolidate`) | Every session in that repo, sub-agents included |
| Project docs: `GLOSSARY.md`, `docs/adr/`, `docs/architecture.md`, `docs/roadmap.md` | Its domain terms, its decisions hard to reverse, the shape that holds today, the work decided and not yet specced (`decisions.md`, 2026-12-13) | When a session plans or checks a change in that repo |
| Project `CODING_STANDARDS.md` | Which style skill the repo follows, plus its local exceptions | Read by review tools |
| Style skill (`<language>-style`) | How the user writes that language, for every project | When code in that language is written or reviewed |
| Design skill (`design-patterns`) | Which form a design takes, in any language | At design moments: a new module or project, a smell, a pattern question, a module-wide review |
| Process skills (`dev-flow`) | The spec workflow and the tools it uses: spec, tickets, implement, TDD, grilling, glossary and ADRs | When invoked |
| Obsidian vault (`Software`) | Study notes, long explanations, decision history, candidate rules | Only when someone opens it |

What a tool enforces is not written as a rule anywhere else.

## Skill or vault

| Content | Goes to | Reason |
|---|---|---|
| Imperative rule with a one-line reason | Skill | Must be applied without being asked |
| Decision table (smell → form) | Skill | Consulted while writing |
| Minimal canonical example, project layout | Skill | The mould the agent copies |
| Review protocol | Skill | Fixes the shape of what is delivered |
| Study notes: books, courses, how a runtime works | Vault | Long, for the user to read |
| Pattern catalogue with long explanations | Vault | The skill needs only the table row |
| Measurements and the reasoning behind a rule | Vault, with a short entry in `docs/decisions.md` | Justifies the rule without spending context |
| Audit reports and review findings | Vault | History of why the skill changed |
| Candidate rules still being tried | Vault | Promoted only after proving themselves |
| Notes on a technology with no skill yet | Vault | Raw material for the future skill |

The test: if removing the passage would change the code written on an ordinary
task, it is skill content. If it explains, teaches or records, it is vault
content.

## Design skill or language skill

| Content | Goes to |
|---|---|
| A rule that names no language construct (dependency direction, when a pattern is earned) | `design-patterns` |
| The smell and the pattern name | `design-patterns` |
| The construct that spells a form (`Callable`, `Protocol`, a discriminated union) and its code example | The language skill's `references/design-and-structure.md` |
| Project layout, module order, where the composition root is | The language skill |
| How a framework's structure replaces a form (a route handler as the edge) | The framework skill |

## Where in the vault

The vault is `Software`, at `~/Documents/Obsidian_Vault/Software`. Its own
`CLAUDE.md` is the contract for reading and writing it. `wiki/` is what holds
today; `raw/` is dated record and is hidden from default searches.

| Content | Vault folder |
|---|---|
| How a runtime works, the measurements and the reasoning behind a language rule | `wiki/languages/<language>/` |
| Pattern catalogue with long explanations, where a principle comes from | `wiki/design-patterns/` |
| Skills, agents, hooks, MCP, context management | `wiki/ai/` |
| The development loop: spec, plan, implement, check | `wiki/workflow/` |
| Books, articles, courses, benchmarks as read | `raw/research/` |
| Candidate rules still being tried, with each use recorded | `raw/candidates/` |
| Audit reports and review findings | `raw/audits/` |
| Lessons from one project, proposed by `/flow-consolidate` and accepted by the user (a repository's own docs never come here) | `raw/projects/` |
| Unprocessed material | `raw/inbox/` |

A `wiki/` note names the skill whose rule it explains in its `skill:` property
and never restates the rule.

## Moving between them

- **Promotion.** A note becomes a rule when the same idea has been applied by
  hand three times. It goes up distilled to one to three lines.
- **Pointer, not dependency.** A skill may name a vault note for further
  reading. A rule that always applies is never left only in the vault.
- **Two edits per finding.** A review or audit finding that changes a rule
  edits the skill and adds the reason to the vault.

## This repository's own docs

`docs/` here is about building the standards, not about writing code: the
method, the packaging, the workflow and the decisions. It is the only place
where a rule's reason is kept next to the skill, and only in the short form of
`docs/decisions.md`.
