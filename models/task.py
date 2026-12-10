from connection import create_connection
import database

class ObjectsDescriptor:
    def __get__(self, instance: object, owner: type[Task] | None) -> TaskQuery:
        if instance is not None:
            raise AttributeError("'objects' can only be accessed on the class, not an instance.")
        if owner is None or not isinstance(owner, type):
            raise TypeError("Expected a class as the descriptor owner.")
        return TaskQuery(owner)

class Task:
    objects = ObjectsDescriptor()
    def __init__(self, _id: int|None, name: str, description: str|None, category_id: int,
                 start_timestamp: float,finish_timestamp: float, head_start: int, status: str, is_deleted: bool):
        self._id = _id
        self._name = name
        self._description = description
        self._category_id = category_id
        self._start_timestamp = start_timestamp
        self._finish_timestamp = finish_timestamp
        self._head_start = head_start
        self._status = status
        self._is_deleted = is_deleted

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
    def is_deleted(self) -> bool:
        return self._is_deleted

    @is_deleted.setter
    def is_deleted(self, value: bool) -> None:
        self._is_deleted = value





class TaskQuery:
    def __init__(self, model):
        self.model = model
        self._object_starter = ("SELECT task.id, task.name, task.description, task.category_id, "
                             "task.start_timestamp, task.finish_timestamp, task.headstart, task.status, task.is_deleted FROM task")
        self._all_query = None
        self._is_deleted = None
        self._status = None
        self._category_id = None
        self._where = []
        self._order_by =[]

    # query filter methods:
    def filter(self, is_deleted: int|None = None, status: str|None = None, category: str|None = None):
        if is_deleted is not None and 0<=is_deleted<=1 :
            self._is_deleted = "task.is_deleted = " + str(is_deleted)
            self._where.append(self._is_deleted)
        if status:
            self._status = "task.status = " + f"'{status.title()}'"
            self._where.append(self._status)
        if category:
            self._category_id = (f"task.category_id = (SELECT task_category.id "
                                f"From task_category WHERE task_category.title = '{category.title()}')")
            self._where.append(self._category_id)
        return self

    # order by block:
    def order_by(self, col: str, order: str = "ASC"):
        self._order_by.append((f"task.{col.lower()}", order.upper()))
        return self

    # exec methods:
    def _query_builder(self, method:str="all", limit:int|None = None):
        self._all_query = self._object_starter
        if self._where:
            self._all_query += " WHERE " + " AND ".join(self._where)

        if self._order_by:
            if method == "last":
                self._all_query += " ORDER BY " + ", ".join(f"{order[0]} {'DESC' if order[1] == 'ASC' else 'ASC'}"
                                                            for order in self._order_by)
            else:
                self._all_query += " ORDER BY " + ", ".join(f"{order[0]} {order[1]}" for order in self._order_by)

        if limit is not None:
            self._all_query += f" LIMIT {limit};"
        else:
            if method == "all":
                self._all_query += ";"
            else:
                self._all_query += " LIMIT 1;"

        return self._all_query


    @staticmethod
    def _run_query(set_query:str):
        with create_connection() as conn:
            tasks = database.fetch(conn, set_query)
        if tasks:
            return tasks
        else:
            return []

    def all(self, limit:int|None = None) -> list[Task]:
        query_all = self._query_builder(method="all", limit=limit)
        tasks = self._run_query(set_query=query_all)
        if tasks == []:
            return []
        return [Task(*task) for task in tasks]


    def first(self) -> "Task|None":
        query_first = self._query_builder(method="first")
        tasks = self._run_query(set_query=query_first)
        if tasks == []:
            return None
        return Task(*tasks[0])

    def last(self) -> "Task|None":
        query_last = self._query_builder(method="last")
        tasks = self._run_query(set_query=query_last)
        if tasks == []:
            return None
        return Task(*tasks[0])
