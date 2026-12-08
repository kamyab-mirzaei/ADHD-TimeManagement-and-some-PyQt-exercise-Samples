from datetime import datetime
import time
import threading
import sqlite3
import database



menu = """Select an option:

1)Insert a new Task
2)View ALL Tasks
3)View Upcoming Tasks
4)delete a Task
5)Edit a Task
6)Insert a Category
7)View Categories
8)Delete a Category
9)Report now
10)Exit

your Selection: """

welcome_text = ("|-----------------------------WELCOME------------------------------|\n"
"**** In this console you can test python logic on your database ****\n\n")
print(welcome_text)

conn = sqlite3.connect("database.db")
database.create_tables(conn)
thread = None

# Functions:
    # Helper functions:
def get_timestamp(time_str):
    fmt = "%d-%m-%Y %H-%M"
    return datetime.strptime(time_str, fmt).timestamp()

def format_timestamp(timestamp):
    fmt = "%d-%m-%Y %H-%M"
    return datetime.fromtimestamp(timestamp).strftime(fmt)

def show_tasks(filter: str):
    if filter == "all":
        tasks = database.get_all_tasks(conn)
    elif filter == "upcoming":
        current_timestamp = float(datetime.now().timestamp())
        tasks = database.get_upcoming_tasks(conn, current_timestamp)
    else:
        return
    for task in tasks:
        print(
            f"{task[0]}: {task[1]} ({task[2]}), category: {task[3]}, Start: {format_timestamp(task[4])}, Finish: {format_timestamp(task[5])}, Headstart: {task[6]}, status: {task[7]}.\n")

def update_status():
    current_timestamp = float(datetime.now().timestamp())
    tasks = database.get_tasks_for_status_update(conn)
    for task in tasks:
        if task[1] > current_timestamp:
            # scheduled
            if task[4] != "Scheduled":
                database.update_task_status(conn, "Scheduled", task[0])
        elif task[1] <= current_timestamp <= task[2]:
            # in progress
            if task[4] != "In Progress":
                database.update_task_status(conn, "In Progress", task[0])
        elif task[2] < current_timestamp:
            # completed
            if task[4] != "Completed":
                database.update_task_status(conn, "Completed", task[0])

def set_timer(task, timer):
    global thread
    time.sleep(timer)
    show_once = 0
    if show_once == 0:
        print(f"\n *****Get ready to plan your next task: ({task})!*****")
        thread = None
        show_once += 1
    else:
        return

def start_task_timer(task, timer:float | int):
    global thread
    if thread is None:
        thread = threading.Thread(target=set_timer, args=(task, timer,), daemon=True)
        thread.start()
        return "Timer set!"
    else:
        return "Timer is already active!"


    # Main functions:
def insert_new_task():
    name = input('Enter new task name: ')
    description = input('Enter new task description: ')
    cats = database.get_all_categories(conn)
    print('|-----ALL CATEGORIES-----|\n')
    for cat in cats:
        print(f"{cat[0]}: {cat[1]}")
    cat_selector = input('Choose a category title: ').title()
    category_id = database.get_category_id(conn, cat_selector)
    start_date = input('Enter start date (dd-mm-YYYY): ')
    start_time = input('Enter start time (HH-mm): ')
    finish_date = input('Enter finish date (dd-mm-YYYY): ')
    finish_time = input('Enter finish time (HH-mm): ')
    start_timestamp = get_timestamp(f"{start_date} {start_time}")
    finish_timestamp = get_timestamp(f"{finish_date} {finish_time}")
    current_timestamp = datetime.now().timestamp()
    headstart = input("Enter head start time in minutes or leave blank: ")
    if headstart == "":
        headstart = 0
    status = ""
    if start_timestamp > current_timestamp:
        status = "Scheduled"
    elif start_timestamp <= current_timestamp < finish_timestamp:
        status = "In progress"
    elif finish_timestamp <= current_timestamp:
        status = "Completed"
    else:
        status = "Other cases to be delt with later"
    database.add_task(conn,name,description, category_id, start_timestamp, finish_timestamp, int(headstart), status)

def view_all_tasks():
    update_status()
    print('|-----ALL TASKS-----|\n')
    show_tasks("all")

def view_upcoming_tasks():
    current_timestamp = float(datetime.now().timestamp())
    print('|-----UPCOMING TASKS-----|\n')
    show_tasks("upcoming")

def delete_task():
    print('|-----ACTIVE TASKS-----|\n')
    show_tasks("all")
    task_id = int(input('Enter task ID: '))
    check = input("Are you 'SURE' you want to delete this task? (Y/n): ")
    if check.lower() == "y" or not check:
        database.soft_delete_task(conn, task_id)
        print(f"Task with ID:({task_id}) Deleted.\n")
    elif check.lower() == "n":
        print('Deleting canceled\n')
    else:
        print('Invalid Input\n')

