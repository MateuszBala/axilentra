"""Helpers a tutorial would otherwise repeat in its first cell.

A notebook runs in its own folder, ``simple/`` or ``advanced/``, so it adds the
folder above to the path before it imports these by name::

    import sys

    sys.path.append("..")

    from tools import environment, paths, plotting

Each module answers one question a tutorial always asks: where the files are,
what version of the package is installed, and what the plots should look like.
Anything that turns out to be repeated across notebooks belongs here too; a
helper that only one notebook needs belongs in that notebook, where it can be
read beside the work it does.
"""

from tools import environment, paths, plotting

__all__ = ["environment", "paths", "plotting"]
