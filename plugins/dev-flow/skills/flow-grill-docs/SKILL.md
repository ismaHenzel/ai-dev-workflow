---
name: flow-grill-docs
description: A short interview to sharpen a plan or design, as /flow-grill, which also records the project's glossary as we go. Add "deep" to be asked every open decision.
argument-hint: "[idea] [deep]"
disable-model-invocation: true
---

Call the Skill tool twice, for "flow-grilling" and "domain-modeling". A term
the glossary lacks is a question only when it passes `flow-grilling`'s bar;
otherwise write your definition and list it as an assumption.

In this interview `domain-modeling` keeps the glossary and writes no ADR. A
decision hard to reverse becomes a one-way door of the spec, and
`/flow-consolidate` writes its ADR once the work has shipped.
