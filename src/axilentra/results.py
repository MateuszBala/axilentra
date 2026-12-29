"""Experimental public result types."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True, slots=True)
class OptimizationResult[T]:
    """Represent a successful optimization result.

    This result type is experimental and no optimization method is provided
    yet. Future methods must raise an exception for lack of convergence
    rather than return an unsuccessful instance. Fields cannot be reassigned,
    but a mutable ``value`` is not copied or made immutable.

    Parameters
    ----------
    value : T
        The solution; its type and meaning depend on the method.
    iterations : int
        Non-negative number of iterations performed.
    message : str
        Non-empty description of the outcome.

    Attributes
    ----------
    success : Literal[True]
        Always true: instances represent successful results only.

    Raises
    ------
    TypeError
        If ``iterations`` is not an integer or ``message`` is not a string.
    ValueError
        If ``iterations`` is negative or ``message`` is blank.
    """

    value: T
    iterations: int
    message: str
    success: Literal[True] = field(default=True, init=False)

    def __post_init__(self) -> None:
        """Validate the result's iteration count and message.

        Parameters
        ----------
        self : OptimizationResult
            Result instance to validate.
        """
        if not isinstance(self.iterations, int) or isinstance(self.iterations, bool):
            raise TypeError("iterations must be an integer")
        if self.iterations < 0:
            raise ValueError("iterations must be non-negative")
        if not isinstance(self.message, str):
            raise TypeError("message must be a string")
        if not self.message.strip():
            raise ValueError("message must not be blank")
