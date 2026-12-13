# Data, classes and composition

Read when creating or reviewing a class, modelling data, deciding between a
method and a function, or when inheritance shows up.

## Which form to use

| Situation | Form |
|---|---|
| Values that travel together, with what is derived from them | `@dataclass(frozen=True, slots=True)` |
| A resource that opens, is used and closes | Plain class opened through a context manager |
| External input that needs validation (HTTP, config file) | Pydantic `BaseModel`, at the edge |
| A closed set of options | `Enum` / `StrEnum` |
| Related functions with no state | Module |
| One operation with configuration | Function, or `functools.partial` |

## Dataclass with behaviour

```python
@dataclass(frozen=True, slots=True)
class Table:
    """Tabular result of a query."""

    headers: tuple[str, ...]
    rows: tuple[tuple[object, ...], ...] = ()

    @classmethod
    def from_statement(cls, statement: Mapping[str, Any]) -> Self:
        """Build the table from the API's raw `statement_response`."""

        try:
            columns = statement["manifest"]["schema"]["columns"]
            raw_rows = (statement.get("result") or {}).get("data_array", [])

            return cls(
                headers=tuple(column["name"] for column in columns),
                rows=tuple(
                    tuple(convert(column["type_name"], value) for column, value in zip(columns, row, strict=True))
                    for row in raw_rows
                ),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise errors.GenieUnexpectedResponseError("malformed statement_response") from exc

    @property
    def is_empty(self) -> bool:
        return not self.rows

    def head(self, count: int) -> Self:
        """Return a table with only the first `count` rows."""

        return replace(self, rows=self.rows[:count])

    def as_records(self) -> list[dict[str, object]]:
        """Return the rows as `column -> value` dicts."""

        return [dict(zip(self.headers, row, strict=True)) for row in self.rows]
```

What each part shows:

- **`from_statement`:** the API's raw `dict` is converted once, on the way in.
  From there on the core works with `Table`, not with
  `resp["manifest"]["schema"]["columns"]` scattered around. A malformed
  response becomes the package's error, with the original as its cause; the
  caller never sees a bare `KeyError`. `Any` is acceptable here because this is
  the one place that touches unparsed data.
- **`is_empty`:** a derived value is a `@property`, computed from the fields.
- **`head`:** "changing" returns another instance through `replace`; the
  original is untouched, so no defensive `copy.deepcopy` is needed.
- **`as_records`:** an operation that only uses the object's own fields is a
  method.

### Method or free function

- **Method:** uses mostly the dataclass's own fields and does no I/O.
- **Free function:** combines several types, does I/O, or is a pipeline step
  that belongs to none of the data involved (`render_table(table, style)`
  writing to disk stays outside `Table`).

### Details

- Build instances by keyword: `Conversation(space_url=..., message_id=...)`.
  When two fields share a type, add `kw_only=True` so they cannot be swapped.
- A mutable or computed default uses `field(default_factory=...)`.
- Collection fields are tuples or `frozenset`; `frozen=True` does not freeze a
  list stored inside.
- Invariant validation goes in `__post_init__`:

  ```python
  @dataclass(frozen=True, slots=True)
  class Period:
      start: date
      end: date

      def __post_init__(self) -> None:
          if self.end < self.start:
              raise ValueError(f"inverted period: {self.start} > {self.end}")

      @property
      def days(self) -> int:
          return (self.end - self.start).days
  ```

- To normalise a field of a frozen dataclass (strip, lower-case), do it in a
  `from_...` classmethod before constructing. Inside `__post_init__` it needs
  `object.__setattr__`, which is a last resort.
- `slots=True` is incompatible with `functools.cached_property`. If a derived
  value is expensive, drop `slots` on that class.
- Drop `frozen` only when the object models something that changes in place and
  creating new instances would be artificial (an accumulator, a buffer).

## Resource with a lifecycle

The class holds the session and delegates. It receives ready dependencies, so
it never exists half-built (`self.session = None` waiting for `__aenter__`) and
a test constructs it directly with a fake session.

