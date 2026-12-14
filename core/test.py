from core.connection import create_connection
from core import database
with create_connection() as conn:
    database.create_tables(conn)

from models.task import Task
from core.models.user import User
from core.models.chronon import Chron,ChronObject

# tasks = Task.objects.filter(search="odi").order_by("start_timestamp", "DESC").all()
#
# for task in tasks:
#     print(task.id, task.name, task.status, task.is_deleted, task.start_timestamp)
#     print("\n")

task = Task.objects.filter(is_deleted = 0).order_by("start_timestamp").last()
print(task.id, task.name, task.description, task.category_id, task.start_timestamp, task.finish_timestamp, task.head_start,task.is_deleted, task.status)
# task1 = Task(name="Class", description="Ferry", category_id=2, start_timestamp=1706885220.0,
#              finish_timestamp=1706885300, head_start=0, status="Scheduled")
# print("Trying initial saving...")
# task1.save()
# print(task1.id, task1.name, task1.status)
# print("\n")
#
# task1.delete()
# print(task1.id)
#
# # print("Trying saving without change...")
# task1.save()
# print(task1.id)
# print("\n")

# print("Marking complete...")
# task1.mark_complete()
# print(task1.id, task1.name, task1.status)
# print("\n")
#
# print("last undeleted task...")
# task = Task.objects.filter(is_deleted = 0).order_by("start_timestamp").last()
# print(task.id, task.name, task.description, task.category_id, task.start_timestamp,
#       task.finish_timestamp, task.head_start,task.is_deleted, task.status)
# print("\n")
# print("Soft deleting...")
# task1.delete_soft()
# print(task1.id, task1.name, task1.status, task1.is_deleted)
# print("\n")
#
# print("last undeleted task after delete...")
# task = Task.objects.filter(is_deleted = 0).order_by("start_timestamp").last()
# print(task.id, task.name, task.description, task.category_id, task.start_timestamp,
#       task.finish_timestamp, task.head_start,task.is_deleted, task.status)
# print("\n")
#
# print("\n")
# print("Restoring...")
# task1.restore()
# print(task1.id, task1.name, task1.status, task1.is_deleted)
# print("\n")
#
# print("last undeleted task after restore...")
# task = Task.objects.filter(is_deleted = 0).order_by("start_timestamp").last()
# print(task.id, task.name, task.description, task.category_id, task.start_timestamp,
#       task.finish_timestamp, task.head_start,task.is_deleted, task.status)
# print("\n")
#
# task2 = Task.from_id(24)
# print(task2.id, task2.name, task2.status, task2.is_deleted)


# User.init_user()
# print(User.tz)
# User.tz = "Asia/Tehran"
# User.update_timezone()
# print(User.tz)
# print(User.get_user_time_zone())
# print(User.tz)

# print(User.tz)
# print(User.get_user_time_zone())
# User.update_timezone()
# print(User.tz)

User.tz = "Asia/Tokyo"
User.init_user()
# a = Chron.at(year=2026, month=12, day=13).to_epoch()
# print(a)
# c= Chron.tomorrow()
# print(c)
# d= Chron.range(Chron.get_datetime(year=2026,month=12,day=13), "2026-12-14")
# print(d)

print(User.tz)
e= ChronObject(Chron.now()).parse()
print(f"today is {e.year}-{e.month}-{e.day}. at exactly {e.hour}:{e.minute}:{e.second} ({e.tz})")
f= ChronObject(Chron.now()).parse()
print(f.format(humanify=True, civilian=True, seconds=False,file_safe=True, zone=True))
