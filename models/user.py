from tzlocal import get_localzone_name

from connection import create_connection
import database

class User:
    init_tz:str|None = None
    tz:str = get_localzone_name()
    reminder_status:int|None = None
    resume_on_startup:int|None = None

    @classmethod
    def init_user(cls) -> str|None:
        with create_connection() as conn:
            if cls.tz is None:
                cls.tz = "UTC"
            default_user = database.add_user(conn, cls.tz, cls.reminder_status, cls.resume_on_startup)
            if default_user is not None:
                cls.init_tz = cls.tz
                return "user initiated"
            return None

    @classmethod
    def update_timezone(cls) -> str|None:
        with create_connection() as conn:
            if cls.init_tz != cls.tz:
                updated = database.update_user_timezone(conn, cls.tz)
                if updated:
                    cls.tz = updated
                    cls.init_tz = updated
                    return "user timezone updated"
            return None