import datetime
from zoneinfo import ZoneInfo

from models.user import User

class Chron:
    """Timezone-aware helper class for generating POSIX timestamps and ranges.

        Resolves the active timezone via :class:`User` and converts dates or
        datetimes into numeric POSIX epoch timestamps (seconds).

        Notes
        -----
        Novice gotcha — Return values and class state:
        - :meth:`at` stores a ``datetime`` on ``cls._datetime`` and returns
          ``cls`` (the class itself), not a timestamp—chain :meth:`to_epoch` if
          you want the float timestamp.
        - :meth:`get_datetime` stores ``cls._datetime`` and returns a
          ``datetime.datetime`` object, not an epoch float.
        - :meth:`today`, :meth:`tomorrow`, :meth:`now`, and :meth:`range` return
          numeric epoch timestamps (or a 2-element list ``[start, end]`` of epoch
          timestamps)—not ``ChronObject`` instances.
        """
    User.init_user()
    _tz = ZoneInfo(User.tz)
    _datetime: datetime.datetime|None = None

    @classmethod
    def _get_timezone(cls):
        """Return the active ``ZoneInfo``, refreshing if ``User.zone_changed`` is set.

                Returns
                -------
                ZoneInfo
                    Active timezone object.
                """
        if User.zone_changed:
            User.init_user()
            cls._tz = ZoneInfo(User.tz)
            User.zone_changed = False
            return cls._tz
        else:
            return cls._tz

    @classmethod
    def at(cls, year:int, month:int, day:int, hour:int=0, minute:int=0):
        """Set ``cls._datetime`` in the active timezone and return ``Chron``.

                Parameters
                ----------
                year : int
                    Calendar year.
                month : int
                    Month (1–12).
                day : int
                    Day of month.
                hour : int, optional
                    Hour in 24-hour format (default ``0``).
                minute : int, optional
                    Minute (default ``0``).

                Returns
                -------
                type[Chron]
                    Returns ``cls`` so calls like ``Chron.at(...).to_epoch()`` can be
                    chained.
                """
        cls._datetime = datetime.datetime(year=year, month=month, day=day, hour=hour, minute=minute, tzinfo=cls._get_timezone())
        return cls

    @classmethod
    def get_datetime(cls, year:int, month:int, day:int) -> datetime.datetime:
        """Store and return a timezone-aware ``datetime.datetime`` at midnight.

                Parameters
                ----------
                year : int
                    Calendar year.
                month : int
                    Month (1–12).
                day : int
                    Day of month.

                Returns
                -------
                datetime.datetime
                    Timezone-aware ``datetime`` at ``00:00:00`` in the active timezone.
                """
        cls._datetime = datetime.datetime(year=year, month=month, day=day, tzinfo=cls._get_timezone())
        return cls._datetime


    @classmethod
    def to_epoch(cls) -> float|int:
        """Convert ``cls._datetime`` to a POSIX timestamp in seconds.

                Returns
                -------
                float or int
                    Epoch timestamp from ``cls._datetime.timestamp()``.

                Raises
                ------
                AttributeError
                    If ``cls._datetime`` is still ``None``.
                """
        return cls._datetime.timestamp()

    @classmethod
    def today(cls)-> float|int:
        """Return the POSIX timestamp for ``00:00:00`` today in the active timezone.

                Returns
                -------
                float or int
                    Start-of-day POSIX timestamp for today.
                """
        today = datetime.datetime.now(tz=cls._get_timezone()).date()
        return datetime.datetime.combine(today, datetime.time.min, tzinfo=cls._get_timezone()).timestamp()

    @classmethod
    def tomorrow(cls)-> float|int:
        """Return the POSIX timestamp for ``00:00:00`` tomorrow in the active timezone.

                Returns
                -------
                float or int
                    Start-of-day POSIX timestamp for tomorrow.
                """
        return (datetime.datetime.combine(datetime.datetime.now(tz=cls._get_timezone()).date(), datetime.time.min, tzinfo=cls._get_timezone()) + datetime.timedelta(days=1)).timestamp()

    @classmethod
    def now(cls)-> float|int:
        """Return the current time as a POSIX timestamp in the active timezone.

                Returns
                -------
                float or int
                    Current POSIX timestamp.
                """
        return datetime.datetime.now(tz=cls._get_timezone()).timestamp()


    @classmethod
    def range(cls, start:str|datetime.datetime, end:str|datetime.datetime)-> list[float|int]:
        """Convert two dates or datetimes into ``[start_epoch, end_epoch]``.

                Parameters
                ----------
                start : str or datetime.datetime
                    Start boundary as a ``"YYYY-MM-DD"`` string or ``datetime``.
                    Naive ``datetime`` values are interpreted in the active timezone.
                end : str or datetime.datetime
                    End boundary as a ``"YYYY-MM-DD"`` string or ``datetime``.
                    Naive ``datetime`` values are interpreted in the active timezone.

                Returns
                -------
                list of float or int
                    Two-element list ``[rng_start, rng_end]`` of POSIX timestamps.
                """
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
    """Wrapper around a POSIX epoch timestamp for inspecting and formatting time.

        Parameters
        ----------
        epoch : float or int or None, optional
            POSIX timestamp in seconds. When not ``None``, :meth:`parse` runs
            automatically during ``__init__``.

        Attributes
        ----------
        epoch : float or int or None
            Raw epoch timestamp.
        tz : ZoneInfo
            Timezone used when parsing and formatting.
        year : int or None
            Parsed year (populated after :meth:`parse`).
        month : int or None
            Parsed month, 1–12 (populated after :meth:`parse`).
        day : int or None
            Parsed day of month (populated after :meth:`parse`).
        hour : int or None
            Parsed hour, 0–23 (populated after :meth:`parse`).
        minute : int or None
            Parsed minute, 0–59 (populated after :meth:`parse`).
        second : int or None
            Parsed second, 0–59 (populated after :meth:`parse`).

        Notes
        -----
        If you instantiate ``ChronObject()`` with ``epoch=None``, its date and time
        properties stay ``None`` until ``_epoch`` is set and :meth:`parse` is
        called.
        """
    def __init__(self, epoch:float|int|None = None):
        """Initialize a ``ChronObject`` and parse ``epoch`` if provided."""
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

    def _get_timezone(self) -> ZoneInfo:
        """Return ``self._tz``, syncing with ``User.tz`` if it changed.

                Returns
                -------
                ZoneInfo
                    Active timezone for this ``ChronObject``.
                """
        if self._tz.key != User.tz:
            self._tz = ZoneInfo(User.tz)
            return self._tz
        else:
            return self._tz

    @property
    def epoch(self)->float|int|None:
        """float or int or None: Stored POSIX timestamp."""
        return self._epoch

    @property
    def tz(self)->ZoneInfo:
        """ZoneInfo: Timezone associated with this object."""
        return self._tz

    @property
    def year(self)->int|None:
        """int or None: Parsed year."""
        return self._year

    @property
    def month(self)->int|None:
        """int or None: Parsed month (1–12)."""
        return self._month

    @property
    def day(self)->int|None:
        """int or None: Parsed day of month."""
        return self._day

    @property
    def hour(self)->int|None:
        """int or None: Parsed hour (0–23)."""
        return self._hour

    @property
    def minute(self)->int|None:
        """int or None: Parsed minute (0–59)."""
        return self._minute

    @property
    def second(self)->int|None:
        """int or None: Parsed second (0–59)."""
        return self._second

    def parse(self) -> ChronObject:
        """Convert ``self._epoch`` into a localized datetime and populate fields.

        Returns
        -------
        ChronObject
            Returns ``self`` so calls can be chained (e.g.,
            ``ChronObject(ts).parse()``).
        """
        if self._epoch is not None:
            self._datetime_object = datetime.datetime.fromtimestamp(self._epoch, tz=self._get_timezone())
            self._year = self._datetime_object.year
            self._month = self._datetime_object.month
            self._day = self._datetime_object.day
            self._hour = self._datetime_object.hour
            self._minute = self._datetime_object.minute
            self._second = self._datetime_object.second
        return self

    def format(self, style:str|None = None, humanify:bool = False, civilian:bool = False, seconds:bool = False, zone:bool = False, file_safe:bool = False)->str|None:
        """Format the parsed datetime as a string.

        Parameters
        ----------
        style : str or None, optional
            Custom ``strftime`` format string. When not ``None``, overrides
            ``humanify``, ``civilian``, ``seconds``, and ``file_safe``, while
            still appending the timezone if ``zone=True``.
        humanify : bool, optional
            Use ``"%b %d, %Y"`` instead of ``"%Y-%m-%d"`` when ``style`` is
            ``None``.
        civilian : bool, optional
            Use 12-hour ``AM/PM`` time (``"%I:%M %p"``) instead of 24-hour
            time when ``style`` is ``None``.
        seconds : bool, optional
            Include seconds in the time format when ``style`` is ``None``.
        zone : bool, optional
            Append ``" ({self._tz})"`` unless ``file_safe=True`` in the
            default formatting branch.
        file_safe : bool, optional
            Use ``"%Y%m%d_%H%M%S"`` when ``style`` is ``None``.

        Returns
        -------
            str or None
            Formatted timestamp string, or ``None`` if :meth:`parse` has not
            populated a datetime yet.
        """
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