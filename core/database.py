import sqlite3
from datetime import datetime
from pathlib import Path

from core import queries

LOGS_ROOT = Path(__file__).resolve().parent / "Logs"
LOGS_ROOT.mkdir(parents=True, exist_ok=True)
LOGS_PATH = LOGS_ROOT / "SQL_ERRORS.log"

# WRITEs:
	# Creates:
def create_tables(connection):
	"""Create all core SQLite tables, default rows, and triggers.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection used to execute schema statements.

	    Returns
	    -------
	    None
	        Does not return a value.

	    Notes
	    -----
	    Executes ``CREATE_TASK_TABLE``, ``CREATE_CATEGORY_TABLE``,
	    ``INSERT_DEFAULT_CATEGORY``, ``CREATE_USER_TABLE``, and
	    ``TRIGGER_REASSIGN_TASKS_ON_CATEGORY_DELETE`` inside a single
	    transaction.
	    """
	with connection:
		connection.execute(queries.CREATE_TASK_TABLE)
		connection.execute(queries.CREATE_CATEGORY_TABLE)
		connection.execute(queries.INSERT_DEFAULT_CATEGORY)
		connection.execute(queries.CREATE_USER_TABLE)
		connection.execute(queries.TRIGGER_REASSIGN_TASKS_ON_CATEGORY_DELETE)
	# Inserts:
def add_task(connection,name,description,category_id,start_timestamp,finish_timestamp,headstart,status, is_deleted)-> int|None:
	"""Insert a new task row into ``task`` if valid and non-overlapping.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    name : str
	        Task title.
	    description : str or None
	        Optional task details.
	    category_id : int
	        Foreign key referencing ``task_category.id``.
	    start_timestamp : float
	        Task start time as a POSIX timestamp.
	    finish_timestamp : float
	        Task end time as a POSIX timestamp. Must be strictly greater than
	        ``start_timestamp``.
	    headstart : int
	        Lead/head-start value associated with the task.
	    status : str
	        Task status label (e.g., ``"Scheduled"``, ``"In Progress"``,
	        ``"Complete"``).
	    is_deleted : int
	        Soft-delete flag (``0`` for active, ``1`` for soft-deleted).

	    Returns
	    -------
	    int or None
	        Newly inserted row ID on success, or ``None`` if
	        ``finish_timestamp <= start_timestamp``, an overlapping non-deleted
	        task exists, or no integer ID is returned.

	    Raises
	    ------
	    sqlite3.Error
	        Logs the error message and timestamp to ``Logs/SQL_ERRORS.log`` and
	        re-raises the exception.

	    Notes
	    -----
	    ``None`` is returned both when validation/overlap rejects the insert and
	    when no ID is produced—it does not raise a custom error for time overlaps.
	    """
	with connection:
		if finish_timestamp <= start_timestamp:
			return None
		check_overlap = connection.execute(queries.INSERT_NEW_TASK_TIME_OVERLAP_CHECK, (finish_timestamp, start_timestamp)).fetchone()
		if check_overlap is not None:
			return None
		try:
			new_id = connection.execute(queries.INSERT_NEW_TASK, (name, description, category_id, start_timestamp,
																	finish_timestamp, headstart, status, is_deleted)).fetchone()
			if new_id and isinstance(new_id[0], int):
				return new_id[0]
			return None
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise

def add_category(connection,title,description)-> int|None:
	"""Insert a new category row into ``task_category``.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    title : str
	        Category name.
	    description : str or None
	        Optional category description.

	    Returns
	    -------
	    int or None
	        Newly created category ID, or ``None`` if no integer ID is returned.

	    Raises
	    ------
	    sqlite3.Error
	        Logs the error to ``Logs/SQL_ERRORS.log`` and re-raises.
	    """
	with connection:
		try:
			new_cat_id = connection.execute(queries.INSERT_NEW_CATEGORY, (title, description)).fetchone()
			if new_cat_id and isinstance(new_cat_id[0], int):
				return new_cat_id[0]
			return None
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise

