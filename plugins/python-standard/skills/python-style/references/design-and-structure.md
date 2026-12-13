# Design and file structure

Read before creating a new module, package or project; when deciding where a
piece of code belongs; and for the Python spelling of a form chosen with the
`design-patterns` skill. That skill holds the structure rules, SOLID and the
smell → form table; this file holds only what is Python.

## Composition root

`main()` (or the router, in a web service) is the only place that reads the
environment, builds clients and chooses implementations. It returns the exit
code: the package's base error is caught here, reported on stderr and turned
into `1`.

```python
def main() -> int:
    """Parse the arguments, wire the dependencies and run the conversion."""

    args = _parse_args(sys.argv[1:])

    try:
        settings = config.Config.from_env(os.environ)
        result = pipeline.convert(
            args.source,
            fetch_page=partial(fetch.get_page, timeout_secs=settings.timeout_secs),
        )
    except errors.ConversionError as exc:
        print(f"error: {exc}", file=sys.stderr)

        return 1

    print(result.summary)

    return 0
```

The local is `settings`, not `config`: a name that shadows the imported module
breaks every later `config.` in the function.

Configuration is a frozen dataclass built once, here, and passed inward:

```python
@dataclass(frozen=True, slots=True)
class Config:
    """Settings read once at the edge and passed inward."""

    workspace_url: str
    space_id: str
    timeout_secs: float = DEFAULT_TIMEOUT_SECS

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> Self:
        """Build the config from environment variables, naming every missing one."""

        missing = [name for name in REQUIRED_VARS if not env.get(name)]
        if missing:
            raise errors.ConfigurationError(f"missing environment variables: {', '.join(missing)}")

        return cls(
            workspace_url=env["WORKSPACE_URL"].rstrip("/"),
            space_id=env["SPACE_ID"],
            timeout_secs=float(env.get("TIMEOUT_SECS", DEFAULT_TIMEOUT_SECS)),
        )
```

`from_env` takes the mapping as an argument, so a test passes a plain dict and
`os.environ` is touched only in `main()`.

## The forms, in Python

The `design-patterns` skill maps a smell to a form. This is how each form is
written in Python; the left column is the pattern name from that table.

| Form | In Python |
|---|---|
| Strategy | A `Callable` parameter; each variant is a plain function, configured with `partial` |
| Factory / Registry | Dispatch dict: `Mapping[str, Callable[..., T]]` |
| Template method | The varying steps are `Callable` parameters of one function |
| Observer | `Mapping[type, Sequence[Handler]]` built in `main()` and passed to `publish` (below) |
| Adapter | A small wrapper function, or `partial` |
| Facade | One module with a few public functions (`pipeline.convert`) |
| Pipeline | Named intermediate steps; `reduce` only when the stage list is dynamic |
| State | `Enum` + a transitions table + `replace` on a frozen dataclass (below) |
| Value object | Frozen dataclass validated in `__post_init__` |
| Repository | A `Protocol` (or `Callable`s) owned by the core, implemented at the edge |
| Builder | Dataclass defaults + `replace`, or `from_...` classmethods |
| Command | A function that performs the action and returns the function that undoes it |
| Scoped resource | `@contextmanager` function |
| Decorator | A function taking and returning a function, with `functools.wraps` |
| Singleton | `@cache` on a pure factory at most |

Strategy, Factory and Template method are shown in `data-and-classes.md`
("Instead of inheritance"). The two below have no example elsewhere.

### State: a transitions table

```python
TRANSITIONS: Mapping[Status, frozenset[Status]] = {
    Status.DRAFT: frozenset({Status.SUBMITTED}),
    Status.SUBMITTED: frozenset({Status.APPROVED, Status.REJECTED}),
    Status.APPROVED: frozenset(),
    Status.REJECTED: frozenset({Status.DRAFT}),
}


@dataclass(frozen=True, slots=True)
class Order:
    id: str
    status: Status = Status.DRAFT

    def moved_to(self, target: Status) -> Self:
        """Return the order in the target status, if the transition is allowed."""

        if target not in TRANSITIONS[self.status]:
            raise errors.InvalidTransitionError(f"{self.status} -> {target}")

        return replace(self, status=target)
```

The rules are data that can be read at a glance, instead of one class per
state. The table comes after `Status`, which it references.

### Observer: the core returns the event, the edge publishes it

```python
# The mapping key guarantees the event type; a type checker cannot express
# that, so this one alias takes Any.
Handler = Callable[[Any], None]


def publish(event: object, handlers: Mapping[type, Sequence[Handler]]) -> None:
    """Call every handler registered for the event's type."""

    for handler in handlers.get(type(event), ()):
        handler(event)
```

The handler mapping is built at the composition root and passed in; there is no
global `subscribe()` registry mutated at import time. The `for` stays because
the body is only an effect.

## Project layout

Use the `src` layout, `pyproject.toml` managed with `uv`, and tests in a
top-level `tests/` that mirrors the modules. Pick the shape that matches the
project.

### Command-line tool or pipeline

```
project/
├── pyproject.toml          # [project.scripts] tool = "<package>.cli:main"
├── src/<package>/
│   ├── __init__.py
│   ├── cli.py          # edge: arguments, environment, wiring, output, exit code
│   ├── config.py       # frozen Config dataclass + from_env
│   ├── errors.py       # package base exception + subclasses
│   ├── pipeline.py     # facade: runs the stages in order
│   ├── fetch.py        # edge: network
│   ├── extract.py      # core
│   ├── build.py        # core
│   └── send.py         # edge: delivery
└── tests/
    ├── conftest.py
    ├── test_extract.py
    └── test_build.py
```

