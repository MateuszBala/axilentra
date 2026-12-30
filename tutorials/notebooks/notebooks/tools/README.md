# Tools

What a tutorial would otherwise repeat in its first cell. A notebook runs in its
own folder, `simple/` or `advanced/`, so it adds the folder above to the path first:

```python
import sys

sys.path.append("..")

from tools import environment, paths, plotting
```

## Table Of Contents

- [`paths.py`](#pathspy)
- [`environment.py`](#environmentpy)
- [`plotting.py`](#plottingpy)
  - [Three Things These Do That A Bare Matplotlib Call Does Not](#three-things-these-do-that-a-bare-matplotlib-call-does-not)
- [Adding A Tool](#adding-a-tool)

## `paths.py`

Where the files a tutorial reads and writes belong. Paths are worked out from
the position of the module, so a notebook finds the same directories whether it
was started from JupyterLab, from `make verify`, or from an editor somewhere
else.

- `TUTORIALS_DIR`, `NOTEBOOKS_DIR`, `TEMPORARY_DIR` - the directories themselves.
- `output_dir("tutorial-01-example.ipynb")` - create and return the notebook's
  output directory under `.tmp/`. Pass its filename or stem using letters,
  digits, underscores and hyphens after `tutorial-`.

## `environment.py`

What a tutorial was run against. The header of a notebook states the version of
the package it was written for; that line is written by hand and ages the way
hand-written lines do, so the notebook prints what is installed beside it.

- `describe()` - the package version, the Python version and today's date.
- `package_version()` - the installed version, or `"not installed"`, which is
  an answer rather than an exception.

## `plotting.py`

One look for the plots of every tutorial, so that a reader moving between
notebooks does not have to re-read the axes — and the plots a tutorial keeps
asking for, so that a histogram is one line rather than ten.

- `use_tutorial_style()` - applied once near the top of a notebook.
- `TUTORIAL_STYLE` - the settings themselves, in one place.

| Function | Draws |
| --- | --- |
| `plot_hist_1d(x, xrange, xbins, xtitle, ytitle, title, discrete)` | one histogram |
| `plot_hists_1d(histograms, ..., discrete)` | several histograms over one binning, with a legend |
| `plot_hist_2d(x, y, xrange, xbins, yrange, ybins, ..., discrete)` | a two-dimensional histogram, with a colour bar |
| `plot_graph(x, y, ...)` | one series of points, with error bars where there are any |
| `plot_graphs(graphs, ...)` | several series, with a legend |
| `plot_bar(x, heights, width, ...)` | one row of bars, each centred on its value |
| `plot_bars(bars, ...)` | several rows, standing side by side above each value |
| `plot_pie_chart(values, labels, ...)` | parts of a whole |
| `count_values(values)` | how often each distinct value occurs |

Every one of them takes an `ax` and returns one, so a plot can be built up over
several calls or placed into a grid the notebook made itself:

```python
from tools.plotting import GraphParams, HistogramParams, plot_graphs, plot_hists_1d

plot_hists_1d(
    [
        HistogramParams(xdata_a, label="label text"),
        HistogramParams(xdata_b, label="label text", fill=False),
    ],
    xrange=(0.0, 1.4),
    xbins=70,
    xtitle="axis X title",
)

plot_graphs(
    [
        GraphParams(xvalues, yvalues_a, yerr=errors, label="label text"),
        GraphParams(xvalues, yvalues_b, label="label text", marker="", linestyle="--"),
    ],
    xtitle="axis X title",
    ytitle="axis Y title",
)
```

`HistogramParams` and `GraphParams` hold one series each and how it is drawn -
colour, transparency, line style, markers, error bars - so that a notebook can
say what it wants without a wall of keyword arguments.


### Three Things These Do That A Bare Matplotlib Call Does Not

- **`plot_hists_1d` bins every histogram the same way**, from `xrange` and
  `xbins` or, when no range is given, from all the values together. Histograms
  drawn one after another with binnings of their own cannot be compared, and
  nothing on the picture says so.
- **A bar of a discrete histogram is centred on the value it counts**, so the
  picture reads as a distribution over values rather than over intervals. This
  matters most where it is easiest to misread: a narrow range, or a column of
  identifiers.
- **Values that are not finite are left out, and counted in a warning.** A
  column of angles from this package holds `nan` wherever a row had no answer,
  and a plot that quietly drops them tells the reader there was less data than
  there was. That holds for every function that draws values - histograms,
  series of points with their error bars, bars - while a pie chart refuses
  them, since a share of an unknown whole is no share.

## Adding A Tool

A helper belongs here when a second notebook needs it. Until then it belongs in
the notebook that uses it, where it can be read beside the work it does. Every
module here gets a section above, and every public function a docstring: this
folder is read by people writing tutorials, not only by the notebooks.
