# Connection & Database Helpers

## `connection.py`

`create_connection()` is a context manager that opens a SQLite connection to `DB_PATH` (`Path(__file__).resolve().parent / "database.db"`) and closes it in a `finally` block when the `with` block exits.

```python
from connection import create_connection

with create_connection() as conn:
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
```

## `database.py`

`database.py` wraps SQL execution around `queries.py` constants:

- **Schema setup:** `create_tables(connection)` creates `task`, `task_category`, `user`, the default `Uncategorized` category, and the category-delete trigger.
- **Task writes:** `add_task(...)` and `update_task(...)` validate that `finish_timestamp > start_timestamp`, check for overlapping non-deleted tasks, execute the write, and return the row `int` ID or `None`. `delete_task(connection, _id)` returns `bool`.
- **Category & user helpers:** `add_category`, `update_category`, `delete_category`, `get_category_by_id`, `get_category_by_title`, `get_all_categories`, `add_user`, `update_user_timezone`, and `get_timezone`.
- **Generic reader:** `fetch(connection, query, args=None)` executes a query and returns matching rows via `.fetchall()`.
- **Error logging:** SQLite errors during write operations append a timestamped entry to `Logs/SQL_ERRORS.log` and re-raise `sqlite3.Error`.
