# Registry Relationship Design

This design defines how a future registry is to represent and validate
accepted catalog associations, canonical-name aliases and relationships
between method variants. It completes the design step in the
[0.1.0 roadmap](../ROADMAP.md#010-released-2026-12-29); it does not implement these
future capabilities or a public discovery API.

The current internal registry is empty and already validates canonical IDs
and catalog associations. It does not implement canonical-name aliases,
variant relationships or retired-ID records. See the
[architecture overview](overview.md#registry-delivery) for its actual fields
and the [identifier policy](../METHOD_IDENTIFIER_POLICY.md) for stability
and deprecation requirements.

## Table Of Contents

- [Records and evidence](#records-and-evidence)
- [Illustrative model](#illustrative-model)
- [Validation rules](#validation-rules)
- [Release and lookup behavior](#release-and-lookup-behavior)
- [Implementation and test plan](#implementation-and-test-plan)

## Records and evidence

The future model distinguishes these records:

1. **Canonical method:** a provided method with its canonical ID,
   implementation metadata and zero or more catalog IDs. Catalog IDs identify
   source entries, not alternative canonical names.
2. **Migration alias:** a previously published canonical ID that directly
   identifies the same method under its current canonical ID. Record the
   deprecation release and earliest planned removal release.
3. **Variant relationship:** an unordered association between two distinct
   canonical methods, with an explanation of how their contracts differ.
   This association does not say that the methods are interchangeable or
   prescribe a parent-child hierarchy.
4. **Retired ID:** a historical canonical identifier no longer available for
   lookup. Preserve its former meaning and, when applicable, its successor in
   tracked project records. Its successor need not remain in the active
   registry. A retired ID cannot be assigned a different meaning.

Record the rationale and supporting sources for accepted relationships in
tracked project documentation, not solely in a local audit. Mathematical
equivalence or a variant's meaning requires human or assisted review against
the method contracts and sources; structural validation cannot prove it.
Preliminary audit dispositions and unresolved or planned relationships stay
in the [backlog](../IMPLEMENTATION_PROGRESS.md) until verified. They do not
make a method implemented or callable.

## Illustrative model

The following YAML is a conceptual example, not a supported file format,
schema or product registry. All methods, IDs and relationships are
hypothetical; evidence references and fields required by the current registry
are omitted for clarity.

```yaml
methods:
  - id: statistics.mean
    catalog_ids: [C0001]
  - id: statistics.weighted_mean
    catalog_ids: [C0002]

aliases:
  - id: statistics.old_mean
    target: statistics.mean
    deprecated_in: "0.2.0"
    earliest_removal: "0.4.0"

variants:
  - methods: [statistics.mean, statistics.weighted_mean]
    reason: "The weighted variant accepts weights."

retired_ids:
  - id: statistics.former_mean
    former_meaning: "Arithmetic mean"
```

In this example, the alias denotes the same contract as `statistics.mean`;
the weighted method is a separate contract. The catalog IDs are only
illustrative source associations, not claims about the real catalog.

## Validation rules

Before accepting a future registry configuration:

- Validate canonical and alias ID syntax against the identifier rules.
  Canonical IDs, active aliases and catalog associations must each be unique
  in their applicable namespace. An active alias must not collide with a
  canonical ID or another active alias.
- Require each alias target to be an existing active canonical method, not
  another alias. Reject self-targets and unknown targets. Direct targets
  prevent chains and cycles. If the canonical ID is renamed again, update
  still-active aliases to the new canonical target without shortening their
  required deprecation periods.
- Keep retired records separate from active lookup. Reject any assignment
  that gives a published historical ID a different method meaning, whether
  the ID is proposed as a canonical name or alias.
- Require both ends of a variant relationship to be distinct active
  canonical methods. Reject aliases, unknown methods and duplicate pairs,
  including the same pair in reverse order. Record the contract difference
  and evidence; never infer equivalence from this association.
- Preserve the current catalog rule: one catalog ID may refer to at most one
  method, while one method may have multiple catalog IDs or none. Verify each
  association and record its rationale before registration.
- Reject malformed or inconsistent alias deprecation metadata. Check actual
  release history before removal; comparing version numbers alone cannot
  establish that an intermediate release was published.

Validate a complete registry before exposing it rather than silently dropping,
overwriting or resolving conflicting records. Planned relationships whose
methods are not both implemented remain in the backlog, not as active
registry entries.

## Release and lookup behavior

An active alias resolves to its canonical method during the required
deprecation period. Its release metadata and announcement must follow the
[identifier policy](../METHOD_IDENTIFIER_POLICY.md#deprecation-and-migration).
In the example above, removal in `0.4.0` is permissible only if a release such
as `0.3.0` was actually published after the `0.2.0` deprecation. For `1.0`
and later, apply the policy's major-version and exceptional-action rules.

After removal, lookup must not silently resolve the retired ID, and the
historical record remains reserved independently of any active target. Unknown
IDs must not silently resolve either. The future public lookup interface must
document its exact error and deprecation behavior; this design does not claim
that interface already exists.

## Implementation and test plan

When implementing the relevant registry capabilities, add contract and
regression tests for valid canonical, catalog and alias lookup; direct alias
resolution; variant pairs; and retired records. Include invalid cases for
duplicate IDs, namespace collisions, aliases pointing to aliases or unknown
methods, self-links, reversed duplicate variants, absent method endpoints and
missing required evidence. Test deprecation announcements and removal
against actual release-history fixtures, including a missing intermediate
release and the applicable `1.0` rules.

Test that planned or audit-only entries do not appear as implemented methods,
and that removed or unknown IDs do not resolve. Tests establish structural
and API behavior, not mathematical equivalence. Public lookup and required
canonical-name compatibility aliases are planned for 0.2.0; this document
does not independently schedule implementation of variant relationships.
