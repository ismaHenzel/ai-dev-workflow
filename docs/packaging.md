# Packaging

This repository is one marketplace holding one plugin per language, plus
`standards-core` for what they share.

```
dev-standards/
├── .claude-plugin/marketplace.json     # lists the plugins
└── plugins/
    ├── standards-core/
    │   ├── .claude-plugin/plugin.json
    │   └── skills/design-patterns/SKILL.md
    ├── dev-flow/                       # the spec workflow; no dependencies
    │   ├── .claude-plugin/plugin.json
    │   └── skills/
    │       ├── flow-spec/ …            # flow-spec, flow-tickets, flow-implement: derived from mattpocock-skills (MIT), each with its LICENSE
    │       ├── flow-setup/             # written here; no LICENSE
    │       └── grilling/ …             # six verbatim copies of mattpocock-skills, each with its LICENSE
    └── <language>-standard/
        ├── .claude-plugin/plugin.json  # name, version, description, author, dependencies
        └── skills/<language>-style/
            ├── SKILL.md
            └── references/
```

## Why one plugin per language

- Every installed skill's description is loaded in every session. A project in
  one language should not pay for the standards of the others.
- Plugins are enabled and disabled one by one, so a project composes what it
  needs.
- Each standard gets its own version, bumped when its rules change.

A single plugin holding every language would be simpler to install and would
lose all three.

## The shared plugin

`standards-core` holds what no language owns. Today that is the
`design-patterns` skill; a shared review protocol would go here too. The
user's spec workflow does not: it is a plugin of its own, `dev-flow`, with no
dependencies (`decisions.md`, 2026-11-24), holding the flow's skills
(`flow-spec`, `flow-tickets` and `flow-implement`, each derived from
mattpocock's `to-spec`, `to-tickets` or `implement` and edited; 2026-11-24 and
2026-12-01; and `flow-setup`, written here, which prepares a machine and a
project for the others), mattpocock's `grill-me` and `grill-with-docs`
copied unchanged but renamed `flow-grill` and `flow-grill-docs` (2026-12-13),
and verbatim copies of the mattpocock skills they use (`grilling`,
`domain-modeling`, `tdd`, `codebase-design`; 2026-11-25).
Each copy keeps the MIT notice in a `LICENSE` beside its `SKILL.md`, headed by
the version and commit it came from and whether it is verbatim, renamed or
edited.

Every language plugin lists `standards-core` in `dependencies` in its
`plugin.json`, because its style skill tells the agent to load
`design-patterns`. `claude plugin validate --strict` accepts the field, and
installing `python-standard` installed `standards-core` with it (2026-12-01).

## Names

- Marketplace: `dev-standards`.
- Plugin: `<language>-standard`.
- Skill: `<language>-style`. Installed from a plugin it is invoked as
  `<language>-standard:<language>-style`.
- Shared plugin: `standards-core`; its skills are named for what they hold
  (`design-patterns`).
- Flow plugin: `dev-flow`. Its own skills are `flow-<step>` (`flow-spec`,
  `flow-tickets`, `flow-implement`, `flow-check`, `flow-consolidate`, and
  `flow-setup` for what they rely on outside the plugin), so none
  shares a name with a mattpocock skill it differs from; its verbatim copies
  keep their upstream names, because they call each other by them
  (`decisions.md`, 2026-12-01).

## How the skills are active today

Installed as plugins, at user scope, from this repository added as a local
marketplace (2026-12-01):

```bash
claude plugin marketplace add /home/linuxzinho/html_to_epub/dev-standards
claude plugin install python-standard@dev-standards   # brings standards-core, its dependency
claude plugin install dev-flow@dev-standards
```

**An edit here takes effect at the next session start, or with
`/reload-plugins`,** with no update and no version bump: a plugin from a
directory marketplace is read from its folder (`harness-notes.md`). A skill
added to a plugin's `skills/` appears the same way, and one removed
disappears. Bump `version` in `plugin.json` when a plugin's rules change, so
`claude plugin list` shows which version is in use; nothing has to run after
it.

The skill list shows each skill as `<plugin>:<skill>`; the bare name still
reaches it, from the Skill tool and from a typed `/name`.

**If this folder moves** (the planned move out of `html_to_epub/`, topic 13),
the marketplace's stored path goes stale: run
`claude plugin marketplace remove dev-standards`, then the commands above
with the new path. Not tried.

Until 2026-12-01 the skills were symbolic links in `~/.claude/skills/`, one per
skill. They were removed when the plugins were installed, since a skill
loaded both ways would be listed twice.

## Adding a plugin

1. Create `plugins/<language>-standard/` with `.claude-plugin/plugin.json`
   (listing `standards-core` in `dependencies`) and `skills/<language>-style/`.
2. Add its entry to `.claude-plugin/marketplace.json`.
3. Run `claude plugin validate plugins/<language>-standard` and
   `claude plugin validate .`; both must pass.
4. Install it, `claude plugin install <name>@dev-standards`; from then on it
   is read from its folder.
