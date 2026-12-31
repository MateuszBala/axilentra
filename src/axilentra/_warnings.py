"""Hide warnings of other packages without lasting effects on the program."""

from __future__ import annotations

import os
import threading
import warnings
from collections.abc import Iterator
from contextlib import contextmanager

# Python restores the filters that were present at the start. If two threads overlapped, the
# second one would restore the filters of the first, which hide all warnings.
_LOCK = threading.RLock()
if hasattr(os, "register_at_fork"):
    # Fork only while no other thread is in a block. Otherwise, the child process would keep
    # the lock and the changed filters forever.
    os.register_at_fork(
        before=_LOCK.acquire, after_in_parent=_LOCK.release, after_in_child=_LOCK.release
    )


@contextmanager
def hide_warnings() -> Iterator[None]:
    """Ignore all warnings in a block, for one thread at a time.

    Other threads wait at the start of their block, so keep it short: use one block per call
    of the other package. A new process with the start method "fork" waits, too.

    Yields
    ------
    None
        Nothing.
    """
    with _LOCK, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        yield
