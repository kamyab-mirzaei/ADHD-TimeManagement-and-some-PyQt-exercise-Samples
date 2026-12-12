from connection import create_connection
import database

class TaskQueryDescriptor:
    def __get__(self, instance: object, owner: type[Task] | None) -> TaskQuery:
        if instance is not None:
            raise AttributeError("'objects' can only be accessed on the class, not an instance.")
        if owner is None or not isinstance(owner, type):
            raise TypeError("Expected a class as the descriptor owner.")
        return TaskQuery(owner)

class Task:
    objects = TaskQueryDescriptor()
    _ignored = {"_initial_state", "_id"}
    def __init__(self, name: str, description: str|None, category_id: int,
                 start_timestamp: float,finish_timestamp: float, head_start: int, status: str, is_deleted: int =0, _id: int|None=None):
        self._id = _id
        self._name = name
        self._description = description
        self._category_id = category_id
        self._start_timestamp = start_timestamp
        self._finish_timestamp = finish_timestamp
        self._head_start = head_start
        self._status = status
        self._is_deleted = is_deleted
        self._initial_state = {k: v for k, v in self.__dict__.items() if k not in self._ignored}

    def __setattr__(self, key: str, value: object) -> None:
        if key == "_id" and self.__dict__.get("_id") is not None:
            if value is not None:
                raise AttributeError("'_id' cannot be modified once set.")
        super().__setattr__(key, value)

    def save(self) -> str|None:
        if self._id is None:
            with create_connection() as conn:
                new_id = database.add_task(conn, self.name, self.description, self.category_id, self.start_timestamp,
                                            self.finish_timestamp, self.head_start, self.status, self.is_deleted)
                if new_id is not None:
                    self._id = new_id
                    self._initial_state = {k: v for k, v in self.__dict__.items() if k not in self._ignored}
                    return "inserted"
                return None
        if not self.is_changed():
            print("task is already saved.")
            return None
        with create_connection() as conn:
            updated_id = database.update_task(conn, self.name, self.description, self.category_id, self.start_timestamp,
                                    self.finish_timestamp, self.head_start, self.status, self.is_deleted,self._id)
            if updated_id:
                self._initial_state = {k: v for k, v in self.__dict__.items() if k not in self._ignored}
                return "updated"
            return None

    def delete(self):
        if self._id is not None:
            with create_connection() as conn:
                deleted_id = database.delete_task(conn, self._id)
                if deleted_id:
                    self._id = None
                    return "deleted"
                return None
        return "can't delete unsaved task"


    def is_saved(self):
        if self.id is None:
            return False
        return True

    def is_changed(self):
        current = {k: v for k, v in self.__dict__.items() if k not in self._ignored}
        return current != self._initial_state

    def mark_complete(self):
        if self.status != "Complete":
            self.status = "Complete"
        self.save()

    def mark_in_progress(self):
        if self.status != "In Progress":
            self.status = "In Progress"
        self.save()

    def delete_soft(self):
        if self.is_deleted != 1:
            self.is_deleted = 1
        self.save()

    def restore(self):
        if self.is_deleted != 0:
            self.is_deleted = 0
        self.save()


    @property
    def id(self) -> int|None:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def description(self) -> str|None:
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = value

    @property
    def category_id(self) -> int:
        return self._category_id

    @category_id.setter
    def category_id(self, value: int) -> None:
        self._category_id = value

    @property
    def start_timestamp(self) -> float:
        return self._start_timestamp

    @start_timestamp.setter
    def start_timestamp(self, value: float) -> None:
        self._start_timestamp = value

    @property
    def finish_timestamp(self) -> float:
        return self._finish_timestamp

    @finish_timestamp.setter
    def finish_timestamp(self, value: float) -> None:
        self._finish_timestamp = value

    @property
    def head_start(self) -> float:
        return self._head_start

    @head_start.setter
    def head_start(self, value: float) -> None:
        self._head_start = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = value

    @property
    def is_deleted(self) -> int:
        return self._is_deleted

    @is_deleted.setter
    def is_deleted(self, value: int) -> None:
        self._is_deleted = value

    @classmethod
    def from_id(cls, _id):
        query = f"{cls.objects._query_starter} WHERE id = ?;"
        result =  cls.objects._run_query(set_query=query,params=[_id])
        if result == []:
            return None
        return cls(*result[0])