def add_user(connection, timezone:str, reminder_status:int|None, resume_on_startup:int|None)-> bool:
	"""Insert initial user settings into ``user`` if row ``id = 1`` does not exist.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    timezone : str
	        IANA timezone name (e.g., ``"UTC"``, ``"Asia/Tokyo"``).
	    reminder_status : int or None
	        Reminder setting flag or ``None``.
	    resume_on_startup : int or None
	        Resume-on-startup setting flag or ``None``.

	    Returns
	    -------
	    bool
	        ``True`` when the insert statement executes without raising.

	    Raises
	    ------
	    sqlite3.Error
	        Logs the error to ``Logs/SQL_ERRORS.log`` and re-raises.
	    """
	with connection:
		try:
			connection.execute(queries.INSERT_DEFAULT_USER, (timezone, reminder_status, resume_on_startup))
			return True
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise

	# Updates:
def update_task(connection,name,description,category_id,start_timestamp,finish_timestamp,headstart,status, is_deleted,_id)-> int|None:
	"""Update an existing task row by ID if timestamps and overlap checks pass.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    name : str
	        Updated task name.
	    description : str or None
	        Updated task description.
	    category_id : int
	        Updated category foreign key ID.
	    start_timestamp : float
	        Updated start POSIX timestamp.
	    finish_timestamp : float
	        Updated finish POSIX timestamp (must be strictly greater than
	        ``start_timestamp``).
	    headstart : int
	        Updated head-start value.
	    status : str
	        Updated status string.
	    is_deleted : int
	        Updated soft-delete flag (``0`` or ``1``).
	    _id : int
	        Primary key ID of the task row to update.

	    Returns
	    -------
	    int or None
	        Updated row ID if returned by the query, or ``None`` if timestamps are
	        invalid, an overlap is detected against another active task, or no row
	        ID is returned.

	    Raises
	    ------
	    sqlite3.Error
	        Logs the error to ``Logs/SQL_ERRORS.log`` and re-raises.
	    """
	with connection:
		if finish_timestamp <= start_timestamp:
			return None
		check_overlap = connection.execute(queries.UPDATE_TASK_TIME_OVERLAP_CHECK, (finish_timestamp, start_timestamp, _id)).fetchone()
		if check_overlap is not None:
			return None
		try:
			updated = connection.execute(queries.UPDATE_TASK,
					                    (name, description, category_id, start_timestamp, finish_timestamp,
					                    headstart, status, is_deleted, _id)).fetchone()
			if updated and isinstance(updated[0], int):
				return updated[0]
			return None
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise

# def update_task_status(connection,status, _id):
# 	with connection:
# 		connection.execute(queries.UPDATE_TASK_STATUS, (status, _id))
#
# def soft_delete_task(connection,_id):
# 	with connection:
# 		connection.execute(queries.SOFT_DELETE_TASK, (_id,))
#
# def edit_task(connection, query:str, new_value,_id:int, ):
# 	with connection:
# 		connection.execute(queries.EDIT_TASK_QUERIES[query], (new_value, _id))

def update_category(connection,_id,title,description)-> int|None:
	"""Update an existing category's title and description by ID.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    _id : int
	        Category primary key ID.
	    title : str
	        New category title.
	    description : str or None
	        New category description.

	    Returns
	    -------
	    int or None
	        Updated category ID on success, or ``None`` otherwise.

	    Raises
	    ------
	    sqlite3.Error
	        Logs the error to ``Logs/SQL_ERRORS.log`` and re-raises.
	    """
	with connection:
		try:
			updated = connection.execute(queries.CATEGORY_UPDATE, (title, description, _id)).fetchone()
			if updated and isinstance(updated[0], int):
				return updated[0]
			return None
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise

def update_user_timezone(connection,timezone:str)-> str|None:
	"""Update the stored user timezone for user ``id = 1``.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    timezone : str
	        New IANA timezone string.

	    Returns
	    -------
	    str or None
	        Updated timezone string if returned by the query, otherwise ``None``.

	    Raises
	    ------
	    sqlite3.Error
	        Logs the error to ``Logs/SQL_ERRORS.log`` and re-raises.
	    """
	with connection:
		try:
			updated = connection.execute(queries.UPDATE_USER, (timezone,)).fetchone()
			if updated and isinstance(updated[0], str):
				return updated[0]
			return None
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise


	# Deletes:
