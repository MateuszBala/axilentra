# axilentra.statistics

Statistical methods. The functions are experimental and may change between
releases. The table lists the methods, their backends, and the page that
explains each method.

| Method | Identifier | Backends | Theory |
| --- | --- | --- | --- |
| `mean` | `statistics.mean` | `"native"` (default), `"numpy"` | [Arithmetic mean](../theory/statistics/arithmetic_mean.md) |

The `"numpy"` backend needs the `numpy` extra; see
[Install optional backends](../guide/installation.md#install-optional-backends).

```{eval-rst}
.. autofunction:: axilentra.statistics.mean
```
