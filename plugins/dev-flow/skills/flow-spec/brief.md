# The brief

`docs/specs/<slug>/brief.md` carries a conversation into a fresh session, so
that nothing after it re-reads the conversation. An interview (`flow-grilling`)
ends by writing it, and `/flow-spec` writes it when a long conversation has
none.

Under a page: what was settled, not how the conversation got there. `Decided`
and `Rejected` hold only what the user said or accepted, since the spec writes
those as confirmed. `Assumed` holds what was decided without asking: it is the
only record that the user never chose it.

It is not committed. Whatever comes next moves its assumptions into a file
that is, and deletes it: `/flow-spec` into the spec's Assumptions,
`/flow-implement` without a spec into `docs/assumptions.md`.

```markdown
# Brief: <title>

**Request:** "<the user's own words>"

## Decided

- <decision> — <the reason, when one was given>

## Rejected

- <approach> — <why the user rejected it>

## Assumed

| # | Assumption | Default chosen | Why this one |
|---|---|---|---|
| A1 | <what was not asked> | <what will be done> | <the convention, the code, or the cheapest to change> |

## Open

- <decision still the user's> — <your recommendation>

## Facts

- <what the code or a tool showed> — `<file, or command that shows it>`
```

A section with nothing in it says `None.`

## Where an assumption is kept

An assumption the code embodies stays in the project, in
`docs/assumptions.md`, for as long as nobody has chosen it: a reader who
wonders why the code does something finds there that no one asked for it. The
work that has no spec writes it in its last commit; the work that has one
keeps its assumptions in the spec, and `/flow-consolidate` moves them.

Only a row the user could plausibly want otherwise goes in; a choice only a
programmer would notice stays in git. Headings in English, prose in the
project's language.

```markdown
# Assumptions

What this project does because nobody was asked. Each row holds in the code
today. Overruling one is an ordinary change; a row leaves when the user
confirms it or the code stops doing it.

| Assumption | What the code does | Why | Since |
|---|---|---|---|
| <what was not asked> | <the default chosen> | <the reason> | `<slug>`, YYYY-MM-DD |
```
