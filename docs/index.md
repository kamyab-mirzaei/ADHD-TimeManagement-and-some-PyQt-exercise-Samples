# Core Engine Wiki

Welcome to the **Core Engine** documentation. This module provides the data persistence, querying, category management, and timezone-aware timekeeping layer for your application before any UI (such as PyQt) is attached.

## How the Engine Is Organized

The engine is split into two clear layers:

1. **Persistence & SQL Layer** (`connection.py`, `database.py`, `queries.py`)
   - Opens and safely closes SQLite connections anchored to the module directory.
   - Holds raw SQL DDL, DML, overlap checks, and triggers.
   - Executes writes/reads with error logging to `Logs/SQL_ERRORS.log`.
2. **Domain Models & Time Layer** (`task.py`, `category.py`, `user.py`, `chronon.py`)
   - `Task` and `TaskQuery`: model scheduled tasks, track in-memory edits vs. saved state, and build SQL `SELECT` queries.
   - `Category`: represents task categories and handles CRUD operations against `task_category`.
   - `User`: manages class-level user settings (especially the active timezone) and persists them to SQLite.
   - `Chron` and `ChronObject`: convert between human dates/datetimes, POSIX epoch timestamps, and formatted display strings in the user's timezone.

## Mental Model Before You Start

!!! tip "In-Memory vs. Database State"
    Working with `Task` and `Category` is a two-step mental model:
    - **In Python memory:** Creating or editing attributes (`task.status = "Complete"`, `category.title = "Work"`) only changes the object in RAM.
    - **In SQLite:** Nothing is written to `database.db` until you call `.save()` (or a helper method like `task.mark_complete()` that calls `self.save()` for you).

## Where to Go Next

- **New to the codebase?** Read [Quickstart](quickstart.md) first to avoid common path, timestamp, and return-value surprises.
- **Querying or mutating tasks?** Go to [Task & TaskQuery](models/task.md).
- **Working with timezones and timestamps?** Read [User & Timezones](models/user.md) and [Chron & ChronObject](models/chronon.md).
