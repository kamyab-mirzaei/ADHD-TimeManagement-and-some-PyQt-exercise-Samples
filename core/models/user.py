from tzlocal import get_localzone_name
from zoneinfo import ZoneInfo
from datetime import datetime
from pathlib import Path

from connection import create_connection
import database

LOGS_ROOT = Path(__file__).resolve().parent.parent / "Logs"
LOGS_ROOT.mkdir(parents=True, exist_ok=True)
LOGS_PATH = LOGS_ROOT / "USER_SETTINGS_ERRORS.log"

class User:
    """Class-level configuration holder and DB helper for user settings.

        Manages user preferences (primarily timezone) via class attributes and
        class methods rather than instantiating per-user objects.

        Attributes
        ----------
        init_tz : str or None
            Last initialized or persisted timezone name.
        tz : str or None
            Active timezone name (e.g., ``"UTC"`` or ``"Asia/Tokyo"``).
        reminder_status : int or None
            Reminder setting passed when initializing the user record.
        resume_on_startup : int or None
            Startup resume setting passed when initializing the user record.
        zone_changed : bool
            Set to ``True`` after :meth:`update_timezone` succeeds so
            timezone-aware consumers like :class:`Chron` know to refresh.

        Notes
        -----
        Setting ``User.tz = "Asia/Tokyo"`` only updates the attribute in memory;
        call :meth:`update_timezone` afterward to validate with ``ZoneInfo`` and
        persist to SQLite.
        """
    init_tz:str|None = None
    tz:str|None = None
    reminder_status:int|None = None
    resume_on_startup:int|None = None
    zone_changed:bool = False

    @classmethod
    def init_user(cls) -> str|None:
        """Initialize ``cls.tz``, validate it with ``ZoneInfo``, and insert user row.

                When ``cls.tz`` is ``None``, resolves the timezone from:
                1. Stored database timezone via :meth:`_get_user_time_zone`.
                2. OS local timezone via ``get_localzone_name()``.
                3. Fallback ``"UTC"``.

                Returns
                -------
                str or None
                    Returns ``"user initiated"`` if ``database.add_user`` returns
                    non-``None``, otherwise ``None``.

                Raises
                ------
                Exception
                    Logs errors to ``Logs/USER_SETTINGS_ERRORS.log`` and re-raises if
                    ``ZoneInfo(cls.tz)`` fails.
                """
        with create_connection() as conn:
            if cls.tz is None:
                user_tz = cls._get_user_time_zone()
                if user_tz is not None:
                    cls.tz = user_tz
                else:
                    local_tz = get_localzone_name()
                    if local_tz:
                        cls.tz = local_tz
                    else:
                        cls.tz = "UTC"
            try:
                ZoneInfo(cls.tz)
            except Exception as e:
                with open(LOGS_PATH, "a") as log_file:
                    log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H:%M:%S')}: {str(e)}\n")
                raise
            default_user = database.add_user(conn, cls.tz, cls.reminder_status, cls.resume_on_startup)
            if default_user is not None:
                cls.init_tz = cls.tz
                cls.zone_changed = False
                return "user initiated"
            return None

    @classmethod
    def update_timezone(cls) -> str|None:
        """Persist ``cls.tz`` to SQLite if ``cls.init_tz != cls.tz``.

                Validates ``cls.tz`` with ``ZoneInfo`` before writing to the database.
                If validation fails, resets ``cls.tz`` from :meth:`_get_user_time_zone`,
                logs the error to ``Logs/USER_SETTINGS_ERRORS.log``, and re-raises.

                Returns
                -------
                str or None
                    Returns ``"user timezone updated"`` when ``cls.init_tz != cls.tz``
                    and the database update succeeds; otherwise returns ``None``.

                Raises
                ------
                Exception
                    Re-raises any exception from ``ZoneInfo`` after logging it.
                """
        if cls.init_tz != cls.tz:
            try:
                ZoneInfo(cls.tz)
            except Exception as e:
                cls.tz = cls._get_user_time_zone()
                with open(LOGS_PATH, "a") as log_file:
                    log_file.write(f"{datetime.now().strftime('%d-%m-%Y %H:%M:%S')}: {str(e)}\n")
                raise
            with create_connection() as conn:
                updated = database.update_user_timezone(conn, cls.tz)
                if updated:
                    cls.tz = updated
                    cls.init_tz = updated
                    cls.zone_changed = True
                    return "user timezone updated"
        return None

    @classmethod
    def _get_user_time_zone(cls)-> str|None:
        """Fetch the saved user timezone from SQLite.

                Returns
                -------
                str or None
                    Saved timezone string if found, otherwise ``None``.
                """
        with create_connection() as conn:
            user_time_zone = database.get_timezone(conn)
            if user_time_zone:
                return user_time_zone
            return None