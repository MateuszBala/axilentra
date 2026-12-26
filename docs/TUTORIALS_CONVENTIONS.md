# Tutorial Conventions

Tutorials are written for people to read,
and they are the last check that a feature works — a tutorial that stops
running is a bug report about the package, the data, or itself.

## Table Of Contents

- [Where Tutorials Live](#where-tutorials-live)
- [What A Notebook Contains](#what-a-notebook-contains)
- [Tutorial Data](#tutorial-data)
- [When To Add One](#when-to-add-one)
- [The Cycle](#the-cycle)
- [Rules Of Thumb](#rules-of-thumb)

## Where Tutorials Live

Everything is under `tutorials/` in the repository:

```text
tutorials/
├── notebooks/
├── scripts/
├── .gitignore
└── README.md
```

What each part is for:

- **`notebooks/`** contains the notebook template, shared tools, and the index
  for Jupyter tutorials; its README explains how to run and write them.
- **`scripts/`** contains standalone Python tutorials and their index.

## What A Notebook Contains

A tutorial explains itself. Someone who opens it on GitHub, with no environment
and no context, should be able to read it through and know what it did.

The sections, in order — `template.ipynb` carries all of them:

```markdown
# Title Of The Notebook

**Version**: N

**Last modified**: YYYY-MM-DD

**Compatible with axilentra:** X.Y.Z

**Author**: Name Surname

## About

What this notebook is about. What question it answers, not what functions it
calls.

## What will you learn from this notebook

A list of the things a reader will be able to do afterwards.

## Theory

Optional. The definitions and formulas the analysis rests on, written as
mathematics rather than as prose.

## Tutorial

A line of text, then the code that does what the line says, then a word about
the answer where the answer needs one. Repeated until the subject is covered.

## Summary

One to three sentences: what was covered, and what the reader can now do.

## Bibliography

- the sections of the package documentation the notebook used, linked one by one
- the articles and publications behind the physics
- where any additional data or parameters came from

## Changelog

- v1: written.
- v2: what changed, and why.
```

The changelog is filled in whenever the version is raised, and says why the
change was needed — not only what moved.

## Tutorial Data

Do not commit tutorial datasets to the repository. If a notebook needs a
dataset, include a cell that fetches it from its source using an appropriate
Python package. For example, use `pandas` to read a CSV file from a URL or
`scikit-learn` to fetch a dataset from OpenML. Cite the source in the
notebook's bibliography and keep any downloaded files under `.tmp/`.

## When To Add One

A pull request that adds a feature a user will reach for carries the tutorial
that shows it. The tutorial is part of the change, not a follow-up: it is what
proves the feature is usable, and it is written while the reasoning behind the
feature is still fresh.

The one exception is the material written before this convention existed: those
tutorials arrive together, in one pull request covering the features already
released.

## The Cycle

Tutorials are written after the code is reviewed and before the branch is
pushed:

1. build the feature, stage by stage;
2. finish the last stage before the review;
3. have the branch reviewed;
4. apply what the review warrants;
5. write the tutorial;
6. if the tutorial finds a defect or a surprise, fix it and run the notebook
   again — without committing in between, so the two stay one change;
7. commit what writing the tutorial uncovered;
8. commit the tutorial;
9. push;
10. open the pull request;
11. then, for each round of review: apply what it warrants, run the notebooks
    again, and if a regression appears, fix it and run them again before
    committing.

Step 11 is where `make verify` earns its place. Run it from `tutorials/notebooks/`
before every push when worked notebooks exist. It never runs in continuous
integration: executing a notebook needs data that CI does not have, and a green
build that skipped the notebooks would claim more than it knows.

When there are no `notebooks/tutorial-*.ipynb` files, no worked notebooks can be
verified. Record the check as not run rather than passed. The current target
does not handle an empty match: after checking for its environment, it passes
the unmatched pattern to `nbconvert`. Once a worked notebook exists, run the
check as described in the notebook guide.

## Rules Of Thumb

- **Write in English.** An author who drafts in another language has it
  translated before it is published.
- **Keep the outputs in the notebook.** Somebody reading it on GitHub has no
  environment, and a notebook without outputs shows them nothing.
- **Write only under `.tmp/`.** Call
  `tools.paths.output_dir("tutorial-01-example.ipynb")` with the notebook's
  filename or stem; it creates the tutorial's directory on first use.
- **Add a row to the index** in `tutorials/notebooks/notebooks/README.md`. A tutorial
  nobody can find is a tutorial nobody reads.
- **Document each simulation** in its own README.
- **Run every notebook after a change to the package**, even one that needed no
  new test. A release must not go out with a tutorial that no longer runs.
- **Say which version you ran against.** The header states it, and the notebook
  prints what is actually installed beside it, so a reader can see whether the
  two agree.