A core stage built on a mutable-tree library (BeautifulSoup, lxml) mutates the
tree in place, as the Scope section of `SKILL.md` allows. It is still core: it
does no I/O and reads no environment.

### Library or API client

```
src/<package>/
├── __init__.py         # re-exports the public API, nothing else
├── client.py           # resource class + open_client context manager
├── transport.py        # edge: the one place that calls the HTTP library
├── auth.py             # edge: token resolution
├── config.py
├── errors.py
├── models.py           # frozen dataclasses (Conversation, Table)
└── formats.py          # core: pure conversions
```

### FastAPI service

```
project/
├── pyproject.toml
├── src/<package>/
│   ├── main.py             # app, lifespan, include_router
│   ├── config.py           # Settings, built once behind a cached function
│   ├── database.py         # cached engine factory + session dependency
│   ├── models.py           # ORM tables
│   ├── security.py
│   ├── rules.py            # core: pure decisions, no session, no HTTP
│   ├── schemas/<entity>.py     # Pydantic input and output
│   ├── routers/<entity>.py     # edge: HTTP only
│   └── operations/<entity>.py  # service: queries and writes for one use case
└── tests/
    ├── conftest.py
    └── test_<entity>.py
```

Three layers, each with one job:

- **Router:** validates the input, checks authentication and authorisation,
  calls one operation and maps domain errors to `HTTPException`. No queries.
- **Operation:** receives the session and its collaborators as parameters,
  queries and writes, and raises the package's errors. It knows nothing about
  HTTP. It is a service, not pure core, because it uses the session.
- **Rules:** the decisions that need no database (what counts as a conflict,
  how a value is derived) are pure functions the operation calls.

The session dependency owns the transaction: it commits when the request
succeeds and rolls back when it raises. Operations add, flush and query; they
never commit. The engine is created by a cached factory, not at import time.

### Rules that hold for all three

- **Dependencies point inward.** `cli` imports `pipeline`, which imports the
  stages. A stage never imports `cli`, and no module imports its caller.
- **A core module shows it in its imports:** no HTTP library, no `os.environ`,
  no file access. If one of those is needed, the module is an edge module or
  the value should come in as a parameter.
- **`errors.py` is a leaf:** it imports nothing from the package. `config.py`
  imports only `errors`.
- **`__init__.py` only re-exports** the public names
  (`from .client import GenieClient, open_client`).
- **Module names are nouns for a responsibility.** No `utils`, `helpers`,
  `common`, `misc`, and no `main.py` inside a library.
- **Split a module when it has two reasons to change** or mixes edge and core.
  Do not split in advance: one file per class is not a goal, and a 300-line
  module with one responsibility is fine.
- **Tests mirror modules:** `tests/test_<module>.py`; shared fixtures in
  `conftest.py`.

### A single-file script

A one-off script is one file with the same order as a module, its errors
defined at the top, and an `if __name__ == "__main__": sys.exit(main())` block
at the bottom. Once it grows a second file it becomes a package with a
`[project.scripts]` entry, or a `__main__.py` for `python -m <package>`.

## Shape of a module

Top to bottom, with two blank lines between top-level blocks:

1. Module docstring: one line saying what the module is responsible for.
2. Imports: standard library, third party, then local as modules
   (`from . import errors, fetch`).
3. Constants.
4. Type aliases (`FetchMessage = Callable[...]`).
5. Dataclasses and classes.
6. Public functions, in the order a reader needs them.
7. Private helpers (`_name`), each below the public function that uses it.

Python evaluates module-level values when the module is imported, so a
constant or table that references a function, class or enum goes right after
what it references, not in the constants block.

```python
"""Wait for a Genie message to reach a final status."""

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from . import errors

DEFAULT_POLL_INTERVAL_SECS = 5.0
DEFAULT_MAX_ATTEMPTS = 20
FINAL_STATUSES = frozenset({"COMPLETED", "FAILED", "CANCELLED"})


@dataclass(frozen=True, slots=True)
class Message:
    """One message of a conversation, as last seen."""

    id: str
    status: str

    @property
    def is_final(self) -> bool:
        return self.status in FINAL_STATUSES


FetchMessage = Callable[[str], Awaitable[Message]]


async def wait_for_completed_message(
    fetch: FetchMessage,
    url: str,
    *,
    max_attempts: int = DEFAULT_MAX_ATTEMPTS,
    interval_secs: float = DEFAULT_POLL_INTERVAL_SECS,
) -> Message:
    """Poll the message and return it once it has completed successfully."""

    message = await _poll(fetch, url, attempts_left=max_attempts, interval_secs=interval_secs)

    if message.status != "COMPLETED":
        raise errors.GenieMessageStatusError(f"final status: {message.status}")

    return message


async def _poll(fetch: FetchMessage, url: str, *, attempts_left: int, interval_secs: float) -> Message:
    message = await fetch(url)

    if message.is_final:
        return message

    if attempts_left <= 1:
        raise errors.GenieMaxAttemptsError(f"no final status from {url}")

    await asyncio.sleep(interval_secs)

    return await _poll(fetch, url, attempts_left=attempts_left - 1, interval_secs=interval_secs)
```

Here the `FetchMessage` alias comes after `Message` because it references it.

A package module contains definitions only: nothing runs at import time, and
the entry point is declared in `[project.scripts]`.
