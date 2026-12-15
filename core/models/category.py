from core.connection import create_connection
from core import database

class Category:
    """Domain model representing a task category stored in SQLite.

        Parameters
        ----------
        title : str
            Category display name.
        description : str or None
            Optional notes or description for the category.
        _id : int or None, optional
            Database primary key ID. Leave as ``None`` for a new in-memory
            category that has not yet been inserted into SQLite.

        Attributes
        ----------
        id : int or None
            Read-only view of the database primary key (``None`` if unsaved).
        title : str
            Category name in memory (call :meth:`save` to persist changes).
        description : str or None
            Category description in memory (call :meth:`save` to persist changes).

        Notes
        -----
        - Modifying ``title`` or ``description`` only updates the Python object in
          memory until :meth:`save` is called.
        - :meth:`all` always returns a ``list[Category]`` (``[]`` when empty),
          whereas :meth:`from_id` and :meth:`from_title` return a single
          ``Category`` or ``None``.
        """
    def __init__(self, title: str, description: str|None , _id: int|None = None):
        """Initialize a ``Category`` instance in memory."""
        self._id = _id
        self._title = title
        self._description = description


    def save(self) -> int|None:
        """Insert a new category or update an existing one in SQLite.

                If ``self._id`` is ``None``, inserts a new row and sets ``self._id``
                when a non-``None`` ID is returned. If ``self._id`` is already set,
                updates the existing row using current ``title`` and ``description``.

                Returns
                -------
                int or None
                    The inserted or updated category ID on success, or ``None`` if the
                    database operation did not return a truthy/non-``None`` ID.
                """
        with create_connection() as connection:
            if self._id is None:
                # the database func returns an id if insert is successful otherwise none or error message
                new_cat = database.add_category(connection, self._title, self._description)
                if new_cat is not None:
                    self._id = new_cat
                    return new_cat
                return None
            else:
                result = database.update_category(connection, self._id, self.title, self.description)
                if result:
                    return result
                return None

    def is_saved(self)-> bool:
        """Report whether this category has been assigned a database ID.

                Returns
                -------
                bool
                    ``True`` if ``self._id is not None``, ``False`` otherwise.
                """
        if self._id is not None:
            return True
        return False

    def delete(self) -> bool:
        """Delete this category from SQLite and clear ``self._id`` on success.

                Returns
                -------
                bool
                    ``True`` if the row was deleted from SQLite and ``self._id`` was
                    reset to ``None``; ``False`` if unsaved or not deleted.

                Notes
                -----
                Performs a hard delete from ``task_category`` (unlike soft-deleting a
                task). If the SQLite trigger is active and the category title is not
                ``'Uncategorized'``, tasks in this category are reassigned to
                ``'Uncategorized'`` before deletion.
                """
        if self._id is not None:
            with create_connection() as connection:
                deleted = database.delete_category(connection, self._id)
                if deleted is True:
                    self._id = None
                    return True
        return False

    @property
    def id(self) -> int|None:
        """int or None: Category primary key ID, or ``None`` if unsaved."""
        return self._id

    @property
    def title(self) -> str:
        """str: Category name."""
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        self._title = value

    @property
    def description(self) -> str|None:
        """str or None: Category description."""
        return self._description

    @description.setter
    def description(self, value: str|None) -> None:
        self._description = value

    @classmethod
    def all(cls)-> list["Category"]:
        """Load all categories from SQLite.

            Returns
                -------
                list of Category
                Always returns a ``list`` of ``Category`` instances—an empty
                list ``[]`` if no rows exist.
                """
        with create_connection() as connection:
            categories = database.get_all_categories(connection)
            if categories:
                return [cls(category[1], category[2], category[0]) for category in categories]
            else:
                return []

    @classmethod
    def from_id(cls, _id: int)-> "Category|None":
        """Load a single category by primary key ID.

        Parameters
            ----------
            _id : int
            Category primary key ID.

        Returns
            -------
            Category or None
            Matching ``Category`` instance, or ``None`` if not found.
        """
        with create_connection() as connection:
            category = database.get_category_by_id(connection, _id)
            if category is not None:
                return cls(category[1], category[2], category[0])
            return None

    @classmethod
    def from_title(cls, title: str)-> "Category|None":
        """Load a single category by exact title.

        Parameters
            ----------
            title : str
            Exact category title.

        Returns
            -------
            Category or None
            Matching ``Category`` instance, or ``None`` if not found.
        """
        with create_connection() as connection:
            category = database.get_category_by_title(connection, title)
            if category is not None:
                return cls(category[1], category[2], category[0])
            return None

    def __repr__(self) -> str:
        return f"<An instance from {self.__class__.__name__} class ({self.title!r}, {self.description!r}, {self._id!r})>"
