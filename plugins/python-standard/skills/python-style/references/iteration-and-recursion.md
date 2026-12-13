# Iteration and recursion

Read when writing or reviewing anything that repeats: a loop, following API
links, polling, retry, walking a nested structure.

## Order of choice

1. Is it a **collection transformation**? Comprehension, generator, builtin or
   `itertools`.
2. Does each step **produce the input of the next**, or is the structure
   **nested**? Recursion, with a ceiling.
3. Neither fits? `for`.

## 1. Transformations

```python
active_emails = [user.email.lower() for user in users if user.is_active]

total = sum(row.amount for row in rows)
has_negative = any(row.amount < 0 for row in rows)

records = [dict(zip(headers, row, strict=True)) for row in rows]
```

- A generator (`sum(... for ...)`) when the result is consumed once.
- `map` only when the function already exists by name: `map(Path, raw_paths)`.
  With a `lambda`, the comprehension reads better.
- `zip(strict=True)` whenever the sequences are supposed to have the same
  length.
- At most two `for` clauses in a comprehension, and only when the second walks
  the first one's item. Beyond that, extract a function.
- Counting and grouping use `Counter`, or a `defaultdict` filled by a short
  `for`. That is clearer than `sorted` plus `itertools.groupby`:

  ```python
  tickets_by_status: dict[str, list[Ticket]] = defaultdict(list)
  for ticket in tickets:
      tickets_by_status[ticket.status].append(ticket)
  ```

`functools.reduce` for folds with no builtin, when the list of steps is dynamic:

```python
Stage = Callable[[str], str]


def apply_stages(text: str, stages: tuple[Stage, ...]) -> str:
    """Run the text through each stage, in order."""

    return reduce(lambda current, stage: stage(current), stages, text)
```

For a fixed three-step pipeline, write the three calls with named
intermediates.

## 2. Recursion

### When it is the right form

Recursion fits when the repetition is "the same function again, with the next
argument": each step's result decides the next step's input. Following an
API's next link, polling until a status changes and retrying with a longer
delay all have that shape. Written as a loop, they need variables reassigned on
every turn; written as recursion, the changing values are the arguments.

It also fits data that is itself recursive: a tree, a nested JSON document.

### The boundary Python sets

Python does not optimise tail calls. Every step pushes a frame and the default
limit is 1000 frames (`sys.getrecursionlimit()`), counting the frames already
on the stack. Past it, `RecursionError`.

Measured on CPython 3.14, one frame per step, from a bare script:

| Steps | Synchronous | `async` |
|---|---|---|
| 500 | works | works |
| 900 | works | works |
| 990 | works | `RecursionError` |
| 1000 | `RecursionError` | `RecursionError` |
| 4000, after `sys.setrecursionlimit(5000)` | works | works |

Under pytest, a web framework or a deep call chain the usable depth is lower
still. From this come the rules:

- **A ceiling in the code:** a `max_*` parameter checked first, raising the
  package's error. "The API never returns that many pages" is not a ceiling.
- **At most 500 steps under the default limit.** That leaves room for the
  frames already on the stack and for `async`.
- **Above 500, raise the limit on purpose.** An application does it once, at
  its composition root, from the same constant that sets the ceiling:
  `sys.setrecursionlimit(MAX_PAGES + 500)`. A library never changes the limit,
  because it does not own the process; above 500 steps it uses a loop.
- **Count every frame per step.** A helper called at each level doubles the
  depth used.

Cost: a recursive step takes a few microseconds more than a loop turn
(1000 pages of 100 items: about 48 ms recursive, 28 ms with a loop). That is
noise next to a network call and real in a hot numeric path.

### Shape

The public function holds the defaults and calls a private step whose state
parameters are all required and keyword-only. The step has its base case
first, as a guard clause.

```python
# ❌ state with a default: forgetting to pass max_iterations on resets it
#    silently, and callers can pass current_iteration by mistake
async def get_message(self, max_iterations: int = 20, current_iteration: int = 0) -> dict:
    ...
    return await self.get_message(current_iteration=current_iteration + 1)
```

With required state, the same mistake is a `TypeError` on the first run.
Counting down (`attempts_left`) instead of up means one parameter does the job
of two.

### Following links

The full example is in `SKILL.md` (`fetch_all_items` and `_follow`). What to
notice:

- `fetch_page` is an argument, so a test passes a fake and needs no network.
- The step passes on a tuple of pages, which copies one reference per page.
  The items are flattened once, at the end. Accumulating
  `[*items, *page.items]` on every step would re-copy every item each time.
- `len(pages)` is the counter, so there is no separate one to keep in sync.
- The same shape works with `async def` and `await`.

### Polling

