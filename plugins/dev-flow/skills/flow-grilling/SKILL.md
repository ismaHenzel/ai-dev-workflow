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
one line each, the likeliest to be overruled first. The rest wait for the plan.

## The plan

Once no question passes, show the plan in the conversation and wait. It is
where the user corrects what nobody asked about: people do not list the rules
they forgot, but they recognise a wrong one when they read it. So write what
will happen, concretely enough to be wrong.

- **What you get:** two or three lines, in the user's words.
- **Rules:** one line each, those decided and those assumed (`A1`, `A2`...),
  with a value or an example where one could be misread.
- **What goes in and what comes back:** for each command, route, screen or
  file that is new or changes: what it accepts, what it answers, and what it
  refuses, with the message or status. Cover what the request leaves out: a
  field it does not name, one person acting for another, somebody who lost
  access, the same thing sent twice, two at the same time.
- **What exists today:** what happens to stored data and to whoever already
  uses this, and the way back.
- **Where:** the modules touched or new, in a line each, and where the tests
  enter.
- **Left out.**

Aim for 900 words and stop at 1,200; a small change takes ten lines. Leave out
what only a programmer would notice.

End by asking for corrections by number, or a yes. After a correction show
only the lines that changed, and what else they change, never the plan again.

## Then build it here

On the yes, read [../flow-implement/here.md](../flow-implement/here.md) and
build in this conversation. It already holds the code you read and what the
user said; a fresh session would pay to learn both again. Do not write a brief
or suggest `/clear`.

Go another way only when one of these holds, and say which:

- **The user wants only the plan,** or will build later: write
  `docs/specs/<slug>/brief.md` in the format of
  [../flow-spec/brief.md](../flow-spec/brief.md) and stop there. The slug is
  the title in kebab-case. `/flow-implement <slug>` builds from it.
- **Somebody who is not here has to approve it or build it, or no session
  holds it** (past some 5,000 new lines with tests, enough for two tickets):
  suggest `/flow-spec`, in this same conversation.
