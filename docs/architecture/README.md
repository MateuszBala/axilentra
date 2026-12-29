# Architecture

Start with the [architecture overview](overview.md) to see what exists in
the pre-alpha package and how the numerical layers fit together. The
[backend contract](backend_contract.md) states the rules for every backend; it
is not a public extension API.
The [registry relationship design](registry_relationships.md) specifies how
alias, variant and retired-ID records are validated.

The [architecture decision records](../adr/README.md) explain the reasons
for individual choices and distinguish accepted decisions from proposals.

```{toctree}
:maxdepth: 1

overview.md
backend_contract.md
registry_relationships.md
```