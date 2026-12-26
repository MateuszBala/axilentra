"""Where the files a tutorial reads and writes belong.

Paths are worked out from the position of this file, so a notebook finds the
same directories however it was started - from JupyterLab, from ``make
verify``, or from an editor that opened it somewhere else entirely.

A notebook writes to one place only: its own directory under ``.tmp/``, which
:func:`output_dir` makes on first use. Nothing there is carried in the
repository.

Public functions:

output_dir(notebook) -> pathlib.Path
    The directory this notebook writes to, made if it is not there yet.

Public attributes:

TUTORIALS_DIR, NOTEBOOKS_DIR, TEMPORARY_DIR : pathlib.Path
    The directories of the tutorials folder.
"""

import re
from pathlib import Path
from typing import Final

# tools/ sits inside notebooks/, which sits inside tutorials/.
NOTEBOOKS_DIR: Final[Path] = Path(__file__).resolve().parent.parent
TUTORIALS_DIR: Final[Path] = NOTEBOOKS_DIR.parent
TEMPORARY_DIR: Final[Path] = NOTEBOOKS_DIR / ".tmp"


def output_dir(notebook: str) -> Path:
    """Create and return the temporary output directory for a tutorial.

    Parameters
    ----------
    notebook : str
        Tutorial filename or stem, beginning with ``tutorial-``. The remainder
        must contain only ASCII letters, digits, underscores, and hyphens.

    Returns
    -------
    pathlib.Path
        The tutorial's directory under ``notebooks/.tmp/``.

    Raises
    ------
    ValueError
        If the name is invalid or the output directory resolves outside
        the temporary directory.
    OSError
        If the directory cannot be created.
    """
    stem = notebook.removesuffix(".ipynb")
    if re.fullmatch(r"tutorial-[A-Za-z0-9][A-Za-z0-9_-]*", stem) is None:
        raise ValueError(f"Invalid tutorial name: {notebook!r}")
    path = TEMPORARY_DIR / stem
    if path.resolve().parent != TEMPORARY_DIR.resolve():
        raise ValueError(f"Tutorial output directory is outside temporary directory: {path}")
    path.mkdir(parents=True, exist_ok=True)
    return path
