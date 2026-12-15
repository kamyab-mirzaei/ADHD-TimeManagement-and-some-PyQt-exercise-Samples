# User & Timezones

`user.py` provides the `User` class for managing user configuration—primarily the active IANA timezone—and syncing it with the `user` table in SQLite.

## How Timezone Resolution Works

`User` operates at the **class level** rather than per-instance objects:

1. `User.init_user()` checks `User.tz`. If it is `None`, it looks up the stored timezone in SQLite (`database.get_timezone`), falls back to the system timezone via `tzlocal.get_localzone_name()`, and finally defaults to `"UTC"`.
2. It validates the timezone string using `zoneinfo.ZoneInfo(User.tz)`.
3. It inserts the default user row (`id = 1`) if not already present via `database.add_user(...)`, sets `User.init_tz = User.tz`, and returns `"user initiated"` (or `None`).

## Changing & Persisting the Timezone

```python
from models.user import User

User.init_user()
User.tz = "Asia/Tokyo"       # Changes in-memory attribute only
User.update_timezone()       # Validates with ZoneInfo and saves to SQLite
```

- `User.update_timezone()` returns `"user timezone updated"` when `User.init_tz != User.tz` and the database update succeeds; otherwise it returns `None`.
- If `ZoneInfo(User.tz)` fails, `User.update_timezone()` restores `User.tz` from `_get_user_time_zone()`, appends the error to `Logs/USER_SETTINGS_ERRORS.log`, and re-raises the exception.
- When updated successfully, `User.zone_changed` is set to `True` so `Chron` knows to refresh its cached `ZoneInfo`.
