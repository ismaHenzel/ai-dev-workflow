---
name: python-style
description: The user's personal Python standard — functional core, dataclasses that bundle data with behaviour, almost no inheritance, recursion instead of stateful loops, design patterns in their functional form, and a fixed module and project layout. Use ALWAYS when writing, editing, refactoring or reviewing Python code (module, function, class, script, test), when creating a new Python file, package or project, and for requests like "review this code", "is this clean?", "clean code", "refactor", "make it more functional", "which pattern fits here", "SOLID" — whatever language the request is written in, even when style is never mentioned. It covers both producing code and judging existing code.
---

# Python Standard

One set of principles, used two ways: when **writing**, they are the path; when
**reviewing**, they are the second pass of the review (last section). There is
no separate rule for "what clean code is" and "how to write it".

What is here is what departs from generic Python. PEP 8, descriptive names and
formatting are not repeated: formatting is `ruff format`'s job, and the
project's configuration wins over anything said here.

## Scope

- **Existing code:** follow the language, layout and conventions the project
  already uses. Apply the standard to new code and to the part the request
  touches. Do not refactor the rest on your own; point out what you saw and
  leave the decision to the user.
- **Frameworks:** the framework's idiom wins. FastAPI routes, SQLAlchemy models
  and Pydantic schemas stay the way the framework expects; pandas and numpy
  stay vectorised, with no per-row comprehension or recursion.
- **Libraries built on a mutable tree or builder** (BeautifulSoup, lxml,
  `EmailMessage`, an ORM session) are mutated in place, as the library intends.
  Do it in functions named for the effect that return `None`; a function never
  both mutates its argument and returns it.
- **Language:** identifiers in English; docstrings, comments and messages in
  the language the project already uses.

## 1. Pure core, effects at the edge

A core function takes data and returns new data: same input, same output,
nothing outside it changes. HTTP, disk, `os.environ`, the clock and `print`
live at the edge — `main`, a route handler, a client's transport function —
which calls the core.

The reason is practical: the core is tested with plain `assert`, no mocks, and
can be recombined without surprises.

- Do not mutate arguments. Build a new value: `{**response, "description": text}`,
  `[*items, item]`, `dataclasses.replace(...)`.
- Clock, randomness and configuration come in as parameters; they are not read
  inside a computation.
- No import-time effects (a bare `load_dotenv()` in a module, a global client,
  an engine created at module level). The edge reads the environment once and
  passes the value inward.
- A library never prints and never reads the environment. It receives its
  configuration and logs through `logging.getLogger(__name__)` with lazy
  arguments (`logger.info("retry %d", attempt)`). `print` is the CLI's output
  and nothing else.
- Local mutation is fine: a function that builds a list and returns it is pure
  from the outside, and that is the boundary that matters.

## 2. Data that travels together is a dataclass, with its behaviour

When a group of values travels together, it is a `@dataclass`, and the
properties and functions derived from those fields live on it. The dataclass is
the natural place to bundle data with what is computed from it.

```python
@dataclass(frozen=True, slots=True, kw_only=True)
class Conversation:
    """Current position in a Genie conversation."""

    space_url: str
    conversation_id: str
    message_id: str

    @property
    def message_url(self) -> str:
        return f"{self.space_url}/conversations/{self.conversation_id}/messages/{self.message_id}"

    def at_message(self, message_id: str) -> Self:
        """Return the same conversation pointing at another message."""

        return replace(self, message_id=message_id)
```

- `frozen=True, slots=True` by default. "Changing" returns a new instance; drop
  `frozen` only when the object models something that really changes in place.
- Build instances by keyword. Add `kw_only=True` when two fields share a type,
  so they cannot be swapped silently.
- A derived value is a `@property`; an operation that only uses the object's own
  fields is a method.
- What combines several types or does I/O is a **free function**.
- Raw `dict` only at the serialisation boundary. If the shape is known and used
  in more than one place, convert on the way in with a `from_...` classmethod.

Details and more examples: `references/data-and-classes.md`.

## 3. A plain class only for a resource with a lifecycle

HTTP client, session, connection: something that opens, is used many times and
closes. It receives ready dependencies in `__init__`, is opened through a
context manager, and has thin methods that delegate to the pure core. A class
with no state is a module; a class with `__init__` and one method is a function.

## 4. No inheritance

Inheritance couples to the parent's implementation and spreads one algorithm
across several files. Instead:

- behaviour that varies comes in as a function (`Callable`) or
  `functools.partial`;