def delete_category(connection,_id)-> bool:
	"""Permanently delete a category row by ID.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    _id : int
	        Category primary key ID to delete.

	    Returns
	    -------
	    bool
	        ``True`` if a deleted row ID was returned, ``False`` otherwise.

	    Raises
	    ------
	    sqlite3.Error
	        Logs the error to ``Logs/SQL_ERRORS.log`` and re-raises.
	    """
	with connection:
		try:
			deleted_id = connection.execute(queries.DELETE_CATEGORY, (_id,)).fetchone()
			if deleted_id and isinstance(deleted_id[0], int):
				return True
			return False
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise

def delete_task(connection,_id)-> bool:
	"""Permanently delete a task row by ID.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    _id : int
	        Task primary key ID to delete.

	    Returns
	    -------
	    bool
	        ``True`` if a deleted row ID was returned, ``False`` otherwise.

	    Raises
	    ------
	    sqlite3.Error
	        Logs the error to ``Logs/SQL_ERRORS.log`` and re-raises.
	    """
	with connection:
		try:
			deleted_id = connection.execute(queries.DELETE_TASK, (_id,)).fetchone()
			if deleted_id and isinstance(deleted_id[0], int):
				return True
			return False
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise

# READs:
# def get_tasks_for_status_update(connection)->list[tuple]:
# 	tasks = connection.execute(queries.SELECT_TASKS_FOR_STATUS_UPDATE).fetchall()
# 	return tasks
#
# def get_tasks_for_report(connection)->list[tuple]|None:
# 	tasks = connection.execute(queries.SELECT_TASKS_FOR_REPORT).fetchone()
# 	if tasks:
# 		return tasks
# 	else:
# 		return None
#
# def get_all_tasks(connection)->list[tuple]:
# 	tasks = connection.execute(queries.SELECT_ALL_TASKS).fetchall()
# 	return tasks
# def get_upcoming_tasks(connection, current_timestamp)->list[tuple]:
# 	tasks = connection.execute(queries.SELECT_UPCOMING_TASKS, (current_timestamp,)).fetchall()
# 	return tasks

def get_category_by_id(connection,_id)->tuple|None:
	"""Fetch a single category row by primary key ID.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    _id : int
	        Category ID.

	    Returns
	    -------
	    tuple or None
	        Raw row tuple ``(id, title, description)`` if found, or ``None``.
	    """
	cat = connection.execute(queries.SELECT_CATEGORY_BY_ID, (_id,)).fetchone()
	if cat:
		return cat
	else:
		return None

def get_category_by_title(connection,title)->tuple|None:
	"""Fetch a single category row by title.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.
	    title : str
	        Category title to look up.

	    Returns
	    -------
	    tuple or None
	        Raw row tuple ``(id, title, description)`` if found, or ``None``.
	    """
	cat = connection.execute(queries.SELECT_CATEGORY_BY_TITLE, (title,)).fetchone()
	if cat:
		return cat
	else:
		return None

def get_all_categories(connection)->list[tuple]|None:
	"""Fetch all category rows from ``task_category``.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.

	    Returns
	    -------
	    list of tuple or None
	        List of raw row tuples if any exist, or ``None`` if no rows are found.
	    """
	cats = connection.execute(queries.SELECT_ALL_CATEGORIES).fetchall()
	if cats:
		return cats
	else:
		return None

def get_timezone(connection)-> str|None:
	"""Fetch the stored timezone string for user ``id = 1``.

	    Parameters
	    ----------
	    connection : sqlite3.Connection
	        Open SQLite connection.

	    Returns
	    -------
	    str or None
	        Timezone string if present and valid ``str``, otherwise ``None``.
	    """
	timezone = connection.execute(queries.SELECT_USER_TIMEZONE).fetchone()
	if timezone and isinstance(timezone[0], str):
		return timezone[0]
	return None

# builder:
def fetch(connection, query, args: list|None = None)->list[tuple]|None:
	"""Execute a SQL read query and return all matching rows.

	    Parameters
	    	----------
	    	connection : sqlite3.Connection
	        	Open SQLite connection.
	    	query : str
	        	SQL query string using ``?`` placeholders if ``args`` is provided.
	    	args : list or None, optional
	        	Parameter values converted to a tuple before execution.

	    Returns
	    	-------
	    	list of tuple or None
	        	Rows returned by ``fetchall()`` (an empty list ``[]`` when no rows
	        	match).
	    """
	if args is not None:
		return connection.execute(query, tuple(args)).fetchall()
	else:
		return connection.execute(query).fetchall()