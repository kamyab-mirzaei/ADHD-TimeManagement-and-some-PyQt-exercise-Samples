from __future__ import annotations
from core.connection import create_connection
from core import database

class TaskQueryDescriptor:
    """Descriptor exposing a fresh :class:`TaskQuery` on ``Task.objects``.

        Allows ``Task.objects.filter(...)`` at the class level and blocks
        access on individual ``Task`` instances.

        Raises
        ------
        AttributeError
            If accessed on an instance rather than the ``Task`` class.
        TypeError
            If the descriptor owner is not a class.
        """
    def __get__(self, instance: object, owner: type[Task] | None) -> TaskQuery:
        """Return a new :class:`TaskQuery` when accessed on ``Task``."""
        if instance is not None:
            raise AttributeError("'objects' can only be accessed on the class, not an instance.")
        if owner is None or not isinstance(owner, type):
            raise TypeError("Expected a class as the descriptor owner.")
        return TaskQuery()

class Task:
    """Domain model representing a scheduled task in SQLite with dirty tracking.

        Parameters
        ----------
        name : str
            Task title.
        description : str or None
            Optional task description.
        category_id : int
            Foreign key ID referencing ``task_category.id``.
        start_timestamp : float
            Start time as a POSIX timestamp.
        finish_timestamp : float
            End time as a POSIX timestamp.
        head_start : int
            Lead/head-start integer value.
        status : str
            Task status label (e.g., ``"Scheduled"``, ``"In Progress"``,
            ``"Complete"``).
        is_deleted : int, optional
            Soft-delete flag: ``0`` for active, ``1`` for soft-deleted
            (default ``0``).
        _id : int or None, optional
            Database primary key ID. Leave as ``None`` for a new unsaved task.

        Attributes
        ----------
        objects : TaskQuery
            Query builder entry point on the class (e.g., ``Task.objects.filter(...)``).
        id : int or None
            Database primary key ID, or ``None`` if unsaved.

        Notes
        -----
        Novice gotcha — In-memory edits vs. SQLite persistence & return values:
        - Assigning properties (like ``task.status = "Complete"`` or
          ``task.is_deleted = 1``) only updates the Python object in memory; nothing
          is written to SQLite until :meth:`save` is called.
        - :meth:`save` returns a status string (``"inserted"`` or ``"updated"``)
          or ``None``—**not** a ``bool`` or a ``Task`` instance.
        - :meth:`mark_complete`, :meth:`mark_in_progress`, :meth:`delete_soft`, and
          :meth:`restore` mutate their target field and immediately call
          :meth:`save()`, returning ``"inserted"``, ``"updated"``, or ``None``.
        - :meth:`delete_soft` sets ``is_deleted = 1`` and saves; it does **not**
          delete the row from the database table.
        - :meth:`is_changed` compares current attributes (excluding ``_id`` and
          ``_initial_state``) against the snapshot taken at ``__init__`` or the
          last successful :meth:`save`.
        """
    objects = TaskQueryDescriptor()
    _ignored = {"_initial_state", "_id"}
    def __init__(self, name: str, description: str|None, category_id: int,
                 start_timestamp: float,finish_timestamp: float, head_start: int, status: str, is_deleted: int =0, _id: int|None=None):
        """Initialize a ``Task`` instance and snapshot its initial state."""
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
        """Prevent overwriting an already-set ``_id`` with a non-``None`` value.

                Parameters
                ----------
                key : str
                    Attribute name being assigned.
                value : object
                    Value being assigned to ``key``.

                Raises
                ------
                AttributeError
                    If ``_id`` is already set to a non-``None`` value and ``value`` is
                    not ``None``.
                """
        if key == "_id" and self.__dict__.get("_id") is not None:
            if value is not None:
                raise AttributeError("'_id' cannot be modified once set.")
        super().__setattr__(key, value)

    def save(self) -> str|None:
        """Insert a new task or update an existing one if changes exist.

        Returns
        -------
            str or None
                - ``"inserted"`` when a new row is added and ``self._id`` is set.
                - ``"updated"`` when an existing row had changes and was updated.
                - ``None`` when ``not self.is_changed()`` on an existing task, or
                    when the database operation does not return an ID (e.g., invalid
                    time range or overlapping schedule).
        """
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
            return None
        with create_connection() as conn:
            updated_id = database.update_task(conn, self.name, self.description, self.category_id, self.start_timestamp,
                                    self.finish_timestamp, self.head_start, self.status, self.is_deleted,self._id)
            if updated_id:
                self._initial_state = {k: v for k, v in self.__dict__.items() if k not in self._ignored}
                return "updated"
            return None

    # def delete(self) ->bool:
    #     if self._id is not None:
    #         with create_connection() as conn:
    #             deleted_id = database.delete_task(conn, self._id)
    #             if deleted_id:
    #                 self._id = None
    #                 return True
    #             return False
    #     return False


    def is_saved(self)->bool:
        """Report whether this task currently has a database ID.

                Returns
                -------
                bool
                    ``True`` if ``self.id is not None``, ``False`` otherwise.
                """
        if self.id is None:
            return False
        return True

    def is_changed(self)->bool:
        """Report whether tracked task fields differ from the saved snapshot.

                Returns
                -------
                bool
                    ``True`` if tracked attributes differ from ``self._initial_state``,
                    ``False`` otherwise.
                """
        current = {k: v for k, v in self.__dict__.items() if k not in self._ignored}
        return current != self._initial_state

    def mark_complete(self)->str|None:
        """Set ``status`` to ``"Complete"`` and immediately call :meth:`save`.

                Returns
                -------
                str or None
                    Return value of :meth:`save` (``"inserted"``, ``"updated"``, or
                    ``None``).
                """
        if self.status != "Complete":
            self.status = "Complete"
        return self.save()

    def mark_in_progress(self)->str|None:
        """Set ``status`` to ``"In Progress"`` and immediately call :meth:`save`.

                Returns
                -------
                str or None
                    Return value of :meth:`save` (``"inserted"``, ``"updated"``, or
                    ``None``).
                """
        if self.status != "In Progress":
            self.status = "In Progress"
        return self.save()

    def delete_soft(self)->str|None:
        """Mark the task soft-deleted (``is_deleted = 1``) and call :meth:`save`.

                Does **not** remove the row from SQLite.

                Returns
                -------
                str or None
                    Return value of :meth:`save` (``"inserted"``, ``"updated"``, or
                    ``None``).
                """
        if self.is_deleted != 1:
            self.is_deleted = 1
        return self.save()

    def restore(self)->str|None:
        """Unmark soft-deletion (``is_deleted = 0``) and call :meth:`save`.

                Returns
                -------
                str or None
                    Return value of :meth:`save` (``"inserted"``, ``"updated"``, or
                    ``None``).
                """
        if self.is_deleted != 0:
            self.is_deleted = 0
        return self.save()


    @property
    def id(self) -> int|None:
        """int or None: Task primary key ID, or ``None`` if unsaved."""
        return self._id

    @property
    def name(self) -> str:
        """str: Task name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def description(self) -> str|None:
        """str or None: Task description."""
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = value

    @property
    def category_id(self) -> int:
        """int: Associated category ID."""
        return self._category_id

    @category_id.setter
    def category_id(self, value: int) -> None:
        self._category_id = value

    @property
    def start_timestamp(self) -> float:
        """float: Task start POSIX timestamp."""
        return self._start_timestamp

    @start_timestamp.setter
    def start_timestamp(self, value: float) -> None:
        self._start_timestamp = value

    @property
    def finish_timestamp(self) -> float:
        """float: Task end POSIX timestamp."""
        return self._finish_timestamp

    @finish_timestamp.setter
    def finish_timestamp(self, value: float) -> None:
        self._finish_timestamp = value

    @property
    def head_start(self) -> int:
        """int: Task head-start value."""
        return self._head_start

    @head_start.setter
    def head_start(self, value: int) -> None:
        self._head_start = value

    @property
    def status(self) -> str:
        """str: Task status label."""
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = value

    @property
    def is_deleted(self) -> int:
        """int: Soft-delete flag (``0`` active, ``1`` deleted)."""
        return self._is_deleted

    @is_deleted.setter
    def is_deleted(self, value: int) -> None:
        self._is_deleted = value

    @classmethod
    def from_id(cls, _id:int) -> "Task|None":
        """Load a single ``Task`` by its primary key ID.

        Parameters
        ----------
            _id : int
                Primary key ID of the task.

        Returns
        -------
            Task or None
                A ``Task`` instance if found, or ``None`` if no row matches ``_id``.
        """
        query = f"{cls.objects._query_starter} WHERE id = ?;"
        result =  cls.objects._run_query(set_query=query,params=[_id])
        if result == []:
            return None
        return cls(*result[0])

class TaskQuery:
    """Chainable query builder for filtering, ordering, and reading ``Task`` rows.

        Accessed via ``Task.objects``. :meth:`filter` and :meth:`order_by` append
        conditions/clauses and return ``self``; :meth:`all`, :meth:`first`, and
        :meth:`last` execute the query against SQLite.

        Notes
        -----
        Novice gotcha — Return types & query execution:
        - :meth:`filter` and :meth:`order_by` return ``TaskQuery`` (``self``) and
          do **not** run SQL until a terminal method is called.
        - :meth:`all` **always returns a ``list[Task]``** (an empty list ``[]`` when
          nothing matches—never ``None``).
        - :meth:`first` and :meth:`last` **return a single ``Task`` or ``None``**
          (never a ``list``) when no matching row exists.
        - :meth:`last` reverses trailing ``ASC``/``DESC`` directions on
          ``ORDER BY`` items when building the SQL query so it can fetch the
          opposite end with ``LIMIT 1``.
    """
    def __init__(self):
        """Initialize a ``TaskQuery`` builder with default column selection."""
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
    def filter(self,name:str|None=None,search:str|None=None , is_deleted: int|None = None, status: str|None = None, category: str|None = None) -> "TaskQuery":
        """Append ``WHERE`` filter conditions to this query (does not execute SQL).

                Parameters
                ----------
                name : str or None, optional
                    Exact task title filter (trimmed with ``.strip()``).
                search : str or None, optional
                    Substring search against ``task.name`` via SQL ``LIKE %search%``.
                is_deleted : int or None, optional
                    Soft-delete flag filter; applied only when not ``None`` and
                    ``0 <= is_deleted <= 1``.
                status : str or None, optional
                    Exact ``task.status`` match.
                category : str or None, optional
                    Filters by matching ``task_category.title`` via a subquery on
                    ``task.category_id``.

                Returns
                -------
                TaskQuery
                    Returns ``self`` for method chaining.
                """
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
            self._params.append(is_deleted)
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

    def order_by(self, col: str, order: str = "ASC") -> "TaskQuery":
        """Append an ``ORDER BY`` column and sort direction (does not execute SQL).

                Parameters
                ----------
                col : str
                    Column name to sort by (case-insensitive). Allowed values:
                    ``"id"``, ``"name"``, ``"description"``, ``"category_id"``,
                    ``"start_timestamp"``, ``"finish_timestamp"``, ``"headstart"``,
                    ``"status"``, ``"is_deleted"``.
                order : str, optional
                    Sort direction, ``"ASC"`` or ``"DESC"`` (case-insensitive;
                    default ``"ASC"``).

                Returns
                -------
                TaskQuery
                    Returns ``self`` for method chaining.

                Raises
                ------
                ValueError
                    If ``col`` is not allowed or ``order`` is not ``"asc"``/``"desc"``.
                """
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
    def _query_builder(self, method:str="all", limit:int|None = None) ->str:
        """Build the SQL ``SELECT`` statement from current filters, order, and limit.

                Parameters
                ----------
                method : str, optional
                    Execution mode: ``"all"``, ``"first"``, or ``"last"``
                    (default ``"all"``). When ``method == "last"``, trailing ``ASC``
                    and ``DESC`` suffixes on ``self._order_by`` are swapped.
                limit : int or None, optional
                    Positive integer row limit. When ``None``, ``"all"`` omits ``LIMIT``
                    and non-``"all"`` modes append ``LIMIT 1``.

                Returns
                -------
                str
                    Final SQL query string ending with ``;``.

                Raises
                ------
                ValueError
                    If ``limit`` is provided and is not a positive ``int``.
                """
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
    def _run_query(set_query:str, params:list[object])-> list[tuple]:
        """Execute a built SQL query against SQLite and return raw row tuples.

                Parameters
                ----------
                set_query : str
                    SQL query string.
                params : list of object
                    Bound parameter values passed to :func:`database.fetch`.

                Returns
                -------
                list of tuple
                    Matching row tuples, or ``[]`` when none are found.
                """
        with create_connection() as conn:
            # print(set_query)
            tasks = database.fetch(conn, set_query, params)
        if tasks:
            return tasks
        else:
            return []

    def all(self, limit:int|None = None) -> list[Task]:
        """Execute the query and return all matching tasks as a list.

                Parameters
                ----------
                limit : int or None, optional
                    Optional maximum number of ``Task`` instances to return.

                Returns
                -------
                list of Task
                    List of ``Task`` objects (empty list ``[]`` if no rows match).
                """
        query_all = self._query_builder(method="all", limit=limit)
        tasks = self._run_query(set_query=query_all, params=self._params)
        if tasks == []:
            return []
        return [Task(*task) for task in tasks]


    def first(self) -> "Task|None":
        """Execute the query and return the first matching ``Task``.

                Returns
                -------
                Task or None
                    First matching ``Task`` instance, or ``None`` if no rows match.
                """
        query_first = self._query_builder(method="first")
        tasks = self._run_query(set_query=query_first, params=self._params)
        if tasks == []:
            return None
        return Task(*tasks[0])

    def last(self) -> "Task|None":
        """Execute the query and return the last matching ``Task`` (via flipped order).

                Returns
                -------
                Task or None
                    Matching ``Task`` instance at the inverted sort boundary, or
                    ``None`` if no rows match.
                """
        query_last = self._query_builder(method="last")
        tasks = self._run_query(set_query=query_last, params=self._params)
        if tasks == []:
            return None
        return Task(*tasks[0])