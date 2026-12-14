import datetime
from zoneinfo import ZoneInfo

from models.user import User

class Chron:
    User.init_user()
    _tz = ZoneInfo(User.tz)
    _datetime: datetime.datetime|None = None

    @classmethod
    def _get_timezone(cls):
        if User.zone_changed:
            User.init_user()
            cls._tz = ZoneInfo(User.tz)
            User.zone_changed = False
            return cls._tz
        else:
            return cls._tz

    @classmethod
    def at(cls, year:int, month:int, day:int, hour:int=0, minute:int=0):
        cls._datetime = datetime.datetime(year=year, month=month, day=day, hour=hour, minute=minute, tzinfo=cls._get_timezone())
        return cls

    @classmethod
    def get_datetime(cls, year:int, month:int, day:int):
        cls._datetime = datetime.datetime(year=year, month=month, day=day, tzinfo=cls._get_timezone())
        return cls._datetime


    @classmethod
    def to_epoch(cls):
        return cls._datetime.timestamp()

    @classmethod
    def today(cls):
        today = datetime.datetime.now(tz=cls._get_timezone()).date()
        return datetime.datetime.combine(today, datetime.time.min, tzinfo=cls._get_timezone()).timestamp()

    @classmethod
    def tomorrow(cls):
        return (datetime.datetime.combine(datetime.datetime.now(tz=cls._get_timezone()).date(), datetime.time.min, tzinfo=cls._get_timezone()) + datetime.timedelta(days=1)).timestamp()

    @classmethod
    def now(cls):
        return datetime.datetime.now(tz=cls._get_timezone()).timestamp()


    @classmethod
    def range(cls, start:str|datetime.datetime, end:str|datetime.datetime):
        if isinstance(start, str):
            s = datetime.datetime.strptime(start, "%Y-%m-%d")
            rng_start = datetime.datetime.combine(s, datetime.time.min, tzinfo=cls._get_timezone()).timestamp()
        else:
            if start.tzinfo is None:
                rng_start = start.replace(tzinfo=cls._get_timezone()).timestamp()
            else:
                rng_start = start.timestamp()
        if isinstance(end, str):
            e = datetime.datetime.strptime(end, "%Y-%m-%d")
            rng_end = datetime.datetime.combine(e, datetime.time.min, tzinfo=cls._get_timezone()).timestamp()
        else:
            if end.tzinfo is None:
                rng_end = end.replace(tzinfo=cls._get_timezone()).timestamp()
            else:
                rng_end = end.timestamp()
        return [rng_start, rng_end]















class ChronObject:
    def __init__(self, epoch:float|int|None = None):
        self._epoch = epoch
        self._year: int|None = None
        self._month: int|None = None
        self._day: int|None = None
        self._hour: int|None = None
        self._minute: int|None = None
        self._second: int|None = None
        self._datetime_object: datetime.datetime|None = None
        User.init_user()
        self._tz = ZoneInfo(User.tz)
        if self._epoch is not None:
            self.parse()

    def _get_timezone(self):
        if self._tz.key != User.tz:
            self._tz = ZoneInfo(User.tz)
            return self._tz
        else:
            return self._tz

    @property
    def epoch(self):
        return self._epoch

    @property
    def tz(self):
        return self._tz

    @property
    def year(self):
        return self._year

    @property
    def month(self):
        return self._month

    @property
    def day(self):
        return self._day

    @property
    def hour(self):
        return self._hour

    @property
    def minute(self):
        return self._minute

    @property
    def second(self):
        return self._second

    def parse(self):
        if self._epoch is not None:
            self._datetime_object = datetime.datetime.fromtimestamp(self._epoch, tz=self._get_timezone())
            self._year = self._datetime_object.year
            self._month = self._datetime_object.month
            self._day = self._datetime_object.day
            self._hour = self._datetime_object.hour
            self._minute = self._datetime_object.minute
            self._second = self._datetime_object.second
        return self

    def format(self, style:str|None = None, humanify:bool = False, civilian:bool = False, seconds:bool = False, zone:bool = False, file_safe:bool = False):
        if self._datetime_object is not None:
            if self._tz.key != User.tz:
                self.parse()
            date_format:str = "%Y-%m-%d"
            time_format:str = " %H:%M"
            fmt:str = ""

            if style is None:
                if humanify:
                    date_format = "%b %d, %Y"
                if civilian:
                    time_format = " %I:%M %p"
                if seconds:
                    if civilian:
                        time_format =  " %I:%M:%S %p"
                    else:
                        time_format = time_format + ":%S"
                if file_safe:
                    fmt = "%Y%m%d_%H%M%S"
                else:
                    fmt = date_format + time_format
                if zone:
                    if file_safe:
                        return self._datetime_object.strftime(fmt)
                    return f"{self._datetime_object.strftime(fmt)} ({self._tz})"
                return self._datetime_object.strftime(fmt)
            if zone:
                return f"{self._datetime_object.strftime(style)} ({self._tz})"
            return self._datetime_object.strftime(style)
        return None
