# Creating the style skill for a new language

The method that produced `python-style`, as steps. Each step ends on a
condition; move on only when it holds.

## 1. Collect the evidence

Read two or three of the user's own repositories in the language, plus what
they say they like. Separate **taste** (a choice repeated on purpose: modules
used as namespaces, one-level exception hierarchies) from **slips** (things the
user would fix if shown: `!= None`, a broad `except`). Only taste becomes a
rule.

Done when: there is a list of observed habits, each with a `file:line` where it
appears, and a separate list of slips that will not be copied.

## 2. Ask what the code cannot show

Ask the user only for preferences the repositories leave open, such as how far
a stated preference goes. For Python that was recursion: the user prefers it to
stateful loops, and the open question was when.

Done when: every stated preference has a boundary the user agreed to.

## 3. Find where the language pushes back

For each preference, find the point where the language makes it costly or
unsafe, and measure it. For Python: no tail-call optimisation, a 1000-frame
limit, `async` reaching it earlier. The rule is then written at the measured
boundary, not at the preference.

Done when: each limit is backed by a script that was run, with the interpreter
version and the numbers written into the reference file.

## 4. Draft `SKILL.md` on the skeleton

Keep the section order of `python-style`, replacing the content with the
language's own idiom. A section with nothing that departs from the model's
default is dropped.

| Section | Carries |
|---|---|
| Frontmatter description | What the standard is and every situation that should load it: writing, editing, reviewing, creating a file or project. `/flow-spec` proposes a skill for a task's knowledge list by this text alone |
| Scope | Existing code, framework idioms, libraries that require mutation, language of identifiers and prose |
| Pure core, effects at the edge | What counts as the edge in this ecosystem; where logging and configuration go |
| Data with its behaviour | The language's record type and when a function belongs on it |
| Resources with a lifecycle | The one legitimate use of a stateful object |
| Inheritance | What replaces it, and the few places it stays |
| Iteration | The decision table from transformation to recursion to loop |
| Functions | Size, signatures, types, doc comments |
| Modules | Naming, import style, what a module may contain |
| Errors and external data | Hierarchy, translation at the edge, parsing once |
| Network, concurrency and secrets | Timeouts, retry, structured concurrency, what never reaches a log |
| Constants and closed types | Naming, immutability, enums |
| Tests | Runner, naming, where test doubles are allowed |
| Design and file layout | The instruction to load `design-patterns`, then only the language's own: module order, where the composition root is |
| When reviewing code | The two passes in order and the five labels, unchanged across languages, with examples in the language's terms; a finding's form (label, `file:line`, why in one sentence, the fix); when to load `design-patterns`. Nothing about the flow, so the section works outside it. `flow-check` applies this section to the files in its language when the knowledge list names the skill |

Done when: every rule is in `SKILL.md` with its reason, the file is under 500
lines, and each pointer to a reference says when to read it.

## 5. Write the references

Three files, the same roles in every language:

- `data-and-classes.md`: the record type with behaviour, the resource class,
  what replaces inheritance.
- `iteration-and-recursion.md`: the full decision table, the measured limits,
  one example per recursion shape, when the loop stays.
- `design-and-structure.md`: the composition root in code, the language's
  spelling of every form in the `design-patterns` table (one row per pattern
  name, an example for those not shown elsewhere), the project layouts, the
  module template.

Done when: no rule appears only in a reference, and every pattern name in
`design-patterns` has a row in the language's forms table.

## 6. Verify

Extract every code block and parse it; run every example that can run,
including the failure cases the text claims (the error raised past a ceiling,
the exception a malformed input produces).

Done when: zero blocks fail to parse, the examples ran, and what could not be
checked (for example, a type checker that is not installed) is written down.

## 7. Audit

Ask the user whether to run an independent audit by a subagent. Its brief:
read the skill cold, then (a) write a small module following only the skill and
note every place it was ambiguous or silent, and (b) review one of the user's
real files following only the review section, noting which real problems the
skill led to and which it gave no hook for. It also checks every factual claim
and judges each of the user's preferences on its merits.

Done when: each finding is either fixed in the skill or recorded in
`docs/decisions.md` as kept on purpose, with the reason.

## 8. Package

Follow `docs/packaging.md` to add the plugin directory, its manifest and the
marketplace entry.

Done when: `claude plugin validate` passes for the plugin and for the
marketplace, and the skill appears in a new session.

## What the second language tests

`design-patterns` was extracted from `python-style` before a second language
existed, so its table is a claim that each form can be written in any
function-first language. Writing the next skill checks it:

- A form the new language cannot spell without a class hierarchy goes back to
  the language skills, and `docs/decisions.md` records it.
- A smell the new language adds (and Python never showed) is added to the
  shared table only if it can also be spelled in Python.
- The review protocol is still copied per language. Once two copies exist,
  move what is identical in both to `standards-core`.

A framework skill (`nextjs-style` on top of `typescript-style`) adds no forms
table. It says which framework construct is the edge, the composition root and
the scoped resource, and where the framework's structure replaces a form.
