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
	with connection:
		connection.execute(queries.CREATE_TASK_TABLE)
		connection.execute(queries.CREATE_CATEGORY_TABLE)
		connection.execute(queries.INSERT_DEFAULT_CATEGORY)
		connection.execute(queries.CREATE_USER_TABLE)
		connection.execute(queries.INSERT_DEFAULT_USER, (None, None, None))
		connection.execute(queries.TRIGGER_REASSIGN_TASKS_ON_CATEGORY_DELETE)

	# Inserts:
def add_task(connection,name,description,category_id,start_timestamp,finish_timestamp,headstart,status, is_deleted):
	with connection:
		if finish_timestamp <= start_timestamp:
			print("finish_timestamp is less than start_timestamp")
			return None
		check_overlap = connection.execute(queries.INSERT_NEW_TASK_TIME_OVERLAP_CHECK, (finish_timestamp, start_timestamp)).fetchone()
		if check_overlap is not None:
			print("Cant add task due to time overlap")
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

def add_category(connection,title,description):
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

def add_user(connection, timezone:str, reminder_status:int|None, resume_on_startup:int|None):
	with connection:
		try:
			connection.execute(queries.INSERT_DEFAULT_USER, (timezone, reminder_status, resume_on_startup))
			return True
		except sqlite3.Error as e:
			with open(LOGS_PATH, "a") as log_file:
				log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H-%M')}: {str(e)}\n")
			raise

	# Updates:
def update_task(connection,name,description,category_id,start_timestamp,finish_timestamp,headstart,status, is_deleted,_id):
	with connection:
		if finish_timestamp <= start_timestamp:
			print("finish_timestamp is less than start_timestamp")
			return None
		check_overlap = connection.execute(queries.UPDATE_TASK_TIME_OVERLAP_CHECK, (finish_timestamp, start_timestamp, _id)).fetchone()
		if check_overlap is not None:
			print("Cant add task due to time overlap")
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

def update_task_status(connection,status, _id):
	with connection:
		connection.execute(queries.UPDATE_TASK_STATUS, (status, _id))

def soft_delete_task(connection,_id):
	with connection:
		connection.execute(queries.SOFT_DELETE_TASK, (_id,))

def edit_task(connection, query:str, new_value,_id:int, ):
	with connection:
		connection.execute(queries.EDIT_TASK_QUERIES[query], (new_value, _id))

def update_category(connection,_id,title,description):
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

def update_user_timezone(connection,timezone:str):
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
def delete_category(connection,_id):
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

def delete_task(connection,_id):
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
def get_tasks_for_status_update(connection):
	tasks = connection.execute(queries.SELECT_TASKS_FOR_STATUS_UPDATE).fetchall()
	return tasks

def get_tasks_for_report(connection):
	tasks = connection.execute(queries.SELECT_TASKS_FOR_REPORT).fetchone()
	if tasks:
		return tasks
	else:
		return None

def get_all_tasks(connection):
	tasks = connection.execute(queries.SELECT_ALL_TASKS).fetchall()
	return tasks
def get_upcoming_tasks(connection, current_timestamp):
	tasks = connection.execute(queries.SELECT_UPCOMING_TASKS, (current_timestamp,)).fetchall()
	return tasks

def get_category_by_id(connection,_id):
	cat = connection.execute(queries.SELECT_CATEGORY_BY_ID, (_id,)).fetchone()
	if cat:
		return cat
	else:
		return None

def get_category_by_title(connection,title):
	cat = connection.execute(queries.SELECT_CATEGORY_BY_TITLE, (title,)).fetchone()
	if cat:
		return cat
	else:
		return None

def get_all_categories(connection):
	cats = connection.execute(queries.SELECT_ALL_CATEGORIES).fetchall()
	if cats:
		return cats
	else:
		return None

def get_timezone(connection):
	timezone = connection.execute(queries.SELECT_USER_TIMEZONE).fetchone()
	if timezone and isinstance(timezone[0], str):
		return timezone[0]
	return None

# builder:
def fetch(connection, query, args: list|None = None):
	if args is not None:
		# print(args)
		return connection.execute(query, tuple(args)).fetchall()
	else:
		return connection.execute(query).fetchall()