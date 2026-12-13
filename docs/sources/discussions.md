# Discussions, 2026-12-01

A digest, not a copy. The user pasted these from LinkedIn and Reddit during
the topic 3 conversation of 2026-12-01. The arguments are paraphrased and
grouped by the question they answer, and each one says where it landed:
a decision (`decisions.md`, 2026-12-01), an open topic, or discarded.
Commenters are not named.

## Matt Pocock's LinkedIn post on sizing `/to-tickets`

About three weeks old on 2026-12-01; 277 reactions, 27 comments. A "quick
tip" for when you are unsure: estimate the tokens the task needs (a higher
estimate is safer), divide by 150k, which the post calls the approximate
"smart zone" of current agents, and round up to get the number of tickets. Its
example: a refactor of about 1M tokens is 6.66 smart zones, so 7 tickets.

The comments below include a follow-up post in Portuguese by one commenter,
and the Portuguese comments under it. Those mostly agree with the follow-up;
nobody there defends the 150k side.

### The ceiling

- 150k is less the size of the window than the point where instruction-
  following degrades under load. It may shrink when a ticket tracks state
  across many files. Landed: no number in the skill; compaction is a late
  signal, so the ticket's check catches what degraded before it.
- 400k and 500k were reported as safe with Anthropic models, and "the way you
  sliced work a few months ago is probably too small today". Landed: no
  number fixed in the skill.

### Against splitting by tokens

- Splitting a change that fits a 1M window into six loses the cache, cuts the
  context into pieces so the agent loses the whole view, is slower, and turns
  end-to-end testing into a puzzle. Landed: criteria grouped by default.
- Tokens solve a limit of the model, not of the work, and that limit changes
  with every version. The spec itself shows the natural cuts: each slice is
  one behaviour that can be built and verified whole. Landed: a ticket ends at
  a verification point.
- The token estimate is the weakest input: agents overrun it on a flaky test
  or a vague spec. Dividing also treats tickets as independent, but a ticket
  that needs the previous one's context pays for it again. Bound each ticket
  by its own acceptance check and split again past about 60% of the window.
  Landed: grouping by shared modules; a ticket that overflows is split while
  it runs (on compaction, since whether an agent sees its own usage is
  unknown).
- Start with the smallest slice that can be validated end to end and use it
  to size the rest; make the first ticket a learning exercise. Offered as
  calibration; not adopted, the user chose to split on overflow instead.

### Where to cut

- Two sides: intelligence (how much work fits in the window, which changes
  with every model) and authority (the point where something independent of
  the agent decides whether the result holds: a contract, an end-to-end test,
  a validator). The agent cannot be its own judge. A slice goes from one
  checkpoint to the next, and inside it the agent does as much as its window
  allows; the bigger the slice, the costlier an unchecked error. A rule based
  on tokens is revised with each model; a rule based on verification keeps
  holding. Landed: a ticket ends at a verification point.
- The window stopped being the issue; what holds work back is review
  governance: who validates, by which criterion, and how far the agent goes
  without touching a critical rule. A slice that closes a testable flow
  shortens the cycle; a loose one only brings rework forward. Already covered:
  one-way doors stop Implement (topic 1).
- Small tasks and medium-sized models work when every step passes
  deterministic gates (detailed test mapping, a definition of done, complexity
  metrics, a duplication lint), in a loop that builds the next prompt from the
  documents and the test results. Shows that the gates, not the size, carry
  the result. Landed (topic 6): the gates are the project's own commands,
  run by a checker that is not the author; the flow has no script.
- Tickets should be testable in isolation; context-sized tickets make the
  output easier to review.

### Doubts raised

- How often the predictions hold, whether the tickets ship, how review and
  bug fixing are budgeted, how the agent knows a ticket is done.
- With newer Opus models fewer prompts and skills are needed: can structured
  skills hinder short, iterative work? Already covered: tickets only for large
  work, chosen by the user (topic 1).
- Can agents split a ticket when the scope changes mid-task? Landed: the
  overflow split.

## r/SpecDrivenDevelopment: "SDD feels heavy"

- Two tracks, picked by "will I need to remember why in a month?". Small work
  in plan mode, one paragraph of what and what done looks like, no files. A
  real decision gets a short spec whose lasting part is the decision log ("we
  tried A, dropped it because B, next is C"), because plans go stale in a day.
  Already covered: the three levels and one-way doors (topic 1). Feeds
  topic 7.
- Let the agent interrogate you instead of drafting the spec yourself.
  Already covered: `grilling` before `/to-spec`.
- One approval gate, not three: approve the plan, let it implement and verify,
  review the diff at the end. Landed: the breakdown has one stop and no fresh
  reviewer.
- Break-even is "more than one session of work"; if it fits one session, the
  chat is the spec. Differs from the medium level, which writes a spec even
  for one session because the spec survives compaction and is read by the
  checker and the PR reviewer (topics 1 and 2). Not raised with the user.
- No spec for small tasks, discovery or prototyping. Three files before
  building: proposal (context, goal, out of scope), spec (requirements and
  acceptance criteria), design (important technical decisions only); then a
  builder and a verifier. A spec too big is split into smaller ones to review
  the output more easily. Landed: two specs only for two problems; the size of
  the diff is left to the merge model (topic 3).
- One framework runs propose, apply and archive in a single prompt without
  pausing, and the human reviews at the end.

## r/SpecDrivenDevelopment: "a middle ground between vibe coding and SDD"

- A spec is a durable artifact that says what you want, fed to the agent
  instead of a prompt written on the spot. The middle ground is in where the
  line falls between strategy, owned by the spec, and tactics, delegated to
  the agent. Already covered: binding sections and plan sections (topic 2).
- A proper plan lists the decisions the AI made or implied, so the human reads
  them and changes what they disagree with. Already covered: Assumptions.
- Control over small decisions comes from iterations and grill-me skills.
- Discarded: a dedicated intent language and CSV/XML "knowledge kits" (no
  evidence that they help; criticised in the thread).

## r/SpecDrivenDevelopment: "how do you tell if your agent followed the spec?"

- A separate agent writes the acceptance tests from the spec before it sees
  the implementation. At the PR, the reviewer picks a requirement, finds its
  test and decides. A change to the plan midway gets another human look.
  Landed (topic 6): the tests stay the implementer's; a fresh checker finds
  each criterion's test through the commit trailers and judges whether it
  would fail with the criterion false, and the final report names the test
  of each criterion for the PR reviewer.
- Gherkin for the spec and red-green before code generation. Not taken: topic
  2 already dropped EARS keywords, and criteria carry concrete values.
- "These methods are already in the weights of models such as Opus 5.5; strip
  skills and agents to the base." Answered in the thread: knowing a process is
  not enforcing it, so a method's worth is traceability, repeatability, gates
  and continuity across agents, sessions and models, with instructions kept
  lean. Landed: topic 3's test for each line of the edited `to-tickets`.

## Analysis in the conversation

Not from the sources; recorded because the decisions rest on it.

- Staying in one context window saves exploration (code already read), cache
  (cost and speed) and coherence across the parts. It costs reads that went
  stale after edits, failed attempts and test output piling up, weaker
  instruction-following as the context grows, detail lost on compaction, and
  an author judging its own work. What a fresh window would lose is written
  down in `dev-flow` on purpose (spec, criteria, knowledge list, commits), so
  staying saves exploration and cost, not knowledge. Hence: a ticket is the
  unit of one window, and criteria sharing code share a ticket.
- Splitting a spec to make it easier to read was proposed and withdrawn: the
  wish to review a smaller output is about the diff, not the spec, and two
  halves of one problem read worse later.
