import sqlite3
import queries

# WRITEs:
	# Creates:
def create_tables(connection):
	with connection:
		connection.execute(queries.CREATE_TASK_TABLE)
		connection.execute(queries.CREATE_CATEGORY_TABLE)
		connection.execute(queries.INSERT_DEFAULT_CATEGORY)
		connection.execute(queries.CREATE_USER_TABLE)
		connection.execute(queries.TRIGGER_REASSIGN_TASKS_ON_CATEGORY_DELETE)
	# Inserts:
def add_task(connection,name,description,category_id,start_timestamp,finish_timestamp,headstart,status):
	with connection:
		connection.execute(queries.INSERT_NEW_TASK,(name,description,category_id,start_timestamp,finish_timestamp,headstart,status))

def add_category(connection,title,description):
	with connection:
		connection.execute(queries.INSERT_NEW_CATEGORY,(title,description))
	# Updates:
def update_task_status(connection,status, _id):
	with connection:
		connection.execute(queries.UPDATE_TASK_STATUS, (status, _id))

def soft_delete_task(connection,_id):
	with connection:
		connection.execute(queries.SOFT_DELETE_TASK,(_id,))

def edit_task(connection, query:str, new_value,_id:int, ):
	with connection:
		connection.execute(queries.EDIT_TASK_QUERIES[query],(new_value,_id))

	# Deletes:
def delete_category(connection,_id):
	with connection:
		connection.execute(queries.DELETE_CATEGORY,(_id,))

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

def get_category_id(connection,title):
	cat_id = connection.execute(queries.SELECT_CATEGORY_ID_BY_NAME,(title,)).fetchone()
	if cat_id:
		return cat_id[0]
	else:
		return None

def get_all_categories(connection):
	cats = connection.execute(queries.SELECT_ALL_CATEGORIES).fetchall()
	return cats