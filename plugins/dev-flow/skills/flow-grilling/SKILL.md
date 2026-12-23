---
name: flow-grilling
description: Interview the user about a plan, decision or idea in a few short rounds, asking only what would change the result and writing down everything assumed instead. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrase.
---

# Grilling

Interview the user until you and they would recognise the same result. What
the interview spends is their time, so a question has to earn its place. What
does not earn one you decide yourself, and write down where they can overrule
it: nothing is assumed in silence.

## Prepare

Find the facts yourself, before the first round: the code, the project's docs
(`GLOSSARY.md`, `docs/`), what the tools show. Use a sub-agent only for a
sweep too wide to read here. Never ask the user for something you could look
up.

Then list the open decisions as a tree: each one, and what hangs off it. Give
each your answer. Look past the request's own words: what happens on the
second run, with bad input, when two rules meet, to data already stored, and
who else is affected. The decisions that matter most are often the ones the
request does not mention.

Then its premises: what it takes for granted everywhere and says nowhere
(everyone gets an equal share, there is one user, a record never changes).
These are the easiest to assume in silence, because nothing points at them.
Name each one that could be false for this user, as a question or as an
assumption on a line of its own, never folded into another question.

## What earns a question

Ask only when all three hold; otherwise it is an assumption.

1. **It is theirs to decide:** neither the request, the code, the docs nor a
   plain convention settles it.
2. **It forks the result:** two answers this user could plausibly give lead to
   results they would tell apart: what it does, what it keeps, what it costs,
   who may do what, what is left out.
3. **You could well be wrong:** you would not bet on your own answer.

Ask first what would cost the most to redo. One question holds one decision;
decisions that always go together are one question.

These never earn one: confirming what the user already said, a choice only a
programmer would notice, a default nearly everyone accepts.

## Rounds

Each round asks only what can be asked now, without guessing at an answer
still open, and then waits.

- **Round 1:** at most seven questions.
- **From round 2 on, the bar rises.** Ask only when a wrong guess would make
  the user reject the result or redo work, or when an answer contradicts
  another or can be read two ways that build different things. A short answer
  settles what was asked, not the case you then ran it into: put that case to
  the user, with an example, instead of assuming a reading. At most three
  questions, and usually none: what an answer opened and this bar does not
  pass becomes an assumption.

When no question passes, the interview is over. Do not open a round to be
thorough.

**Deeper, only when asked.** When the user asks to go deeper, in the argument
(`deep`) or in any answer, drop both limits and the raised bar: every decision
that is theirs is asked, round after round, until none is open.

## A round's format

```
❓ **Q1** - **<title>**: <the question, in a sentence or two; the options when there are more than two>

➡️ <your recommended answer>. Otherwise: <what would be built differently>

---

❓ **Q2** - ...

📝 **Assuming, unless you say otherwise:**
- **A1** <what you decided>
- **A2** ...
```

Write the labels in the user's language. Word each question so that "yes"
accepts your recommendation. If you cannot
write the "Otherwise", the question has not earned its place.

Under 📝 go only the new assumptions the user could plausibly want otherwise,
one line each, the likeliest to be overruled first. The rest go straight to
the file.

## Close

Once no question passes, write the brief, `docs/specs/<slug>/brief.md`, in the
format of [../flow-spec/brief.md](../flow-spec/brief.md): what was decided,
rejected and left open, and every assumption, including the ones too small to
show. The slug is the title in kebab-case. Outside a repository, ask where to
save it.

Then tell the user, in a few lines: what will be built, the assumptions most
worth a look, and the brief's path. An assumption they overrule moves to
`Decided`. Build nothing: suggest `/clear` and then one command, saying why:

- **`/flow-implement <slug>`, by default.** The brief is enough for what one
  session builds, up to a small program or some 2,500 lines with its tests.
  Many rules crossing are not a reason for a spec: the brief holds them.
- **`/flow-spec <slug>`** when the work will not fit one session, when it
  changes stored data or a contract others already use, or when someone who
  was not here has to approve or check it.
