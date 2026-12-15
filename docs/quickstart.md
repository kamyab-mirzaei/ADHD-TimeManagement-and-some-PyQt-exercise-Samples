# Quickstart

This page walks through initializing the database, creating a category and task, working with timestamps, and avoiding the most common pitfalls when learning the engine.

## 1. Initialize the Tables

Before running queries against a fresh SQLite database, create the tables, default category (`Uncategorized`), and delete trigger:

```python
from connection import create_connection
import database

with create_connection() as conn:
    database.create_tables(conn)
```

## 2. Create a Category and a Task

```python
from category import Category
from chronon import Chron
from task import Task

# Create and save a category
cat = Category(title="Deep Work", description="Focused blocks")
cat_id = cat.save()  # Returns the new integer ID and sets cat.id

# Build start and finish timestamps (in seconds)
start = Chron.now()
finish = start + 3600  # 1 hour later (must be strictly greater than start)

# Create and save a task
task = Task(
    name="Write module outline",
    description="Draft sections 1-3",
    category_id=cat.id or 1,
    start_timestamp=start,
    finish_timestamp=finish,
    head_start=10,
    status="Scheduled",
)
result = task.save()  # Returns "inserted", "updated", or None
```

## 3. Query Tasks

```python
from task import Task

active_tasks = (
    Task.objects
    .filter(is_deleted=0, status="Scheduled")
    .order_by("start_timestamp", "ASC")
    .all()
)

next_task = (
    Task.objects
    .filter(is_deleted=0)
    .order_by("start_timestamp", "ASC")
    .first()
)
```

## Crucial Notes

!!! warning "Database Path Is Relative to `connection.py`"
    `DB_PATH` is resolved as `Path(__file__).resolve().parent / "database.db"`. If you run scripts from different IDEs (such as PyCharm vs. VS Code) or move files across folders, make sure you know **which** `database.db` file `connection.py` is pointing to.

!!! warning "`save()` Returns a String or `None`—Not a `bool`"
    `Task.save()` returns `"inserted"`, `"updated"`, or `None` (for example, when there are no changes, `finish_timestamp <= start_timestamp`, or a schedule overlap occurs). Don't treat a `None` return as a raised exception—check the return value and/or inspect `Logs/SQL_ERRORS.log` if a SQL error occurred.

!!! warning "`delete_soft()` Is Not a Hard Delete"
    `task.delete_soft()` sets `is_deleted = 1` and calls `save()`. The row stays in the `task` table—filter with `is_deleted=0` when querying active tasks.
