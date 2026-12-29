# Role review report format

Every role review skill reports in this format. The comment prefixes and the
blocking / non-blocking distinction come from
[CODE_REVIEW_CONVENTIONS.md](../../../docs/CODE_REVIEW_CONVENTIONS.md); this
file adds only what a role review needs on top of them.
Write reports in English, following the
[contribution language rule](../../../docs/CONTRIBUTION.md#language-rule).

## Rules for every role

- A role review is read-only. Do not fix what you find, do not push, and do not
  post comments anywhere unless the user asks.
- Scratch work (a clean environment, a throwaway clone, a trial change) happens
  outside the working tree under review and is deleted afterwards.
- Stay inside the context the role allows. When the allowed material does not
  answer a question, that gap is the finding. Do not close it with knowledge
  from outside the allowed material.
- Report what you ran, not what you expect would pass. Never imply that an
  unexecuted step succeeded.
- State uncertainty or missing context instead of presenting an assumption as a
  fact.

## Report structure

1. **Role and scope**: the role, the base and head refs compared, and one line
   on what the review covered. If no release tag exists, say so and name the
   base that was used instead.
2. **Verdict**: one of
   - `blocking`: at least one `blocker:` or `issue:` finding,
   - `non-blocking`: findings exist, none of them blocking,
   - `clear`: no findings. State this explicitly.
3. **Findings**: blocking findings first. Each finding has
   - a prefix: `blocker:`, `issue:`, `question:`, `suggestion:`, `nit:`,
     `thought:`, or `praise:`,
   - a location: file and line, or document and section,
   - evidence: the quoted sentence, or the command and the relevant output,
   - the conditions under which the problem appears,
   - the impact on the person the role stands for,
   - what is missing: the information, rule, test, or change whose absence
     caused the finding. Describe it; do not write the fix.
   Keep confirmed problems apart from questions and missing evidence.
4. **Performed**: what was read and which commands were run, with results.
5. **Limits**: what was not checked, which steps were skipped and why, and
   where the allowed context ended.

## Findings that compare two places

A contradiction is reported as a pair: both locations, both quotations, and why
they cannot both hold. A single location with the remark that it is unclear is
not a contradiction finding.
