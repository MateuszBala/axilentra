"""Sphinx configuration for the user documentation.

Usage:
  make docs        build the HTML documentation
  make docs-check  build with warnings treated as errors
"""

from pathlib import Path
from shutil import copy2

from axilentra import __version__

DOCS_DIR = Path(__file__).resolve().parent
BRANDING_DIR = DOCS_DIR.parent / "assets" / "branding"
STATIC_BRANDING_DIR = DOCS_DIR / "_static" / "branding"

STATIC_BRANDING_DIR.mkdir(parents=True, exist_ok=True)

copy2(
    BRANDING_DIR / "axilentra-logo.svg",
    STATIC_BRANDING_DIR / "axilentra-logo.svg",
)
copy2(
    BRANDING_DIR / "axilentra-logo-dark.svg",
    STATIC_BRANDING_DIR / "axilentra-logo-dark.svg",
)
copy2(
    BRANDING_DIR / "axilentra-icon.svg",
    STATIC_BRANDING_DIR / "axilentra-icon.svg",
)

project = "axilentra"
author = "Mateusz Jakub Bała"
project_copyright = "2026, Mateusz Jakub Bała"
version = __version__
release = __version__

extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
    "sphinxcontrib.bibtex",
]

bibtex_bibfiles = ["theory/theory.bib"]

# The repository root holds files that are not part of the documentation.
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# Docstrings in this project follow the NumPy style.
napoleon_numpy_docstring = True
napoleon_google_docstring = False

autodoc_member_order = "bysource"
autodoc_typehints = "description"

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "numpy": ("https://numpy.org/doc/stable", None),
    "pandas": ("https://pandas.pydata.org/docs", None),
}

# Headings up to this depth get an anchor, so cross-file links keep working.
myst_heading_anchors = 3

# The geometry pages carry the formulas the code implements, written between
# dollar signs. MyST renders none of that unless it is asked to: without
# "dollarmath" the formulas would reach the page as literal text, and a build
# with -W would not complain, because nothing went wrong. "amsmath" is for the
# environments a case distinction needs.
myst_enable_extensions = ["dollarmath", "amsmath"]

html_title = f"{project} {release}"

html_theme = "sphinx_rtd_theme"
html_theme_options = {
    "logo_only": True,
    "style_nav_header_background": "#267caf",
    "collapse_navigation": True,
}
html_static_path = ["_static"]
html_css_files = ["axilentra.css"]

html_logo = "_static/branding/axilentra-logo-dark.svg"

html_favicon = str(STATIC_BRANDING_DIR / "axilentra-icon.svg")
