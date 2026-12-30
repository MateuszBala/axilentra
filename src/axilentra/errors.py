"""Experimental public exceptions."""


class AxilentraError(Exception):
    """Base class for Axilentra-specific errors.

    This exception is experimental and may change between releases.
    """


class BackendUnavailableError(AxilentraError):
    """Indicate that the optional dependency of a backend is not installed.

    The message names the backend, the missing package and the command that
    installs it. The original import error is available as ``__cause__``. Other
    import failures are not translated. This exception is experimental and may
    change between releases.
    """


class ConvergenceError(AxilentraError, RuntimeError):
    """Indicate that an iterative calculation ended without a solution.

    The method returns no result in this case. If the underlying library raised
    an error, it is available as ``__cause__``. This exception is experimental
    and may change between releases.
    """


class UnknownBackendError(AxilentraError, ValueError):
    """Indicate that a method has no backend with the requested name.

    The message lists the available backends. This exception is experimental
    and may change between releases.
    """


class UnsupportedCapabilityError(AxilentraError, ValueError):
    """Indicate that the selected backend does not support a valid call.

    The message names the unsupported input or parameter and the backends of
    the method that support the call, if any. This exception is experimental
    and may change between releases.
    """


class UnknownMethodError(AxilentraError, LookupError):
    """Indicate that no available method has the requested identifier.

    It is also raised for identifiers that were removed after deprecation.
    This exception is experimental and may change between releases.
    """
