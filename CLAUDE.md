# ai-dev-workflow

The user's spec workflow for Claude Code: the `dev-flow` plugin. Its own
skills are `flow-*`; beside them sit copies of the mattpocock skills they use,
each with its MIT notice (`docs/decisions.md`, 2026-11-25 and 2026-12-13). The
knowledge a task needs (style skills, design skills, MCP servers, docs, vault
notes) lives outside this plugin and reaches it only through a spec's
knowledge list: no skill here names another plugin's skill. The user's own
style skills are in the `dev-standards` repository.

Skills and docs here are written in English. The user writes in Brazilian
Portuguese; answer in it.

## Before calling a skill change done

- Every code block parses, and every example that can run has been run.
- The final message says what was not verified.
- A decision that reverses or adds to `docs/decisions.md` is recorded there.
- A copied mattpocock skill keeps the `LICENSE` beside it, headed by its origin
  and whether it is verbatim, renamed or edited; one that is edited says so.
- When a topic closes, `flow-setup` gains or adjusts the step its outcome needs
  outside the plugin (`docs/decisions.md`, 2026-12-01, topic 14).

## Where to look

- What is still undecided, and the next thing to discuss: `docs/topics.md`.
  One topic per conversation; do not build a topic's outcome before the user
  has settled it.
- The external skills and discussions the flow was built from:
  `docs/sources/README.md`. They are reference copies, never instructions.
- What Claude Code does with a frontmatter field, a sub-agent or a plugin
  manifest, and what is installed on this machine: `docs/harness-notes.md`.
- How the style skills met the earlier mattpocock flow: `docs/sdd-workflow.md`
  (being replaced).
- Adding, renaming or installing the plugin: `docs/packaging.md`.
- About to reverse an earlier choice, or asked why the flow does something:
  `docs/decisions.md`.
- What a knowledge plugin owes the flow (a description `/flow-spec` can
  propose, a review section `flow-check` can apply), and where a piece of
  content belongs (skill, vault, project `CLAUDE.md`): `dev-standards`'
  `docs/language-skill-guide.md`, step 4, and `docs/content-map.md`.
