---
name: tutorial-authoring
description: 'Use when adding or updating Axilentra notebook or Python-script tutorials, tutorial data, or tutorial indexes.'
---

# Author a tutorial

## Procedure

1. Read the [tutorial conventions](../../../docs/TUTORIALS_CONVENTIONS.md)
   and the relevant tutorial README.
2. Write for a reader who may only view the tutorial on GitHub. State the
   question, learning goals, version, sources, and conclusions.
3. Write a simple and an advanced variant, as the conventions define them, in
   `simple/` and `advanced/`. Plot the data and explain each plot in both.
4. Do not commit datasets. Fetch external data at runtime, cite its source,
   and keep generated files under the tutorial's `.tmp/` directory.
5. Add both variants to the index and document required dependencies. Add their page in
   `docs/tutorials/`, and link it with the theory pages in both directions.
6. Run every affected notebook from a clean state with
   `make -C tutorials/notebooks verify`. Preserve committed outputs and report
   failures rather than hiding them.
