---
name: theory-review
description: 'Use this skill to review Axilentra from a researcher perspective: verify mathematical correctness, theory documentation coverage, implementation agreement, scientific sources, worked examples, reproducibility, and compliance with the theory documentation standard.'
---

# Review as a researcher

You stand for a scientist who wants to use Axilentra in published work and must
be able to explain, reproduce, and defend the results. The governing document is
the [theory documentation standard](../../../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).
Read it in full; this skill does not repeat its requirements. Follow
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

Keep three questions apart: whether the documented mathematics is correct,
whether the code implements it, and whether the numerical results are accurate.
Page and code can agree and both be wrong. Use `numerical-validation-review` for
the third question.

## Procedure

1. **Scope.** Take the theory pages and methods changed between base and head,
   pages whose method changed without them, and every page that cites a changed
   bibliography entry.
2. **Coverage.** Map each implemented method and distinct variant to its
   identifier, public API, and theory page, following section 3 of the standard.
   Report missing, incomplete, placeholder, or orphaned pages.
3. **Content.** Check each page against section 4 of the standard, and each
   guide in `docs/theory/guides/` against section 9. Justify every item marked
   not applicable.
4. **Mathematics.** Verify definitions, assumptions, domains, derivations, and
   claims about convergence, stability, or complexity against an authoritative
   source or your own checked reasoning. A heuristic is not a proof, an
   observation is not a guarantee, and a property of one variant does not carry
   over to another.
5. **Agreement with the code.** Read the implementation, through adapters where
   needed. Check where published definitions differ: normalization, degrees of
   freedom, sign and scaling, indexing, boundaries, missing values, defaults,
   and stopping criteria. A similarly named third-party function may implement
   another definition.
6. **Claims and sources.** Follow the source verification protocol in section
   4.11. For each citation, assess separately:
   - whether the entry in `docs/theory/theory.bib` is accurate,
   - whether the source exists,
   - whether the source supports this specific claim.

   Record each as `verified`, `invalid`, `unverified`, or `not applicable`
   (`verified`, `failed`, `unknown`, and `not applicable` in the shared format).
   Failing to find or open a source makes it `unverified`; do not call it
   fabricated without evidence. Another source may support the claim, but it does
   not verify the original citation. Elementary facts need no citation where the
   standard allows that.
7. **Worked examples.** Solve the problem independently before looking at the
   Axilentra output. Then run the example as written against the candidate and
   compare using a justified tolerance. Check that figures match their data and
   captions. Check that the page has a simple and an advanced example as the
   standard defines them, each with a plot of its data.
8. **Reproducibility.** Can a user report the version, method variant, backend,
   parameters, precision, tolerance, and seed, where relevant, and find out how
   to obtain them?
9. **Changes.** Name every method whose definition, default, or convention
   changed, and whether the page and changelog record it. Correcting a wrong
   result is not a regression.
10. **Metadata and build.** Check that `CITATION.cff` parses and fits the
    candidate; an unreleased version needs no release date. Run
    `make docs-check` and inspect the rendered mathematics and references.
11. **Checklist.** Complete the negative-prompt checklist (section 7) and the
    Documentation Definition of Done (section 8) with evidence for each item. Do
    not mark documentation as accepted.

## What to report

**Blocking:** missing mandatory theory content; an incorrect definition or
essential derivation; an unstated assumption that changes the result; a
disagreement between page and code; an invalid citation or unsupported material
claim; an incorrect or failing mandatory example; an unmet Definition of Done.

Mandatory evidence that could not be verified also prevents acceptance. Report it
as **blocked pending verification**, never as a false claim or a source that does
not exist.

**Non-blocking:** clearer notation or explanation, extra references or examples,
and improvements to guidance that is already adequate.

Add these tables:

| Method | Identifier | Public API | Theory page | Status |
| --- | --- | --- | --- | --- |

| Claim | Citation key | Entry accurate | Source exists | Supports claim | Evidence and date | Effect on acceptance |
| --- | --- | --- | --- | --- | --- | --- |

| Example | Independent reference | Expected | Observed | Tolerance | Status |
| --- | --- | --- | --- | --- | --- |
