"""SQLite DDL, DML, trigger, and query string constants for the task engine."""
	# Write:
# Create:
CREATE_TASK_TABLE = """CREATE TABLE IF NOT EXISTS task (
	id	INTEGER,
	name	TEXT,
	description	TEXT,
	category_id	INTEGER,
	start_timestamp	REAL,
	finish_timestamp	INTEGER,
	headstart	TEXT,
	status	TEXT,
	is_deleted	INTEGER DEFAULT 0,
	PRIMARY KEY(id AUTOINCREMENT),
	FOREIGN KEY(category_id) REFERENCES task_category(id)
);"""
"""str: DDL statement creating the ``task`` table if it does not exist."""

CREATE_CATEGORY_TABLE = """CREATE TABLE IF NOT EXISTS task_category (
	id	INTEGER,
	title	TEXT UNIQUE,
	description	TEXT,
	PRIMARY KEY(id)
);"""
"""str: DDL statement creating the ``task_category`` table if it does not exist."""

CREATE_USER_TABLE = """CREATE TABLE IF NOT EXISTS "user" (
    id INTEGER,
	timezone	TEXT,
	reminder_status	INTEGER,
	resume_on_startup	INTEGER,
    PRIMARY KEY(id AUTOINCREMENT)
);"""
"""str: DDL statement creating the ``user`` settings table if it does not exist."""

TRIGGER_REASSIGN_TASKS_ON_CATEGORY_DELETE = """CREATE TRIGGER IF NOT EXISTS category_delete
    BEFORE DELETE ON task_category
    WHEN OLD.title != 'Uncategorized'
    BEGIN
        UPDATE task set category_id = (
        SELECT id
        FROM task_category
        WHERE title = 'Uncategorized')
        WHERE category_id = OLD.id;
    end;"""
"""str: SQLite trigger reassigning tasks to ``Uncategorized`` before deleting a category."""

# Insert:
INSERT_DEFAULT_CATEGORY = """INSERT INTO task_category (title, description)
SELECT 'Uncategorized', 'Default'
WHERE NOT EXISTS (
    SELECT 1 FROM task_category WHERE title = 'Uncategorized'
);"""
"""str: Idempotent insert ensuring the ``Uncategorized`` category exists."""

INSERT_NEW_TASK = """INSERT INTO task (name, description, category_id, start_timestamp,finish_timestamp, headstart, status, is_deleted) 
					 VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id;"""
"""str: Insert statement for a new task row, returning its generated ``id``."""

INSERT_NEW_TASK_TIME_OVERLAP_CHECK = """SELECT id
FROM task
WHERE start_timestamp < ?   -- new_finish
  AND finish_timestamp > ?  -- new_start
  AND is_deleted = 0
LIMIT 1;"""
"""str: Query checking whether an active task overlaps ``(new_start, new_finish)``."""

INSERT_NEW_CATEGORY = "INSERT INTO task_category (title, description) VALUES (?, ?) RETURNING id;"
"""str: Insert statement for a new category row, returning its ``id``."""

INSERT_DEFAULT_USER = """INSERT INTO user (id, timezone, reminder_status, resume_on_startup)
SELECT 1, ?, ?, ?
WHERE NOT EXISTS(
    SELECT 1 FROM user WHERE id = 1
    );"""
"""str: Idempotent insert statement for user row ``id = 1``."""

# Update:
SOFT_DELETE_TASK = "UPDATE task SET is_deleted = 1 WHERE id = ?;"
"""str: Legacy update statement setting ``is_deleted = 1`` for a task ID."""

UPDATE_TASK = """UPDATE task 
SET name = ?, description = ?, category_id = ?, start_timestamp = ?,
    finish_timestamp = ?, headstart = ?, status =?, is_deleted = ?
WHERE id =? RETURNING id;"""
"""str: Update statement for all editable task fields, returning ``id``."""

UPDATE_TASK_TIME_OVERLAP_CHECK = """SELECT id
FROM task
WHERE start_timestamp < ?   -- new_finish
  AND finish_timestamp > ?  -- new_start
  AND id != ?
  AND is_deleted = 0
LIMIT 1;"""
"""str: Query checking active-task overlaps excluding task ID ``?``."""

UPDATE_USER = "UPDATE user SET timezone = ? WHERE id = 1 RETURNING timezone;"
"""str: Update statement for the timezone of user row ``id = 1``."""

EDIT_TASK_QUERIES = {
	"name" : "UPDATE task SET name = ? WHERE id = ?;",
	"start" : "UPDATE task SET start_timestamp = ? WHERE id = ?;",
	"finish" : "UPDATE task SET finish_timestamp = ? WHERE id = ?;",
	"category" : "UPDATE task SET category_id = ? WHERE id = ?;",
	"headstart" : "UPDATE task SET headstart = ? WHERE id = ?;"
}
"""dict[str, str]: Legacy column-specific update SQL snippets keyed by field name."""

UPDATE_TASK_STATUS = "UPDATE task SET status = ? WHERE id = ?;"
"""str: Legacy update statement modifying only ``status`` for a task ID."""

CATEGORY_UPDATE ="""UPDATE task_category
SET title = ?, description = ?
WHERE id = ? RETURNING id;"""
"""str: Update statement for category ``title`` and ``description``, returning ``id``."""

# delete:
DELETE_CATEGORY = "DELETE FROM task_category WHERE id = ? RETURNING id;"
"""str: Delete statement removing a category row by ``id``."""

DELETE_TASK = "DELETE FROM task WHERE id = ? RETURNING id;"
"""str: Delete statement removing a task row by ``id``."""

	# Read:
SELECT_ALL_TASKS = """
SELECT task.id, task.name, task.description, task_category.title AS category, task.start_timestamp, 
task.finish_timestamp, task.headstart, task.status
FROM task
JOIN task_category ON task_category.id = task.category_id
WHERE task.is_deleted = 0
ORDER BY task.start_timestamp;"""
"""str: Legacy select query joining active tasks with their category title."""

SELECT_UPCOMING_TASKS = """
SELECT task.id, task.name, task.description, task_category.title AS category, task.start_timestamp, 
task.finish_timestamp, task.headstart, task.status
FROM task
JOIN task_category ON task_category.id = task.category_id
WHERE task.is_deleted = 0 AND task.start_timestamp > ?
ORDER BY task.start_timestamp;"""
"""str: Legacy select query for active tasks starting after a timestamp."""

SELECT_CATEGORY_BY_TITLE = "SELECT id, title, description FROM task_category WHERE title = ?"
"""str: Select query fetching a category row by exact ``title``."""
SELECT_CATEGORY_BY_ID = "SELECT id, title, description FROM task_category WHERE id = ?"
"""str: Select query fetching a category row by ``id``."""
SELECT_ALL_CATEGORIES = "SELECT id, title, description FROM task_category;"
"""str: Select query fetching all rows from ``task_category``."""

SELECT_TASKS_FOR_STATUS_UPDATE = """SELECT task.id, task.start_timestamp, task.finish_timestamp, task.headstart, task.status 
FROM task WHERE is_deleted = 0;"""
"""str: Legacy select query fetching active tasks for status evaluation."""

SELECT_TASKS_FOR_REPORT = """SELECT task.id, task.name, task.start_timestamp, task.finish_timestamp, task.headstart, task.status 
FROM task 
WHERE is_deleted = 0 AND task.status != 'Completed' 
ORDER BY task.start_timestamp;"""
"""str: Legacy select query fetching non-completed active tasks."""

SELECT_USER_TIMEZONE = "SELECT timezone FROM user WHERE id=1"
"""str: Select query fetching the timezone string for user ``id = 1``."""