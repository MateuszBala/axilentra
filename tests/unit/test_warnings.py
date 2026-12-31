"""Tests of the block that hides warnings of other packages."""

import threading
import warnings

import pytest

from axilentra._warnings import hide_warnings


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
