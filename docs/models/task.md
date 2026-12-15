# Task & TaskQuery

`task.py` contains three pieces:

- **`TaskQueryDescriptor`**: Exposes `Task.objects` on the `Task` class (and blocks `instance.objects`).
- **`Task`**: Represents a single task row with change tracking ("dirty tracking") and convenience state methods.
- **`TaskQuery`**: A chainable query builder that constructs SQL `SELECT` statements and returns `Task` objects or `None`.

## Understanding `Task` Lifecycle & State

When you instantiate or load a `Task`, it records an initial snapshot (`_initial_state`) of its tracked attributes (excluding `_id` and `_initial_state`).

### Mutating Attributes vs. Saving

| Action | Mutates Python Object? | Writes to SQLite? | What It Returns |
| :--- | :---: | :---: | :--- |
| `task.status = "Complete"` | Yes | **No** | Nothing (`None`) |
| `task.is_changed()` | No | **No** | `bool` (`True` if modified since init/last save) |
| `task.save()` | Sets `_id` on insert; updates snapshot | **Yes** (if new or changed & valid) | `"inserted"`, `"updated"`, or `None` |
| `task.mark_complete()` | Sets `status = "Complete"`, then calls `save()` | **Yes** | Return value of `save()` (`str | None`) |
| `task.mark_in_progress()` | Sets `status = "In Progress"`, then calls `save()` | **Yes** | Return value of `save()` (`str | None`) |
| `task.delete_soft()` | Sets `is_deleted = 1`, then calls `save()` | **Yes** | Return value of `save()` (`str | None`) |
| `task.restore()` | Sets `is_deleted = 0`, then calls `save()` | **Yes** | Return value of `save()` (`str | None`) |
| `task.is_saved()` | No | **No** | `bool` (`True` if `task.id is not None`) |

!!! info "Why `save()` Might Return `None`"
    In `database.py`, both `add_task` and `update_task` return `None` if:
    - `finish_timestamp <= start_timestamp`, or
    - Another non-deleted task overlaps the `(start_timestamp, finish_timestamp)` window.

    In those cases, `Task.save()` also returns `None` and does **not** update `_initial_state`.

## Using `TaskQuery` Safely

Accessing `Task.objects` returns a new `TaskQuery` instance. Chain `.filter(...)` and `.order_by(...)` first, then finish the chain with a **terminal method**:

### Terminal Methods: What Each One Returns

- **`.all(limit=None)`** -> **Always returns `list[Task]`**. Returns `[]` (an empty list, **never** `None`) when no rows match.
- **`.first()`** -> **Returns `Task | None`**. Returns a single `Task` instance or `None` (a single object or `None`, **never** a list).
- **`.last()`** -> **Returns `Task | None`**. Returns a single `Task` instance or `None`.

!!! warning "How `.last()` Works with `order_by()`"
    `TaskQuery._query_builder(method="last")` flips trailing `ASC` and `DESC` suffixes in `_order_by` before applying `LIMIT 1`. Always verify your `.order_by(col, order)` arguments when using `.last()` so the direction matches what you intend.

### Example Query Chain

```python
from task import Task

matches = (
    Task.objects
    .filter(search="gym", is_deleted=0, category="Training")
    .order_by("start_timestamp", "DESC")
    .all(limit=5)
)
```
