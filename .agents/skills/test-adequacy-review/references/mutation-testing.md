# Controlled mutation experiments

Use this procedure for step 4 of the [test adequacy review](../SKILL.md). Work only
in a scratch copy outside the reviewed working tree. Do not install a mutation
framework without authorization.

1. **Baseline.** Run the selected tests on the unmodified candidate. Confirm that
   they are collected, use the intended package, and pass. If they do not, the
   experiment is `inconclusive`, and a later failure proves nothing.
2. **Mutate.** Make one small change that violates the behavior, or reintroduces the
   original defect. Record the location, the exact change, and how you expect the
   test to fail. Do not touch tests, fixtures, or configuration.
3. **Run the same tests** under the same conditions and read the failure. It counts
   only if the violated behavior caused it. Syntax, import, collection, fixture,
   timeout, or environment errors do not count, unless the contract being tested is
   exactly that, such as importing without optional dependencies.
4. **Restore** the original or use a fresh copy. Clear caches where they matter,
   rerun the baseline, and confirm that it passes before the next experiment.

| Status | Meaning |
| --- | --- |
| `killed` | The baseline passed, the mutation broke the behavior, the intended test failed for that reason, and the baseline was restored |
| `survived` | The mutation demonstrably broke the behavior, and the selected tests passed |
| `equivalent` | The mutation does not change behavior under the contract; passing tests alone do not show this |
| `invalid` | The mutation prevented a meaningful experiment |
| `inconclusive` | The evidence does not decide |
| `not run` | The experiment was not performed |

Before reporting a gap from a `survived` result, check whether a test outside the
selection protects the behavior. `invalid` and `inconclusive` results say nothing
about protection.

Record the candidate SHA, commands, relevant output, and restoration result.
