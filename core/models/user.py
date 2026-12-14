from tzlocal import get_localzone_name
from zoneinfo import ZoneInfo
from datetime import datetime
from pathlib import Path

from core.connection import create_connection
import core.database as database

LOGS_ROOT = Path(__file__).resolve().parent.parent / "Logs"
LOGS_ROOT.mkdir(parents=True, exist_ok=True)
LOGS_PATH = LOGS_ROOT / "USER_SETTINGS_ERRORS.log"

class User:
    init_tz:str|None = None
    tz:str|None = None
    reminder_status:int|None = None
    resume_on_startup:int|None = None
    zone_changed = False

    @classmethod
    def init_user(cls) -> str|None:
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
    def _get_user_time_zone(cls):
        with create_connection() as conn:
            user_time_zone = database.get_timezone(conn)
            if user_time_zone:
                return user_time_zone
            return None