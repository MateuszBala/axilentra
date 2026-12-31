"""Tests of the block that hides warnings of other packages."""

import os
import threading
import time
import warnings

import pytest

from axilentra._warnings import _LOCK, hide_warnings


def test_warnings_are_hidden_only_within_the_block() -> None:
    # Arrange
    with warnings.catch_warnings():
        warnings.simplefilter("error")

        # Act & Assert
        with hide_warnings():
            warnings.warn("hidden", stacklevel=1)
        with pytest.raises(UserWarning, match="visible"):
            warnings.warn("visible", stacklevel=1)


def test_an_error_restores_the_filters() -> None:
    # Arrange
    filters = list(warnings.filters)

    # Act
    with pytest.raises(ValueError, match="failed"), hide_warnings():
        raise ValueError("failed")

    # Assert
    assert warnings.filters == filters
    with hide_warnings():
        pass


def test_a_second_thread_waits_until_the_filters_are_restored() -> None:
    # Arrange
    filters = list(warnings.filters)
    entered = threading.Event()

    def enter() -> None:
        with hide_warnings():
            entered.set()

    thread = threading.Thread(target=enter)

    # Act
    with hide_warnings():
        thread.start()
        overlapped = entered.wait(0.2)
    thread.join(10)

    # Assert
    assert not overlapped
    assert entered.is_set()
    assert warnings.filters == filters


@pytest.mark.skipif(not hasattr(os, "fork"), reason="the system cannot fork")
@pytest.mark.filterwarnings("ignore:.*multi-threaded.*fork:DeprecationWarning")
def test_a_forked_process_does_not_inherit_the_lock_or_the_filters() -> None:
    # Arrange: a second thread is in a block when this one forks.
    filters = list(warnings.filters)
    entered = threading.Event()

    def enter() -> None:
        with hide_warnings():
            entered.set()
            time.sleep(0.2)

    thread = threading.Thread(target=enter)
    thread.start()
    assert entered.wait(10)

    # Act
    child = os.fork()
    if child == 0:
        # Leave at once, without the cleanup of pytest. A free lock is available to a new thread.
        free: list[bool] = []
        checker = threading.Thread(target=lambda: free.append(_LOCK.acquire(timeout=5)))
        checker.start()
        checker.join()
        os._exit(0 if free == [True] and warnings.filters == filters else 1)
    _, status = os.waitpid(child, 0)
    thread.join(10)

    # Assert
    assert os.waitstatus_to_exitcode(status) == 0
