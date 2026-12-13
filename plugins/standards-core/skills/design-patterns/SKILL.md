---
name: design-patterns
description: The user's design standard for every language — function-first design in which a pattern answers a smell already in the code and takes its functional form (a function passed in, a table from key to function, an immutable record) instead of a class hierarchy; SOLID restated for code without inheritance; dependency direction and the composition root. Use when creating or splitting a module, package or project, deciding where a piece of code belongs, choosing how behaviour should vary, refactoring branching or repeated structure, for "which pattern fits here", "SOLID", "is this over-engineered", when writing the implementation decisions of a spec or plan, and when reviewing a whole module or more — in any language, including one that has no style skill. This skill decides which form; the language's style skill gives its spelling.
---

# Design patterns

This skill decides **which form** a design takes. How the form is spelled
belongs to the language's style skill (`python-style`:
`references/design-and-structure.md`); load that one too when it exists. In a
language with no style skill, write the form with plain functions, maps and
immutable records.

A framework's own structure wins over this skill: routing, dependency
injection and lifecycle stay the way the framework expects.

## 1. When a pattern is earned

- **A pattern answers a smell that is already in the code.** Introduce none for
  a case that might come later: an abstraction drawn from one case guesses the
  axis of variation, and guesses wrong.
- **No abstraction before the second concrete case.** Three similar lines are
  better than a premature helper.
- **Never name a thing after its pattern** (`PriceStrategy`, `UserFactory`).
  The function or the table is the pattern; the name says what it does.

## 2. Structure

Applied in this order when designing something new:

1. **Start with the data.** Settle the record types first; functions and
   modules follow from them. Prefixed fields (`customer_name`,
   `customer_email`) and parallel lists are a missing type.
2. **Dependencies point inward.** Edge modules (entry point, routes, clients)
   import the core. The core never imports the edge, an I/O library or the
   environment, so it can be tested with no test double.
3. **One composition root.** The entry point is the only place that reads
   configuration, builds concrete things and chooses implementations;
   everything else receives what it needs as parameters.
4. **A function receives only what it uses,** not the object that happens to
   hold it. What changes together lives in one module.
5. **A new case is an addition, not an edit:** a new entry in a table or a new
   function passed in. Editing existing branches to add a case is the smell.

## 3. SOLID without inheritance

SOLID was written for class hierarchies. With a functional core each letter
still applies, in another form:

| Principle | In this style |
|---|---|
| Single responsibility | One job per function, one reason to change per module. A module that mixes edge and core has two. |
| Open/closed | Rule 5 above: a new table entry or a new function, with no existing branch edited. |
| Liskov substitution | It applies to whatever is passed in: every function behind one function type or interface returns the same shape and raises the same family of errors. |
| Interface segregation | Ask for the one function needed, not the whole client. An interface has one or two methods. |
| Dependency inversion | The core names what it needs as a parameter type; the edge supplies the concrete thing. |

## 4. Smell → form

Find the smell in the left column; the right column is what to write. The
middle column is only the name to use when talking about it.

| Smell in the code | Pattern | Form |
|---|---|---|
| Branches choosing how to compute something | Strategy | The computation is a function parameter; each variant is a plain function |
| Branches mapping a key to a constructor or handler | Factory / Registry | A table from key to function; an unknown key is an error |
| The same algorithm skeleton with different steps | Template method | One function that takes the varying steps as function parameters |
| Notifications, logging or audit tangled into the logic | Observer | The core returns the event; the edge publishes it to handlers wired at the composition root |
| A third-party interface that does not fit | Adapter | A small wrapper function |
| Callers must know many modules to do one thing | Facade | One module with a few public functions |
| A chain of transformations | Pipeline | Named intermediate steps; a fold only when the list of stages is dynamic |
| Behaviour depends on the current status | State | A closed set of statuses, a transitions table, and an immutable record that returns a changed copy |
| A primitive carrying domain rules (email, money, period) | Value object | An immutable record validated when it is built |
| Storage details leaking into the logic | Repository | An interface owned by the core and implemented at the edge |
| An object with many optional parts | Builder | Record defaults plus copy-with-changes, or named constructors |
| An action that must be undone or queued | Command | A function that performs the action and returns the function that undoes it |
| Setup and teardown repeated around a block | Scoped resource | The language's scoped-resource construct around a function |
| The same wrapping (timing, retry, caching) around many functions | Decorator | A function that takes a function and returns one |
| "There must be only one" | Singleton | Avoid. Build it once at the composition root and pass it |

No global registry mutated at import time stands in for any of these: tables
are constants, and handlers are wired at the composition root.

## When reviewing

A finding names the smell and the form that resolves it ("this `if/elif` over
`type_name` is a table from key to function"), never "pattern X is missing":
the absence of a pattern is not a defect. A smell left in place and a pattern
introduced for a single case are both departures from the standard, labelled
as the language skill's review section says, and never a `bug`.
