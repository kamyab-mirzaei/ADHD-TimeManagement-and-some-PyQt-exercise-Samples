# Chron & ChronObject

`chronon.py` provides two complementary classes for working with dates, times, and POSIX timestamps in the active `User` timezone:

- **`Chron`**: Class-level helpers that produce POSIX timestamps (`float | int`) or ranges (`list[float | int]`).
- **`ChronObject`**: An instance wrapper around an epoch timestamp that parses year/month/day/hour/minute/second attributes and formats human-readable or file-safe strings.

## `Chron`: What Each Method Returns

Novice developers often mix up which `Chron` methods return timestamps vs. `datetime` objects vs. `Chron`:

| Method | Mutates `Chron._datetime`? | Returns |
| :--- | :---: | :--- |
| `Chron.at(y, m, d, h=0, min=0)` | Yes | `Chron` class (`cls`) — allows chaining `.to_epoch()` |
| `Chron.get_datetime(y, m, d)` | Yes | `datetime.datetime` (at `00:00:00` in active zone) |
| `Chron.to_epoch()` | No | `float | int` timestamp from `Chron._datetime` |
| `Chron.today()` | No | `float | int` timestamp for `00:00:00` today |
| `Chron.tomorrow()` | No | `float | int` timestamp for `00:00:00` tomorrow |
| `Chron.now()` | No | `float | int` timestamp for current moment |
| `Chron.range(start, end)` | No | `list[float | int]` with `[start_epoch, end_epoch]` |

```python
from chronon import Chron

specific_epoch = Chron.at(2026, 12, 15, 9, 30).to_epoch()
start_ts, end_ts = Chron.range("2026-12-15", "2026-12-16")
```

## `ChronObject`: Parsing & Formatting

Pass an `epoch` timestamp to `ChronObject(epoch)`—it automatically calls `.parse()` during `__init__` when `epoch is not None`:

```python
from chronon import Chron, ChronObject

co = ChronObject(Chron.now()).parse()
print(co.year, co.month, co.day, co.hour, co.minute, co.second)

label = co.format(humanify=True, civilian=True, seconds=False, zone=True)
safe_name = co.format(file_safe=True)
```

- `ChronObject.parse()` returns **`self`** (`ChronObject`) so you can chain `.parse().format(...)`.
- `ChronObject.format(...)` returns **`str | None`** (`None` if the object has not been parsed yet).
