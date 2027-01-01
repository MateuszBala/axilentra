```{image} _static/branding/axilentra-logo.svg
:alt: Axilentra
:width: 380px
:align: center
:class: axilentra-hero
```

# Documentation

Axilentra is an open-source project building a unified Python API for
mathematical, scientific, and numerical computing.

**Project status: pre-alpha.** The [statistical methods](api/statistics.md) and the first
[methods for probability and uncertainty](api/probability.md) are available. They

- describe one quantity: averages, quantiles, spread, shape, and density;
- compare samples and measure relations between variables, also with a delay;
- find a simple structure in tables: patterns, noise, wrong readings, groups, and sources;
- estimate curves, limits, and probabilities under a condition;
- approximate a density from a few numbers or from data;
- describe quantities with rare large values by distributions with heavy tails;
- describe how several variables depend on each other, also in extreme situations;
- learn unknown numbers from few data, with a model of your own or for similar groups;
- combine several models, intervals, or sources of evidence, and limit an expected value;
- compare distributions and describe uncertain inputs.

Other methods are planned. Start
with the [user guide](guide/guide.md), work through the
[tutorials](tutorials/tutorials.md),
or see the [roadmap](ROADMAP.md) for planned work.


## Index


```{toctree}
:caption: User guide
:maxdepth: 2

guide/guide.md
```

```{toctree}
:caption: Tutorials
:maxdepth: 2

tutorials/tutorials.md
```

```{toctree}
:caption: API reference
:maxdepth: 2

api/api.md
```

```{toctree}
:caption: Help and terminology
:maxdepth: 1

FAQ.md
glossary.md
Support <https://github.com/MateuszBala/axilentra/blob/main/SUPPORT.md>
```

```{toctree}
:caption: Theory
:maxdepth: 2

theory/theory.md
```



```{toctree}
:caption: Project conventions
:maxdepth: 1

AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md
CODE_REVIEW_CONVENTIONS.md
CODING_CONVENTIONS_PYTHON.md
CODING_CONVENTIONS_SHELL_SCRIPT.md
COMMIT_CONVENTIONS.md
CONTRIBUTION.md
IMPLEMENTATION_CHECKLIST.md
RELEASE_AUDIT_STANDARD.md
TESTING_PYTHON_CONVENTIONS.md
TUTORIALS_CONVENTIONS.md
VECTORIZATION_TESTING.md
VERSION_UPGRADE_CONVENTIONS.md
```

```{toctree}
:caption: Project policies
:maxdepth: 1

API_STABILITY_POLICY.md
SUPPORT_POLICY.md
DEPENDENCY_POLICY.md
METHOD_IDENTIFIER_POLICY.md
NUMERICAL_VALIDATION_STANDARD.md
BENCHMARKING_CONVENTIONS.md
VECTORIZATION_POLICY.md
DOCSTRING_CONVENTIONS.md
Governance <https://github.com/MateuszBala/axilentra/blob/main/GOVERNANCE.md>
```

```{toctree}
:caption: Project development
:maxdepth: 1

AGENT_SKILLS_GUIDE.md
CATALOG_STATUS.md
DEVELOPER_CHEAT_SHEET.md
IMPLEMENTATION_PROGRESS.md
MILESTONES.md
RELEASE_NOTES.md
ROADMAP.md

```

```{toctree}
:caption: ADR
:maxdepth: 2

adr/README.md
```

```{toctree}
:caption: Architecture
:maxdepth: 2

architecture/README.md
```