```python
async def wait_for_final_message(
    fetch: FetchMessage,
    url: str,
    *,
    max_attempts: int = DEFAULT_MAX_ATTEMPTS,
    interval_secs: float = DEFAULT_POLL_INTERVAL_SECS,
) -> Message:
    """Poll the message until it reaches a final status."""

    return await _poll(fetch, url, attempts_left=max_attempts, interval_secs=interval_secs)


async def _poll(fetch: FetchMessage, url: str, *, attempts_left: int, interval_secs: float) -> Message:
    message = await fetch(url)

    if message.is_final:
        return message

    if attempts_left <= 1:
        raise errors.GenieMaxAttemptsError(f"no final status from {url}")

    await asyncio.sleep(interval_secs)

    return await _poll(fetch, url, attempts_left=attempts_left - 1, interval_secs=interval_secs)
```

A wait bounded only by a deadline has no depth ceiling. Give it a maximum
number of attempts as well, or write it as a loop inside `asyncio.timeout`.

### Retry with growing delay

```python
async def with_retry[T](
    call: Callable[[], Awaitable[T]],
    *,
    max_attempts: int = 3,
    delay_secs: float = 1.0,
) -> T:
    """Run `call`, retrying with a doubled delay while the error is transient."""

    return await _attempt(call, attempts_left=max_attempts, delay_secs=delay_secs)


async def _attempt[T](call: Callable[[], Awaitable[T]], *, attempts_left: int, delay_secs: float) -> T:
    try:
        return await call()
    except TransientError:
        if attempts_left <= 1:
            raise

    await asyncio.sleep(delay_secs)

    return await _attempt(call, attempts_left=attempts_left - 1, delay_secs=delay_secs * 2)
```

- The recursive call is after the `except` block, not inside it. Inside, every
  retry's exception would chain onto the previous one.
- Retry only idempotent calls and only errors that are transient. Add random
  jitter to the delay when many clients may retry at the same moment.
- Check that nothing between the call and the retry translates the exception
  into another type: a retry waiting for `HTTPStatusError` never fires if the
  function it wraps already converted it to the package's own error.

### Nested structure

The recursion follows the shape of the data. Breadth is iteration, depth is
recursion, and the depth has a ceiling because the input may not be yours.

```python
def flatten(data: Mapping[str, object], *, max_depth: int = DEFAULT_MAX_DEPTH) -> dict[str, object]:
    """Flatten a nested mapping into dotted keys (`a.b.c`)."""

    return dict(_leaves(data, prefix="", depth_left=max_depth))


def _leaves(data: Mapping[str, object], *, prefix: str, depth_left: int) -> Iterator[tuple[str, object]]:
    if depth_left < 0:
        raise errors.NestingTooDeepError(f"nested deeper than allowed at '{prefix}'")

    for name, item in data.items():
        if isinstance(item, Mapping) and item:
            yield from _leaves(item, prefix=f"{prefix}{name}.", depth_left=depth_left - 1)
        else:
            yield f"{prefix}{name}", item
```

An empty mapping is kept as a leaf. A key that already contains a dot can
collide with a nested path, so validate the keys first when that matters.

For directories, use `Path.walk`, `Path.rglob` or `os.walk`. They handle
symlink loops and are several times faster than a hand-written recursive scan.

### Repeated subproblems

```python
@cache
def count_paths(rows: int, columns: int) -> int:
    """Count the paths between opposite corners of a grid, moving only down and right."""

    if rows == 1 or columns == 1:
        return 1

    return count_paths(rows - 1, columns) + count_paths(rows, columns - 1)
```

Without `@cache` the cost is exponential; with it, each pair is computed once.
The cache does not reduce the depth, which here is `rows + columns`: the same
500-step rule applies to the arguments. It only works for a pure function with
hashable arguments.

## 3. When recursion is the wrong form

```python
# ❌ depth = len(values): fails near 1000 items,
#    and values[1:] copies the list on every call (quadratic cost)
def total(values: list[float]) -> float:
    if not values:
        return 0

    return values[0] + total(values[1:])


# ✅
total = sum(values)
```

If the recursion walks a flat sequence item by item, it is a transformation in
disguise: go back to step 1.

## 4. When the `for` stays

- The body is only an effect, with no value to return:

  ```python
  for path in stale_paths:
      path.unlink()
  ```

- There is no ceiling, or the depth would follow the size of a flat collection.
- The bound is above 500 steps inside a library.
- It is a hot path, called millions of times.
- The body needs a per-item `try/except` with several statements and a
  comprehension would be unreadable.
- It fills a `defaultdict` or yields from a generator function.

A `for` like that does not break the standard. What breaks it is the `for` that
accumulates into a list what a comprehension says in one line, or the `while`
with no ceiling.

## 5. Concurrency

Several independent `await`s are not a sequential loop. Run them in a
`TaskGroup` with a concurrency limit; if one fails, the group cancels the
others instead of leaving them running.

```python
async def fetch_all(item_ids: Sequence[str], *, limit: int = 10) -> list[Item]:
    """Fetch every item concurrently, with at most `limit` requests in flight."""

    semaphore = asyncio.Semaphore(limit)

    async def fetch_one(item_id: str) -> Item:
        async with semaphore:
            return await fetch_item(item_id)

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(fetch_one(item_id)) for item_id in item_ids]

    return [task.result() for task in tasks]
```