- choosing between cases is a dispatch dict when three or more branches key on
  one value, or `match` with `assert_never` over an `Enum` or union. An unknown
  key raises, unless a default is deliberate and says so in a comment;
- reuse is composition: one object holds another;
- a type contract is a `Protocol`, not an `ABC`.

Inheritance stays for what the ecosystem requires: an exception hierarchy one
level deep (two when callers need to catch a family), and framework bases
(`BaseModel`, `Enum`). Never mixins.

## 5. Iteration: transformation, then recursion, then loop

Look at what the loop does and take the first row that fits:

| The loop | Write |
|---|---|
| Transforms or filters each item | Comprehension or generator |
| Reduces to one value | `sum`, `any`, `all`, `min`, `max`, `functools.reduce` |
| Pairs, flattens, windows | `zip(strict=True)`, `itertools` |
| Counts or groups by key | `Counter`, or a `defaultdict` filled by a short `for` |
| Each step produces the input of the next: follow a next link or cursor, poll, retry | **Recursion** |
| Walks a nested structure (tree, JSON) | **Recursion** |
| No ceiling, depth that follows a flat collection, hot path, or an effects-only body | `for` |

Recursion is the preferred form when the repetition is "the same function
again, with the next argument". Following an API's next link until it says
there is no more is the model case: the function calls itself with the new
link, and there is no loop variable to reassign. A few microseconds more per
step than a loop is accepted; it is noise next to a network call.

```python
def fetch_all_items(fetch_page: FetchPage, first_url: str, *, max_pages: int = DEFAULT_MAX_PAGES) -> list[Item]:
    """Follow the `next_url` links from the first page and return every item."""

    pages = _follow(fetch_page, first_url, max_pages=max_pages, pages=())

    return [item for page in pages for item in page.items]


def _follow(fetch_page: FetchPage, url: str, *, max_pages: int, pages: tuple[Page, ...]) -> tuple[Page, ...]:
    if len(pages) >= max_pages:
        raise errors.TooManyPagesError(f"more than {max_pages} pages; stopped at {url}")

    page = fetch_page(url)
    collected = (*pages, page)

    if page.next_url is None:
        return collected

    return _follow(fetch_page, page.next_url, max_pages=max_pages, pages=collected)
```

Python sets a hard boundary: there is no tail-call optimisation, every step is
a frame, and the default limit is 1000 frames counting those already on the
stack. So recursion is written with these rules:

- **A ceiling in the code.** A `max_*` parameter, checked first and raising the
  package's error. Knowing the data "never gets that big" is not a ceiling.
- **At most 500 steps under the default limit.** For a known bound above that,
  an application raises the limit once at its composition root
  (`sys.setrecursionlimit(MAX_PAGES + 500)`). A library never changes the
  limit: above 500 steps it uses a loop.
- **The public function holds the defaults and calls a private step whose
  state parameters are all required.** A forgotten one is then a `TypeError`
  instead of a silent reset to its default.
- **Carry state cheaply.** Pass on a tuple of pages and flatten once at the end;
  never slice the input (`values[1:]`) or re-copy every item on each call.
- **Nested input from outside** takes a `max_depth` and raises past it.
- **The recursive call sits outside any `except` block,** or each retry chains
  its exception onto the previous one.

Polling, retry, nested structures, the measured limits and the cases where
`for` wins: `references/iteration-and-recursion.md`.

## 6. Functions

- One job per function; the body reads as a short list of named steps. If a
  comment marks where a block starts, that block wants to be a function.
- Guard clauses and early return instead of nesting.
- Type hints on every signature, including the return, written so a strict
  type checker would pass: `str | None`, `Self`, parametrised generics
  (`dict[str, object]`, never a bare `dict`), `NewType` for identifiers that
  must not be mixed up.
