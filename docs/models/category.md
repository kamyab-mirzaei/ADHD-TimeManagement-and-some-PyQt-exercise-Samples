# Category

`category.py` defines the `Category` model for managing rows in the `task_category` table.

## Creating, Updating, and Deleting Categories

```python
from category import Category

# 1. Create and insert
work = Category(title="Work", description="Client & teaching tasks")
work.save()  # Sets work.id and returns the integer ID (or None)

# 2. Update existing
work.description = "Updated description"
work.save()  # Calls update_category and returns ID or None

# 3. Hard delete
deleted = work.delete()  # Returns True if deleted (and sets work.id = None), else False
```

## Lookup Methods & Return Types

- `Category.all()` -> **`list[Category]`** (returns `[]` when no categories exist).
- `Category.from_id(_id)` -> **`Category | None`**.
- `Category.from_title(title)` -> **`Category | None`**.
- `cat.is_saved()` -> **`bool`** (`True` if `cat.id is not None`).

!!! info "What Happens When You Delete a Category?"
    `Category.delete()` executes a **hard delete** on `task_category`. In `queries.py`, the `category_delete` trigger automatically reassigns tasks from a deleted category (other than `'Uncategorized'`) to `'Uncategorized'` before the category row is removed.
