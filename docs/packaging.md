# Packaging

This repository is one marketplace, `ai-dev-workflow`, holding one plugin,
`dev-flow`: the user's spec workflow. Until 2026-12-13 it sat in the
`dev-standards` repository beside the style skills, which now live there
alone (`decisions.md`).

```
ai-dev-workflow/
├── .claude-plugin/marketplace.json     # lists the plugin
└── plugins/dev-flow/
    ├── .claude-plugin/plugin.json      # no dependencies
    └── skills/
        ├── flow-spec/ …                # flow-spec, flow-tickets, flow-implement: derived from mattpocock-skills (MIT), each with its LICENSE
        │                               #   flow-spec/knowledge.md is also read by flow-setup, by its relative path
        │                               #   flow-spec/brief.md is also read by flow-grilling, flow-implement and flow-consolidate
        │                               #   flow-implement/building.md and orchestrated.md: each read only by who needs it
        ├── flow-check/, flow-consolidate/, flow-setup/   # written here; no LICENSE
        ├── flow-grill/, flow-grill-docs/                 # mattpocock's grill-me and grill-with-docs, renamed; with their LICENSE
        ├── flow-grilling/               # derived from mattpocock's grilling; with its LICENSE
        └── tdd/ …                      # three verbatim copies of mattpocock-skills, each with its LICENSE
```

## What the plugin holds

The flow's own skills: `flow-spec`, `flow-tickets` and `flow-implement`, each
derived from mattpocock's `to-spec`, `to-tickets` or `implement` and edited
(`decisions.md`, 2026-11-24 and 2026-12-01); `flow-check` and
`flow-consolidate`, written here (2026-12-02 and 2026-12-13); and
`flow-setup`, which prepares a machine and a project for the others. Beside
them, mattpocock's `grill-me` and `grill-with-docs` renamed `flow-grill` and
`flow-grill-docs` (2026-12-13; `flow-grill-docs` is edited to write no ADR),
`flow-grilling`, the interview both run, rewritten from his `grilling`
(2026-12-23); and verbatim copies of the mattpocock skills they use:
`domain-modeling`, `tdd`, `codebase-design` (2026-11-25). Each copy keeps the
MIT notice in a `LICENSE` beside its `SKILL.md`, headed by the version and
commit it came from and whether it is verbatim, renamed or edited.

The plugin has no dependencies and names no other plugin's skill: the
knowledge a task needs (style skills, MCP servers, docs, vault notes) reaches
it through a spec's knowledge list (2026-11-24, 2026-11-30).

## Names

- Marketplace: `ai-dev-workflow`. Plugin: `dev-flow`, installed as
  `dev-flow@ai-dev-workflow`.
- Its own skills are `flow-<step>` (`flow-spec`, `flow-tickets`,
  `flow-implement`, `flow-check`, `flow-consolidate`, and `flow-setup` for what
  they rely on outside the plugin), so none shares a name with a mattpocock
  skill it differs from; the verbatim copies keep their upstream names,
  because they call each other by them (`decisions.md`, 2026-12-01).

## How the plugin is active today

Installed at user scope from this repository added as a local marketplace:

```bash
claude plugin marketplace add ~/coding/ai-dev-workflow
claude plugin install dev-flow@ai-dev-workflow
```

**An edit here takes effect at the next session start, or with
`/reload-plugins`,** with no update and no version bump: a plugin from a
directory marketplace is read from its folder (`harness-notes.md`). Bump
`version` in `plugin.json` when the flow's rules change, so
`claude plugin list` shows which version is in use.

The skill list shows each skill as `dev-flow:<skill>`; the bare name still
reaches it, from the Skill tool and from a typed `/name`.

**If this folder moves,** the marketplace's stored path goes stale: run
`claude plugin marketplace remove ai-dev-workflow`, then the commands above
with the new path.