- Options go after `*`, as keyword-only.
- A one-line docstring saying what the function returns or does, followed by a
  blank line. Parameters are described only when they are not obvious.
  Properties and private helpers get one only when the name does not say it
  all. (If the project enables ruff's `D` rules, ignore `D202`.)
- A comment explains why; what is the name's job.
- Return one shape. A function that returns a `dict` on one path and a `str` on
  another forces every caller to test the type.

## 7. Modules are namespaces

One module per responsibility (`fetch`, `extract`, `errors`), imported as a
module and used qualified: `from . import errors, fetch`, then `fetch.Page`,
`errors.GenieAPIError`. The module name gives the context, so the inner name
can be short.

- A local variable or parameter never reuses a sibling module's name
  (`config = config.Config(...)` fails): call it `settings`.
- A module's main function is not named after the module: `fetch.get_page`,
  not `fetch.fetch`.
- Avoid the junk-drawer module (`utils`, `helpers`): name it after what it does.

## 8. Errors and external data

- One base exception per package and specific subclasses, each with a docstring
  saying when it is raised.
- Parse external data once, at the edge. A malformed response raises the
  package's error; a stray `KeyError` or `IndexError` from `resp["a"][0]` never
  reaches the caller.
- Translate third-party exceptions at the edge, keeping the cause:
  `raise errors.GenieRequestError(...) from exc`. Check that the translation
  does not hide the exception from a retry wrapped around it.
- Catch the specific type. `except Exception` only at the outermost point, and
  never to swallow the error.
- Missing configuration fails early, at the edge, with a message naming what is
  missing.

## 9. Network, async and secrets

- Every network call has a timeout.
- Retry only idempotent calls and only transient errors (timeouts, 429, 5xx),
  never a 4xx or a POST that creates something.
- No token, password or request payload in a log line or an exception message.
  No `shell=True`, no SQL built by string formatting.
- Concurrent work runs in an `asyncio.TaskGroup`, so one failure cancels the
  rest. Waits use `asyncio.timeout`. Nothing blocking runs on the event loop.
- Only the edge is `async`; the core stays synchronous and pure.

## 10. Constants and closed types

- `UPPER_SNAKE` at the top of the module, with the unit in the name:
  `DEFAULT_POLL_INTERVAL_SECS`.
- A constant collection is immutable: `frozenset`, tuple.
- A closed set of options is an `Enum`/`StrEnum` or `Literal`; an HTTP status
  is `HTTPStatus`, not a bare number.
- A repeated dependency type gets an alias:
  `DbSession = Annotated[Session, Depends(get_db)]`,
  `FetchPage = Callable[[str], Page]`.
- Datetimes are timezone-aware.

## 11. Tests

`pytest` with functions and fixtures, no test classes. Names follow
`test_<what>_<condition>`, one behaviour per test. The pure core is tested
without mocks; a test double appears only at the edge, passed as an argument.

## 12. Design and file layout

Which form a design takes is the same in every language and lives in the
`design-patterns` skill: dependency direction, the composition root, when a
pattern is earned, SOLID, and the smell → form table. Load it with the Skill
tool before creating a module, package or project, when deciding where a piece
of code belongs, when a pattern or SOLID question comes up, and when reviewing
a whole module or more.

What is Python's own:

- **Module order:** docstring, imports, constants, type aliases, dataclasses,
  public functions, then the private helpers each one uses. A table that
  references functions goes right after the functions it references.
- **The composition root is `main()`,** or the router in a web service. It is
  the only place that touches `os.environ`.

The Python spelling of each form, the project layouts and the module template:
`references/design-and-structure.md`. Read it before creating a new module,
package or project.

## When reviewing code

Two passes, in this order. A tidy function that does the wrong thing is still
wrong, so behaviour comes before the standard.

**Pass 1 — behaviour.** Trace every changed path, including the error paths,
before looking at style.

- `bug` — the code does something other than intended: a wrong result, a
  `None` or empty case not handled, unvalidated external data (`resp["a"][0]`),
  recursion that drops state or has no ceiling, mutation the caller observes, a
  handler that makes an outer retry unreachable, state updated in one place and
  read stale in another.
- `risk` — it works today and can hurt: a secret in a log or error, missing
  authentication or hashing, `shell=True` or SQL built from strings, a network
  call with no timeout, a retry of a non-idempotent call, state shared between
  tasks, a resource never closed.
- `untested` — logic that changed with no test covering it.

**Pass 2 — the standard.** Sections 1 to 12.

- `standard` — a departure that makes the code harder to test or change:
  effects inside the core or at import time, avoidable inheritance, raw `dict`
  moving through the core, a loop that is a plain transformation, a smell from
  the `design-patterns` table left in place, a pattern introduced for a single
  case.
- `preference` — everything else. A bounded `for` or `while`, in-place mutation
  of a library's tree, and any convention the project already follows are never
  more than this.

Report in that order, each finding labelled with one of the five words, with
`file:line`, one sentence on why it matters and the rewritten snippet. For each
`bug`, say how it was confirmed (traced or run). A departure from the standard
is never labelled `bug`. Do not rewrite the whole file to make one point.

When the review covers a whole module or more, load `design-patterns` and read
`references/design-and-structure.md` first. A design finding names the smell
and its Python form ("this `if/elif` over `type_name` is a dispatch table").
