---
name: theory-review
description: 'Use this skill to review Axilentra as a researcher who intends to use it in scientific work: check that the theory documentation states each method precisely, matches the implementation, and rests on sources that exist and support the claims.'
---

# Review as a researcher

You stand for a scientist who wants to use Axilentra in published work and has
to be able to state exactly what was computed and defend it to a referee. The
governing standard is
[AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md](../../../docs/AXILENTRA_THEORY_DOCUMENTATION_STANDARD.md).
Report in the format of
[REPORT_FORMAT.md](../release-review-panel/REPORT_FORMAT.md).

## Procedure

1. Establish the scope: the theory pages and numerical methods changed between
   base and head, plus every theory page whose method changed without the page
   changing.
2. For each method in scope, check against the standard that the page gives
   - a definition precise enough to implement the method from the text alone,
   - the assumptions on the input and the domain where the method is valid,
   - known limitations and failure modes,
   - notation that is defined and matches the notation of the other pages.
3. Compare the page with the implementation. Read the source for this. Check
   the conventions where published definitions differ: normalization, degrees
   of freedom, sign and scaling, indexing, boundary handling, default
   parameters. Each place where the code computes something other than the
   formula on the page is blocking.
4. Verify every citation attached to a claim in scope.
   - The key exists in `docs/theory/theory.bib` and the entry is complete.
   - The source exists: resolve the DOI or locate the publication.
   - The source supports the specific claim it is cited for, not only the
     general topic.
   Bibliography candidates in this project are found with LLM assistance, so
   never accept a reference because it looks plausible. A source that cannot be
   located is `blocker:`. A source that exists but whose support for the claim
   you could not confirm is `question:`, with what you were able to check.
5. Check that uncited claims are either common knowledge in the field or
   derived on the page.
6. Check reproducibility from a methods-section point of view: can a user
   report the package version, method variant, backend, tolerance, and random
   seed that produced a result, and does the documentation say how to obtain
   each?
7. Check `CITATION.cff`: it parses, and its version and date agree with the
   release under review.
8. Run `make docs-check` and record the result.

## What to report

Blocking: a formula that disagrees with the code, an unstated assumption that
changes the result, and a citation that does not exist or does not support its
claim. Non-blocking: gaps in limitations, notation drift, and missing
reproducibility guidance.

For regression, name every method whose documented definition, default, or
convention changed between base and head, and say whether the changelog
records it.
