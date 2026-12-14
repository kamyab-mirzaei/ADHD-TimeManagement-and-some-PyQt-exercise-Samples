from core.connection import create_connection
import core.database as database

class Category:
    """Domain model representing a task category stored in SQLite."""
    def __init__(self, title: str, description: str|None , _id: int|None = None):
        """Initialize a Category instance.

            Args:
                title: Category name.
                description: Category details.
                _id: Existing database primary key, or None for an unsaved category.
        """
        self._id = _id
        self._title = title
        self._description = description


    def save(self) -> int|None:
        """Insert a new category or update an existing one in the database.

            Sets `self._id` when a new record is inserted.

            Returns:
                int | None: The category ID on success, or None if no row was affected.
        """
        with create_connection() as connection:
            if self._id is None:
                # the database func returns an id if insert is successful otherwise none or error message
                new_cat = database.add_category(connection, self._title, self._description)
                if new_cat:
                    self._id = new_cat
                    return new_cat
                return None
            else:
                result = database.update_category(connection, self._id, self.title, self.description)
                if result:
                    return result
                return None

    def is_saved(self)-> bool:
        """Return True if this category has a database ID."""
        if self._id is not None:
            return True
        else:
            return False

    def delete(self) -> bool:
        """Delete this category from the database and clear `self._id` if removed.

        Returns:
            bool: True if a row was deleted, False otherwise.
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
        """Category database primary key, or None if unsaved."""
        return self._id

    @property
    def title(self) -> str:
        """Category name."""
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        """Update the in-memory category name."""
        self._title = value

    @property
    def description(self) -> str|None:
        """Category details."""
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        """Update the in-memory category details."""
        self._description = value

    @classmethod
    def all(cls)-> list["Category"]:
        """Load all categories from the database.

        Returns:
            list[Category]: All stored categories, or an empty list if none exist.
        """
        with create_connection() as connection:
            categories = database.get_all_categories(connection)
            if categories:
                return [cls(category[1], category[2], category[0]) for category in categories]
            else:
                return []

    @classmethod
    def from_id(cls, _id: int)-> "Category|None":
        """Load a category by its database ID, or return None if not found."""
        with create_connection() as connection:
            category = database.get_category_by_id(connection, _id)
            if category is not None:
                return cls(category[1], category[2], category[0])
            return None

    @classmethod
    def from_title(cls, title: str)-> "Category|None":
        """Load a category by its database title, or return None if not found."""
        with create_connection() as connection:
            category = database.get_category_by_title(connection, title)
            if category is not None:
                return cls(category[1], category[2], category[0])
            return None

    def __repr__(self) -> str:
        return f"<An instance from {self.__class__.__name__} class ({self.title!r}, {self.description!r}, {self._id!r})>"



