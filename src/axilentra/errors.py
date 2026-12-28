"""Experimental public exceptions."""


class AxilentraError(Exception):
    """Base class for Axilentra-specific errors.

    This exception is experimental and may change between releases.
    """


class BackendUnavailableError(AxilentraError):
    """Indicate that a selected backend cannot be used.

    This exception is experimental and may change between releases. No backend
    selection or automatic exception translation is implemented yet.
    """
