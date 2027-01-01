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
    pm.Normal("y", pm.Poisson("count", 3), 1, observed=2.0)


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


def _unlimited() -> None:
    pm.Normal("y", 0, 1)
    pm.Flat("x")


def _subset() -> None:
    data = pm.Minibatch(np.arange(100.0), batch_size=10)
    pm.Normal("y", pm.Normal("x", 0, 1), 1, observed=data, total_size=100)


def _different_lengths() -> None:
    pm.Normal("y", pm.Normal("x", 0, 1) * np.arange(6.0), 1, observed=np.arange(5.0))


def _different_lengths_of_containers() -> None:
    points = pm.Data("points", np.arange(6.0))
    pm.Normal("y", pm.Normal("x", 0, 1) * points, 1, observed=pm.Data("data", np.arange(5.0)))


def _too_many_failures() -> None:
    pm.Binomial("failures", 10, pm.Beta("p", 1, 1), observed=[3, 11])


def undefined() -> None:
    """Create two derived values: one is NaN for about half of the draws, one is infinite."""
    x = pm.Normal("x", 0, 1)
    pm.Deterministic("root", pt.sqrt(x))
    pm.Deterministic("inverse", 1 / (0 * x))


WRONG_MODELS = [
    pytest.param(lambda: pm.Normal("y", 0, 1, observed=1.0), "no unknown variables", id="known"),
    pytest.param(_discrete, "discrete unknown variables: count. Sum the density", id="discrete"),
    pytest.param(_missing_counts, "missing .NaN. data; remove them", id="missing"),
    pytest.param(_without_slope, "no derivative", id="slope"),
    pytest.param(_unlimited, "does not depend on x. Give a prior", id="unlimited"),
    pytest.param(_subset, "random, for example because of pymc.Minibatch", id="subset"),
    pytest.param(lambda: pm.Normal("x", 0, 1, shape=0), "variables .* are empty", id="empty"),
    pytest.param(_impossible, "not finite at the start because of p", id="impossible"),
    pytest.param(_too_many_failures, "because of failures. Check that the data", id="data"),
    pytest.param(lambda: pm.Binomial("count", 9, 0.5), "'observed' .* is missing", id="no data"),
    pytest.param(_different_lengths, r"\(5,\), \(6,\).* shapes that do not fit", id="lengths"),
    pytest.param(
        _different_lengths_of_containers,
        "axis 0. A frequent .* shapes that do not fit",
        id="containers",
    ),
]