```python
class GenieClient:
    """Authenticated client for one Genie space."""

    def __init__(self, space_url: str, session: httpx.AsyncClient) -> None:
        self._space_url = space_url
        self._session = session

    async def start_conversation(self, content: str) -> Conversation:
        """Open a conversation with its first message and return its position."""

        response = await transport.post_json(
            self._session,
            f"{self._space_url}/start-conversation",
            {"content": content},
        )

        return Conversation(
            space_url=self._space_url,
            conversation_id=response["conversation_id"],
            message_id=response["message_id"],
        )


@asynccontextmanager
async def open_client(settings: GenieConfig) -> AsyncIterator[GenieClient]:
    """Open an authenticated client and close the session on exit."""

    token = await auth.resolve_access_token(settings)

    async with httpx.AsyncClient(
        headers={"Authorization": f"Bearer {token}"},
        timeout=settings.timeout_secs,
    ) as session:
        yield GenieClient(settings.space_url, session)
```

- The conversation state does not live in attributes reassigned on the client
  (`self.last_message_id = ...`). It is a value (`Conversation`) that the
  method returns and the caller passes on; two conversations can then share one
  client without interfering with each other.
- `transport.post_json` is the one place that calls the HTTP library, checks
  the status and translates its exceptions.
- A token fixed at construction expires. A long-lived client refreshes it
  through an `httpx.Auth` object instead of a header set once.

## Instead of inheritance

### Behaviour that varies: pass the function

```python
SignalFn = Callable[[Sequence[Price]], Signal]


def run_bot(prices: Sequence[Price], *, compute_signal: SignalFn, execute: Callable[[Signal], None]) -> Signal:
    """Compute the signal for the prices and execute it."""

    signal = compute_signal(prices)
    execute(signal)

    return signal
```

The whole algorithm sits in one readable function, instead of an abstract class
with methods to override spread across subclasses.

### Choosing between cases: dispatch dict

```python
def _parse_date(value: str) -> date:
    return datetime.strptime(value[:10], "%Y-%m-%d").date()


CONVERTERS: Mapping[str, Callable[[str], object]] = {
    "INT": int,
    "LONG": int,
    "FLOAT": float,
    "DOUBLE": float,
    "BOOLEAN": lambda value: value.lower() == "true",
    "DATE": _parse_date,
    "TIMESTAMP": _parse_date,
}


def convert(type_name: str, value: str | None) -> object:
    """Convert the text returned by the API to the column's Python type."""

    if value is None:
        return None

    # Types with no converter (STRING and any the API adds later) stay as text.
    return CONVERTERS.get(type_name, str)(value)
```

- A new case is one line in the table, not one more `elif`.
- The table sits right after the functions it references. Placed with the
  constants at the top of the module, `_parse_date` would not exist yet.
- A lookup that falls back to a default says why in a comment. Without a
  deliberate default, use `CONVERTERS[type_name]` and let the unknown key raise.

### Choosing between cases: `match` over a closed type

For two or three branches over an `Enum` or a union, `match` reads better than
a table and the type checker proves it is exhaustive:

```python
def badge(status: Status) -> str:
    """Return the label shown next to an order in that status."""

    match status:
        case Status.DRAFT:
            return "editing"
        case Status.SUBMITTED:
            return "waiting"
        case Status.APPROVED | Status.REJECTED:
            return "closed"
        case _:
            assert_never(status)
```

### Reuse: composition

One object holds another and delegates. `Report` has a `Table`; it is not a
`Table`.

### Type contract: `Protocol`

```python
class Notifier(Protocol):
    def __call__(self, message: str) -> None: ...
```

Any function or object with that shape fits, without inheriting from anything.
For a single method, a `Callable` alias is usually enough.

## Where inheritance stays

- **Exceptions:**

  ```python
  class GenieError(Exception):
      """Base of every error raised by the package."""


  class GenieMessageStatusError(GenieError):
      """The message ended in a status other than COMPLETED."""
  ```

  The caller catches `GenieError` for everything or the subclass for one case.
  Each subclass has a docstring saying when it is raised; `pass` is unnecessary
  when there is a docstring. Keep it one level deep, with a second level only
  when callers need to catch a family (`GenieAPIError` → `GenieRateLimitError`).

- **Framework bases** you do not control: `BaseModel`, `Enum`, SQLAlchemy
  models. Inheriting from `PatientBase` to compose Pydantic schemas is the
  framework's idiom and can stay.

Outside that, before creating a subclass, check whether a `Callable` parameter
or a composed field solves it.

## Edge: Pydantic and `dict`

- Pydantic validates what comes from outside (request body, file). After
  validation the core receives dataclasses or the models themselves, never a
  raw `request.json()`.
- `dict` is the wire format: it comes in and goes out at the edge. If a core
  function takes a `dict` and does `data["a"]["b"][0]["c"]`, a type is missing.
- `TypedDict` fits when the data must remain a `dict` (a JSON response passed
  along) but the shape is known.
