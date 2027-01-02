# Frequently asked questions

## What can I use today?

You can [install Axilentra](guide/installation.md) and use its [statistical methods](api/statistics.md). They describe one
quantity, compare samples, measure relations between variables, find a simple structure in tables, and estimate curves and
limits. The first [methods for probability and uncertainty](api/probability.md) approximate a density from cumulants or
from data, describe quantities with rare large values and the dependence of several variables, and learn unknown numbers
from few data. They also combine models, intervals, and evidence, limit an expected value, compare distributions, and
describe uncertain inputs. The [tutorials](tutorials/tutorials.md) help you to choose a method by your question.
The package is pre-alpha, and these are its only numerical methods. See the [API reference](api/api.md) for what is available.

## How is Axilentra different from SciPy?

Axilentra aims to offer a consistent interface to methods from multiple
scientific libraries and to provide its own implementations where suitable
ones are missing. It does not aim to replace SciPy or to provide a
drop-in-compatible API. For numerical work today, use the appropriate
established library directly.

## Why can't I import a module listed in the roadmap?

Names in the [roadmap](ROADMAP.md) and
[implementation checklist](IMPLEMENTATION_PROGRESS.md) describe planned
modules and catalog entries, not necessarily import paths. Check the
[API reference](api/api.md) before relying on them in your code.

## Does Axilentra support GPUs or parallel execution?

No. The available backends run on the CPU, without parallel or streaming
execution of their own. The [performance guide](guide/performance.md) explains
how to compare them.

## How do I request a method or report an incorrect result?

Search the [implementation checklist](IMPLEMENTATION_PROGRESS.md) for an
existing catalog ID. If you request a method, include a use case and a
reference for its definition if you have one. If you report an incorrect
result, include a minimal reproducer and the expected and actual results.
Follow the [issue reporting guide](CONTRIBUTION.md#reporting-an-issue).

## What is the license?

Axilentra is distributed under the
[MIT License](https://github.com/MateuszBala/axilentra/blob/main/LICENSE).
NumPy, which Axilentra requires, and other external projects that an adapter
uses retain their own licenses.