class TaskQuery:
    def __init__(self, model):
        self.model = model
        self._query_starter = ("SELECT task.name, task.description, task.category_id, "
                             "task.start_timestamp, task.finish_timestamp, task.headstart, task.status, task.is_deleted, task.id FROM task")
        self._all_query = None
        self._params = []
        self._name = None
        self._search = None
        self._is_deleted = None
        self._status = None
        self._category_id = None
        self._where = []
        self._order_by =[]

    # query filter methods:
    def filter(self,name:str|None=None,search:str|None=None , is_deleted: int|None = None, status: str|None = None, category: str|None = None):
        if name:
            self._name = "task.name = ?"
            self._where.append(self._name)
            self._params.append(str(name).strip())
        if search:
            self._search = "task.name LIKE ?"
            self._where.append(self._search)
            self._params.append(f"%{str(search)}%")
        if is_deleted is not None and 0<=is_deleted<=1 :
            self._is_deleted = "task.is_deleted = ?"
            self._where.append(self._is_deleted)
            self._params.append(str(is_deleted))
        if status:
            self._status = "task.status = ?"
            self._where.append(self._status)
            self._params.append(status)
        if category:
            self._category_id = (f"task.category_id = (SELECT task_category.id "
                                f"From task_category WHERE task_category.title = ?)")
            self._where.append(self._category_id)
            self._params.append(category)
        return self

    def order_by(self, col: str, order: str = "ASC"):
        allowed_cols = ["id", "name", "description", "category_id", "start_timestamp","finish_timestamp", "headstart", "status", "is_deleted"]
        if col.lower() not in allowed_cols:
            raise ValueError("Column chosen for order_by is not allowed")
        if order.lower() not in ("asc", "desc"):
            raise ValueError("Order must be either 'asc' or 'desc'")
        if order.upper() == "ASC":
            self._order_by.append(f"{col.lower()} ASC")
        elif order.upper() == "DESC":
            self._order_by.append(f"{col.lower()} DESC")
        return self

    # exec methods:
    def _query_builder(self, method:str="all", limit:int|None = None):
        self._all_query = self._query_starter
        if self._where:
            self._all_query += " WHERE " + " AND ".join(self._where)

        if self._order_by:
            if method == "last":
                new_order_by = [f"{item[:-3]}DESC" if item.endswith(" ASC") else f"{item[:-4]}ASC"
                                   if item.endswith(" DESC") else item for item in self._order_by]
                self._all_query += " ORDER BY " + ", ".join(new_order_by)
            else:
                self._all_query += " ORDER BY " + ", ".join(self._order_by)

        if limit is not None:
            if isinstance(limit, int) and limit > 0:
                self._all_query += f" LIMIT {limit};"
            else:
                raise ValueError("Limit must be an positive integer or None")
        else:
            if method == "all":
                self._all_query += ";"
            else:
                self._all_query += " LIMIT 1;"

        return self._all_query

    @staticmethod
    def _run_query(set_query:str, params):
        with create_connection() as conn:
            # print(set_query)
            tasks = database.fetch(conn, set_query, params)
        if tasks:
            return tasks
        else:
            return []

    def all(self, limit:int|None = None) -> list[Task]:
        query_all = self._query_builder(method="all", limit=limit)
        tasks = self._run_query(set_query=query_all, params=self._params)
        if tasks == []:
            return []
        return [Task(*task) for task in tasks]


    def first(self) -> "Task|None":
        query_first = self._query_builder(method="first")
        tasks = self._run_query(set_query=query_first, params=self._params)
        if tasks == []:
            return None
        return Task(*tasks[0])

    def last(self) -> "Task|None":
        query_last = self._query_builder(method="last")
        tasks = self._run_query(set_query=query_last, params=self._params)
        if tasks == []:
            return None
        return Task(*tasks[0])