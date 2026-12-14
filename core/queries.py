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

CREATE_CATEGORY_TABLE = """CREATE TABLE IF NOT EXISTS task_category (
	id	INTEGER,
	title	TEXT UNIQUE,
	description	TEXT,
	PRIMARY KEY(id)
);"""

CREATE_USER_TABLE = """CREATE TABLE IF NOT EXISTS "user" (
    id INTEGER,
	timezone	TEXT,
	reminder_status	INTEGER,
	resume_on_startup	INTEGER,
    PRIMARY KEY(id AUTOINCREMENT)
);"""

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

# Insert:
INSERT_DEFAULT_CATEGORY = """INSERT INTO task_category (title, description)
SELECT 'Uncategorized', 'Default'
WHERE NOT EXISTS (
    SELECT 1 FROM task_category WHERE title = 'Uncategorized'
);"""

INSERT_NEW_TASK = """INSERT INTO task (name, description, category_id, start_timestamp,finish_timestamp, headstart, status, is_deleted) 
					 VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id;"""

INSERT_NEW_TASK_TIME_OVERLAP_CHECK = """SELECT id
FROM task
WHERE start_timestamp < ?   -- new_finish
  AND finish_timestamp > ?  -- new_start
  AND is_deleted = 0
LIMIT 1;"""

INSERT_NEW_CATEGORY = "INSERT INTO task_category (title, description) VALUES (?, ?) RETURNING id;"

INSERT_DEFAULT_USER = """INSERT INTO user (id, timezone, reminder_status, resume_on_startup)
SELECT 1, ?, ?, ?
WHERE NOT EXISTS(
    SELECT 1 FROM user WHERE id = 1
    );"""

# Update:
SOFT_DELETE_TASK = "UPDATE task SET is_deleted = 1 WHERE id = ?;"

UPDATE_TASK = """UPDATE task 
SET name = ?, description = ?, category_id = ?, start_timestamp = ?,
    finish_timestamp = ?, headstart = ?, status =?, is_deleted = ?
WHERE id =? RETURNING id;"""

UPDATE_TASK_TIME_OVERLAP_CHECK = """SELECT id
FROM task
WHERE start_timestamp < ?   -- new_finish
  AND finish_timestamp > ?  -- new_start
  AND id != ?
  AND is_deleted = 0
LIMIT 1;"""

UPDATE_USER = "UPDATE user SET timezone = ? WHERE id = 1 RETURNING timezone;"

EDIT_TASK_QUERIES = {
	"name" : "UPDATE task SET name = ? WHERE id = ?;",
	"start" : "UPDATE task SET start_timestamp = ? WHERE id = ?;",
	"finish" : "UPDATE task SET finish_timestamp = ? WHERE id = ?;",
	"category" : "UPDATE task SET category_id = ? WHERE id = ?;",
	"headstart" : "UPDATE task SET headstart = ? WHERE id = ?;"
}

UPDATE_TASK_STATUS = "UPDATE task SET status = ? WHERE id = ?;"

CATEGORY_UPDATE ="""UPDATE task_category
SET title = ?, description = ?
WHERE id = ? RETURNING id;"""

# delete:
DELETE_CATEGORY = "DELETE FROM task_category WHERE id = ? RETURNING id;"

DELETE_TASK = "DELETE FROM task WHERE id = ? RETURNING id;"

	# Read:
SELECT_ALL_TASKS = """
SELECT task.id, task.name, task.description, task_category.title AS category, task.start_timestamp, 
task.finish_timestamp, task.headstart, task.status
FROM task
JOIN task_category ON task_category.id = task.category_id
WHERE task.is_deleted = 0
ORDER BY task.start_timestamp;"""

SELECT_UPCOMING_TASKS = """
SELECT task.id, task.name, task.description, task_category.title AS category, task.start_timestamp, 
task.finish_timestamp, task.headstart, task.status
FROM task
JOIN task_category ON task_category.id = task.category_id
WHERE task.is_deleted = 0 AND task.start_timestamp > ?
ORDER BY task.start_timestamp;"""

SELECT_CATEGORY_BY_TITLE = "SELECT id, title, description FROM task_category WHERE title = ?"
SELECT_CATEGORY_BY_ID = "SELECT id, title, description FROM task_category WHERE id = ?"
SELECT_ALL_CATEGORIES = "SELECT id, title, description FROM task_category;"

SELECT_TASKS_FOR_STATUS_UPDATE = """SELECT task.id, task.start_timestamp, task.finish_timestamp, task.headstart, task.status 
FROM task WHERE is_deleted = 0;"""

SELECT_TASKS_FOR_REPORT = """SELECT task.id, task.name, task.start_timestamp, task.finish_timestamp, task.headstart, task.status 
FROM task 
WHERE is_deleted = 0 AND task.status != 'Completed' 
ORDER BY task.start_timestamp;"""

SELECT_USER_TIMEZONE = "SELECT timezone FROM user WHERE id=1"