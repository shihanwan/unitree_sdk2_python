import math
import ctypes
import platform
import time
from .clib_lookup import CLIBLookup


class timespec(ctypes.Structure):
    _fields_ = [("sec", ctypes.c_long), ("nsec", ctypes.c_long)]
    __slots__ = [name for name, _ in _fields_]

    @classmethod
    def from_seconds(cls, secs):
        c = cls()
        c.seconds = secs
        return c

    @property
    def seconds(self):
        return self.sec + self.nsec / 1_000_000_000

    @seconds.setter
    def seconds(self, secs):
        x, y = math.modf(secs)
        self.sec = int(y)
        self.nsec = int(x * 1_000_000_000)


class itimerspec(ctypes.Structure):
    _fields_ = [("interval", timespec), ("value", timespec)]
    __slots__ = [name for name, _ in _fields_]

    @classmethod
    def from_seconds(cls, interval, value):
        spec = cls()
        spec.interval.seconds = interval
        spec.value.seconds = value
        return spec


# ----------------------------------------------------------------------
# Platform-specific timerfd setup
# ----------------------------------------------------------------------

if platform.system() == "Darwin":
    # macOS: stub out Linux timerfd functions
    # These do nothing but allow the SDK to import and run timing loops
    class FakeTimerFD:
        def __init__(self):
            self.start = time.time()
            self.interval = 0

    def timerfd_create(clockid, flags):
        # return dummy file descriptor
        return 1

    def timerfd_settime(fd, flags, new_value, old_value=None):
        # no-op, always succeed
        return 0

    def timerfd_gettime(fd, curr_value=None):
        # no-op, always succeed
        return 0

else:
    # Linux real implementations
    timerfd_create = CLIBLookup(
        "timerfd_create", ctypes.c_int, (ctypes.c_long, ctypes.c_int)
    )

    timerfd_settime = CLIBLookup(
        "timerfd_settime",
        ctypes.c_int,
        (
            ctypes.c_int,
            ctypes.c_int,
            ctypes.POINTER(itimerspec),
            ctypes.POINTER(itimerspec),
        ),
    )

    timerfd_gettime = CLIBLookup(
        "timerfd_gettime",
        ctypes.c_int,
        (ctypes.c_int, ctypes.POINTER(itimerspec)),
    )
