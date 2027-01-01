"""Shared models of the tests with PyMC.

These tests run in an environment of their own, see `make test-pymc`. They import PyMC directly, so
a missing package is an error there and not a skipped test.
"""

import warnings
from collections.abc import Callable
from typing import Any

import numpy as np
import pymc as pm
import pytensor.tensor as pt
import pytest


def build(body: Callable[[], object]) -> pm.Model:
    """Return the model whose variables `body` creates."""
    with pm.Model() as model:
        body()
    return model


def measurement() -> pm.Model:
    """Return a model with a known answer, and with variables of different shapes and types.

    The prior N(10, 4^2) and the measurement 12 with the error 2 give the posterior N(58/5, 16/5).
    """

    def body() -> None:
        x = pm.Normal("x", 10, 4)
        pm.Normal("y", x, 2, observed=12.0)
        pm.Deterministic("double", 2 * x)
        pm.Deterministic("constant", 2 + 0 * x)
        pm.Deterministic("large", x > 11.6)
        pm.Normal("table", 0, 1, shape=(2, 3))
        pm.Normal("empty", 0, 1, shape=0)

    return build(body)


def assert_same(first: Any, second: Any) -> None:
    """Compare all fields of two results bit by bit."""
    for name in first.__slots__:
        a, b = getattr(first, name), getattr(second, name)
        if not isinstance(a, dict):
            a, b = {"": a}, {"": b}
        assert list(a) == list(b)
        for key in a:
            np.testing.assert_array_equal(a[key], b[key])


def _discrete() -> None:
    pm.Normal("x", pm.Poisson("count", 3), 1)


def _missing_counts() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # PyMC reports the missing value, too
        pm.Poisson("y", pm.HalfNormal("x"), observed=np.array([1, np.nan, 3]))


def _without_slope() -> None:
    from pytensor import wrap_py

    @wrap_py(itypes=[pt.dscalar], otypes=[pt.dscalar])
    def cube(value: Any) -> Any:
        return np.asarray(value**3)

    pm.Potential("p", -(cube(pm.Normal("x", 0, 1)) ** 2))


def _impossible() -> None:
    pm.Potential("p", pt.log(0 * pm.Normal("x", 0, 1)))


WRONG_MODELS = [
    pytest.param(lambda: pm.Normal("y", 0, 1, observed=1.0), "no unknown variables", id="known"),
    pytest.param(_discrete, "discrete unknown variables: count. Sum the density", id="discrete"),
    pytest.param(_missing_counts, "missing .NaN. data; remove them", id="missing"),
    pytest.param(_without_slope, "no derivative", id="slope"),
    pytest.param(_impossible, "not finite at the start", id="impossible"),
]
