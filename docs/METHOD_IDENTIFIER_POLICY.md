# Method Identifier Policy

This policy defines stability and change rules for canonical method
identifiers. The [public discovery interface](api/axilentra.md#experimental-method-discovery)
looks up methods by these identifiers and supports compatibility aliases. The
product registry is currently empty, so no identifier has been published yet.
Examples in this document illustrate naming only and do not claim that the
methods are implemented.

## Table Of Contents

- [Identity and scope](#identity-and-scope)
- [Choosing an identifier](#choosing-an-identifier)
- [Stability and changes](#stability-and-changes)
- [Deprecation and migration](#deprecation-and-migration)
- [Delivery and verification](#delivery-and-verification)

## Identity and scope

A canonical method identifier names a mathematical operation and its
documented semantic contract. It is independent of the Python import path,
the implementation locator and backend selection. Changing code organization,
an implementation or a backend does not by itself require a new identifier
when the method's meaning and contract remain the same.

An identifier is **published** when a release presents it to users as the
canonical identifier of an implemented method. Examples, planned entries and
internal test fixtures are not published method identifiers. The rules below
apply to published identifiers, including when a discovery interface is
experimental; this does not make that interface's signature stable. Internal
unpublished identifiers can change during development.

Source catalog IDs such as `C0001` and `E0001` are separate from canonical
method identifiers. They track source entries and may be associated with an
implemented method; they are not canonical-name aliases. A shared name,
catalog association or preliminary audit disposition alone does not establish
mathematical or contract equivalence.

## Choosing an identifier

Choose a readable, domain-qualified name for the method and document its
definition, variant, assumptions and behavior before publishing it. The
current registry accepts at least two dot-separated lowercase components,
each starting with a letter and otherwise containing lowercase letters,
digits or underscores; for example, `statistics.mean`. This is a naming
example, not a registered product method.

Keep the identity distinct from incidental implementation details. An
implementation replacement or compatible contract extension does not
automatically create a new method. A materially different mathematical
definition or variant with a distinct contract requires a different
canonical identifier. For example, hypothetical `statistics.mean` and
`statistics.weighted_mean` may represent distinct contracts.

## Stability and changes

- Keep a published canonical identifier associated with the same method
  meaning. Do not silently redirect it to a different definition or variant.
- Never reuse a published identifier for a different method, including after
  renaming or removal. Preserve its historical meaning and disposition in
  tracked project documentation.
- Prefer retaining an existing identifier when the implementation, backend or
  Python path changes. Correctness fixes and compatible extensions do not
  automatically require a new ID; document material behavior changes under
  the [API stability policy](API_STABILITY_POLICY.md).
- When an identifier must change, explain why, identify its replacement and
  follow the migration rules below. A rename does not establish equivalence
  unless the old and new identifiers actually refer to the same contract.
- Removing a method also requires a documented deprecation and migration
  plan; do not invent a replacement when none exists. The retired identifier
  remains reserved.

## Deprecation and migration

Announce a published identifier's deprecation, reason, replacement if any, and
earliest removal in the changelog and relevant API documentation. When a
method is renamed without changing its meaning, retain the old identifier as
a compatibility alias to the new canonical identifier during the deprecation
period. Aliases must not silently resolve to a different contract.

For `0.x`, keep the deprecated identifier available in the deprecation release
and in **at least one subsequent released version** before removing it. For
example, if deprecation starts in `0.2.0` and `0.3.0` is an intermediate
release, removal may occur in a later release such as `0.4.0`. For `1.0`
onward, follow the [API deprecation rules](API_STABILITY_POLICY.md#how-deprecations-work),
including their exceptional security or serious correctness provisions.

`axilentra.registry.get_method` resolves an active alias to the current
canonical method and emits `DeprecationWarning`. The warning names the
replacement, the deprecation release, and the earliest removal. An identifier
that was removed raises `UnknownMethodError`, as does an unknown one. A
`catalog_ids` association is not a compatibility alias.

## Delivery and verification

The registry validates collisions, aliases, and reserved historical
identifiers as described in the
[registry relationship design](architecture/registry_relationships.md). When
you rename or remove a published identifier, add the alias or retired record
and test its lookup behavior. Record the canonical ID, verified
catalog relationships and their rationale in tracked project documentation;
unresolved audit entries remain in the backlog, not the registry as
implemented methods.

Follow the [implementation checklist](IMPLEMENTATION_CHECKLIST.md) when
introducing a method, and review identifier changes in the corresponding PR.
Do not treat this policy as an implementation of backend selection or any
numerical method.