def edit_task():
    edit_menu = """"Edit Menu:

1)Edit Task Name
2)Edit Task Time
3)Edit Task Category
4)EditTask Head Start
5)Back to Main Menu

Your Selection: """

    edit_input = input(edit_menu)
    if edit_input == "1":
        print("|-----ACTIVE TASKS-----|\n")
        show_tasks("upcoming")
        _id = int(input("Choose the task you want by ID: "))
        new_value = input("Enter new task name: ")
        database.edit_task(conn,"name", new_value, _id)
        print(f"Task name set to ({new_value}).\n")
    elif edit_input == "2":
        print("|-----ACTIVE TASKS-----|\n")
        show_tasks("upcoming")
        _id = int(input("Choose the task you want by ID: "))
        start_date = input('Enter new start date (dd-mm-YYYY): ')
        start_time = input('Enter new start time (HH-mm): ')
        new_start_value = get_timestamp(f"{start_date} {start_time}")
        finish_date = input('Enter new finish date (dd-mm-YYYY): ')
        finish_time = input('Enter new finish time (HH-mm): ')
        new_finish_value = get_timestamp(f"{finish_date} {finish_time}")
        current_timestamp = datetime.now().timestamp()
        if  current_timestamp < new_start_value < new_finish_value:
            database.edit_task(conn,"start", new_start_value, _id)
            database.edit_task(conn,"finish", new_finish_value, _id)
            print(f"Task time set to ({start_date}/{start_time}) and ({finish_date}/{finish_time}).\n")
        else:
            print("Invalid Input\n")
    elif edit_input == "3":
        print("|-----ACTIVE TASKS-----|\n")
        show_tasks("upcoming")
        _id = int(input("Choose the task you want by ID: "))
        cats = database.get_all_categories(conn)
        print('|-----ALL CATEGORIES-----|\n')
        for cat in cats:
            print(f"{cat[0]}: {cat[1]}\n")
        new_value = input("Enter new category ID: ")
        database.edit_task(conn,"category", new_value, _id)
        print(f"Category title set to ({new_value}).\n")
    elif edit_input == "4":
        print("|-----ACTIVE TASKS-----|\n")
        show_tasks("upcoming")
        _id = int(input("Choose the task you want by ID: "))
        new_value = input("Enter new head start in minutes: ")
        database.edit_task(conn,"headstart", new_value, _id)
        print(f"Task head start set to ({new_value}).\n")
    elif edit_input == "5":
        return
    else:
        print("Invalid Input")

def insert_category():
    title = input("Enter category title: ")
    description = input("Enter category description or leave blank: ")
    if not description:
        description = None
    database.add_category(conn,title,description)

def show_categories():
    print("|-----ALL CATEGORIES-----|\n")
    cats = database.get_all_categories(conn)
    for cat in cats:
        print(f"{cat[0]}: {cat[1]}  [description: {cat[2]}]\n")

def delete_category():
    print("|-----ACTIVE CATEGORIES-----|\n")
    cats = database.get_all_categories(conn)
    for cat in cats:
        print(f"{cat[0]}: {cat[1]}  [description: {cat[2]}]\n")
    _id = input("Choose the category you want to delete by ID: ")
    check = input("Are you 'SURE' you want to delete this category? (Y/n): ")
    if check.lower() == "y" or not check:
        database.delete_category(conn, _id)
        print(f"Category {_id} deleted.\n")
    elif check.lower() == "n":
        print('Deleting canceled\n')
    else:
        print('Invalid Input\n')


def report_now():
    update_status()
    current_task = database.get_tasks_for_report(conn)
    #  columns returned: task.id, task.name, task.start_timestamp, task.finish_timestamp, task.headstart, task.status
    current_timestamp = float(datetime.now().timestamp())
    if current_task:  # if we have a task in progress or scheduled:
        headstart_timestamp = (float(current_task[2] - (int(current_task[4]) * 60)))  # calculate timestamp for the headstart.
        reminder = str((current_task[2] - current_timestamp) / 60).split(".")[0]  # get the reminder to current task's start in minutes
        formatted_start_time = format_timestamp(current_task[2]).split(" ")[1]  # het the time part of the start_timestamp.
        headstart_reminder = str((headstart_timestamp - current_timestamp) / 60).split(".")[0]
        next_task_start = str((current_timestamp - current_task[2]) / 60).split(".")[0]
        next_task_finish = str((current_task[3] - current_timestamp) / 60).split(".")[0]

        if current_task[2] > current_timestamp:  # the task's start is in the future still
            if headstart_timestamp <= current_timestamp < current_task[2]:  # if we are in the period between headstart and real start
                print(f"Head start already started. Begin planning your task: ({current_task[1]}, {formatted_start_time}), starts in: ~{reminder} min).\n")
            else:  # runs only when the head start hasn't begun yet.
                print(f"Focus for now. Timer set to notify you for task: ({current_task[1]}, {formatted_start_time}), planning starts in (~{headstart_reminder} min).\n")
                timer = start_task_timer(current_task[1], (headstart_timestamp - current_timestamp))
                print(timer)

        else:  # the task's start is in the past
            print(f"task:({current_task[1]}) is In Progress. started: (~{next_task_start} min) ago. finishes in (~{next_task_finish} min).\n")
    else:  # No In-progress or scheduled tasks.
        print("No tasks remaining. do what you want.\n")




# End of functions!





while (user_input := input(menu)) != "10":
    if user_input == "1":
        insert_new_task()
    elif user_input == "2":
        view_all_tasks()
    elif user_input == "3":
        view_upcoming_tasks()
    elif user_input == "4":
        delete_task()
    elif user_input == "5":
        edit_task()
    elif user_input == "6":
        insert_category()
    elif user_input == "7":
        show_categories()
    elif user_input == "8":
        delete_category()
    elif user_input == "9":
        report_now()
    else:
        print("Invalid Input")