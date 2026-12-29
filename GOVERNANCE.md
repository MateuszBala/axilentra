# Project Governance

## Roles

Axilentra is currently maintained by [Mateusz Jakub Bała](https://github.com/MateuszBala).
The maintainer sets release priorities, reviews or delegates reviews of changes,
and is responsible for merge and release decisions. Anyone may contribute
proposals, code, tests, or documentation under the
[contribution guidelines](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md).

Only the maintainer, or a tool acting with the maintainer's authorization, merges
into `main`. Other contributors propose changes through pull requests to
`develop`. The [branch protection rules](docs/CONTRIBUTION.md#branch-protection)
enforce the technical limits.

The maintainer may invite additional maintainers based on sustained
contributions, sound review judgment, and willingness to take responsibility
for an area. Agree on and document the scope and expected responsibilities
before granting access. This project does not currently have an elected
committee or a formal voting process.

## How decisions are made

- Discuss routine changes in their issue or pull request and keep the
  reasoning with the change.
- For cross-cutting choices, such as a backend contract or an incompatible
  API change, open an [architecture proposal](.github/ISSUE_TEMPLATE/architecture.md).
  Document the context, alternatives, decision, and consequences in an
  [architecture decision record](docs/adr/README.md) when the decision will
  matter beyond the current change.
- Seek agreement through review. If there is no agreement, the maintainer
  makes the decision and records the reasoning, including significant
  trade-offs. Revisit a decision when there is new evidence; supersede an ADR
  rather than erasing the previous decision.

## Escalation

Keep technical disagreements in the relevant issue or pull request unless
the subject is confidential. Use the [Code of Conduct](CODE_OF_CONDUCT.md)
for behavior concerns and the [Security Policy](SECURITY.md) for vulnerabilities.
