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

from pathlib import Path
from typing import Final

# tools/ sits inside notebooks/, which sits inside tutorials/.
NOTEBOOKS_DIR: Final[Path] = Path(__file__).resolve().parent.parent
TUTORIALS_DIR: Final[Path] = NOTEBOOKS_DIR.parent
TEMPORARY_DIR: Final[Path] = NOTEBOOKS_DIR / ".tmp"
