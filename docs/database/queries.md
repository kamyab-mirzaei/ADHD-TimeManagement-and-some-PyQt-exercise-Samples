# SQL Queries & Schema

`queries.py` stores the SQLite statements used by `database.py` and `TaskQuery`:

- **Tables:**
  - `task`: stores `id`, `name`, `description`, `category_id` (foreign key to `task_category.id`), `start_timestamp`, `finish_timestamp`, `headstart`, `status`, and `is_deleted` (default `0`).
  - `task_category`: stores `id`, `title` (`UNIQUE`), and `description`.
  - `user`: stores `id`, `timezone`, `reminder_status`, and `resume_on_startup`.
- **Overlap checks:** `INSERT_NEW_TASK_TIME_OVERLAP_CHECK` and `UPDATE_TASK_TIME_OVERLAP_CHECK` check for non-deleted tasks (`is_deleted = 0`) whose time range overlaps `(new_start, new_finish)`.
- **Trigger:** `TRIGGER_REASSIGN_TASKS_ON_CATEGORY_DELETE` (`category_delete`) reassigns tasks to `'Uncategorized'` before deleting a category whose title is not `'Uncategorized'`.
