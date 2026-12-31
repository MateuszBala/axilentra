# Dempster–Shafer combination

## Overview

Several sources say something about the same question, and none of them knows the full answer. A
vibration sensor points to the bearing or to a loose part, but cannot say which one. A temperature
sensor points to the bearing or to the electrics. Together, they point to the bearing.

An ordinary probability cannot express "the bearing or a loose part, I do not know which": it must
divide its value between the two. The *Dempster–Shafer theory* lets a source give a part of its
evidence to a *set* of outcomes. *Dempster's rule* combines such sources. It keeps what they have in
common.

The input is a table with one source per row and one column for each set of outcomes. The result has
the combined evidence, two numbers for each set, and the *conflict*, the part of the evidence that was
removed because the sources contradict each other.

The rule is easy to calculate and easy to misuse. It assumes that the sources are *independent* and
completely reliable. If the same evidence is counted twice, the result looks more certain than it is.
The theory section shows both problems with numbers.

You need fractions and the idea of a set. The page explains everything else. The word "evidence" has
its ordinary meaning here. It is not the evidence of a model in [Bayesian model
averaging](bayesian_model_averaging.md).

In Axilentra, the method identifier is `probability.dempster_shafer_combination` and the source catalog
entry is [C0117](../../IMPLEMENTATION_PROGRESS.md#c0117).

## Axilentra usage

With two outcomes, the columns are: the empty set, only the outcome 0, only the outcome 1, and both.

```python
from axilentra.probability import dempster_shafer_combination

result = dempster_shafer_combination([[0, 0.6, 0, 0.4], [0, 0, 0.5, 0.5]])
assert result.masses.round(3).tolist() == [0.0, 0.429, 0.286, 0.286]
assert result.belief.round(3).tolist() == [0.0, 0.429, 0.286, 1.0]
assert result.plausibility.round(3).tolist() == [0.0, 0.714, 0.571, 1.0]
assert round(result.conflict, 3) == 0.3
```

The full signature is `dempster_shafer_combination(masses, *, backend=None)`. See the [API
reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

**Which column belongs to which set?** The outcomes have the numbers 0, 1, 2, and so on. The outcome
$i$ contributes $2^i$ to the number of the column. Add these numbers for all outcomes in the set. For
three outcomes:

| Column | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sum | none | $2^0$ | $2^1$ | $2^0 + 2^1$ | $2^2$ | $2^0 + 2^2$ | $2^1 + 2^2$ | $2^0 + 2^1 + 2^2$ |
| Set | empty | {0} | {1} | {0, 1} | {2} | {0, 2} | {1, 2} | {0, 1, 2} |

Python can do this in both directions:

```python
column = sum(2**outcome for outcome in (0, 2))
outcomes = [outcome for outcome in range(3) if column >> outcome & 1]
assert column == 5
assert outcomes == [0, 2]
```

The results use the same columns. The belief in the outcome $i$ alone is `result.belief[2**i]`, and not
`result.belief[i]`.

**One source.** Give a table with one row to calculate the belief and the plausibility of a single
source. Its masses are returned unchanged.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `masses` | $m_1, \dots, m_n$ | Evidence of the $n$ sources for each set | Table with $n \ge 1$ rows and $2^d$ columns for $d \ge 1$ outcomes. Not negative, column 0 is 0, and each row has the sum 1 | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `result.masses` | $m(A)$ | Combined evidence for exactly this set | Array with $2^d$ numbers from 0 to 1, with the sum 1 | Not applicable |
| `result.belief` | $\text{Bel}(A)$ | Evidence that points to the set and to nothing outside it | As `result.masses`, but the sum is not 1 | Not applicable |
| `result.plausibility` | $\text{Pl}(A)$ | Evidence that does not exclude the set | As `result.belief` | Not applicable |
| `result.conflict` | $K$ | Removed part of the evidence | `float` from 0 to 1 | Not applicable |

## Mathematical formulation

There are $d$ possible outcomes, and exactly one of them is true. The set of all outcomes is $X$. A
source divides the total 1 among the subsets of $X$. Its *mass* $m(A)$ is the part of the evidence that
says "the true outcome is in $A$" and nothing more precise. For every source,

$$
m(A) \ge 0 , \qquad m(\emptyset) = 0 , \qquad \sum_{A \subseteq X} m(A) = 1 .
$$ (ds-masses)

The symbol $\emptyset$ is the empty set. The mass of $X$ is missing knowledge: it says only that one of
the outcomes is true. Two sums describe each set:

$$
\text{Bel}(A) = \sum_{B \subseteq A} m(B) , \qquad
\text{Pl}(A) = \sum_{B \cap A \ne \emptyset} m(B) .
$$ (ds-belief)

In words: the *belief* adds the masses of all sets that lie completely in $A$. The *plausibility* adds
the masses of all sets that have at least one outcome in common with $A$. A set $B$ either touches $A$
or lies completely outside $A$. So the plausibility of $A$ is 1 minus the belief in "not $A$". Sentz and
Ferson give these definitions in the equations (1) to (7) {footcite:p}`sentz-2002`.

*Dempster's rule* combines $n$ sources. For every set $A$ that is not empty,

$$
m(A) = \frac{1}{1 - K} \sum_{B_1 \cap \dots \cap B_n = A} m_1(B_1) \cdots m_n(B_n) , \qquad
K = \sum_{B_1 \cap \dots \cap B_n = \emptyset} m_1(B_1) \cdots m_n(B_n) .
$$ (ds-rule)

In words: take one set from each source, multiply their masses, and give the product to the outcomes
that all these sets have in common. If there are none, the product belongs to the conflict $K$. At the
end, remove the conflict and divide by the rest, so that the sum is 1 again. For two sources, these are
the equations (11) to (13) of Sentz and Ferson.

## Theory and mathematical reasoning

### Why the masses are multiplied

Dempster derives the rule from ordinary probabilities {footcite:p}`dempster-1967` (pages 325 and 336).
Imagine that each source has several possible *readings*. The source $k$ has the reading "the truth is
in $B$" with the probability $m_k(B)$, and all its readings are correct.

- The sources are independent, so the probability of the readings $B_1, \dots, B_n$ together is the
  product $m_1(B_1) \cdots m_n(B_n)$.
- All readings are correct, so the truth belongs to all of these sets, that is, to their intersection.
- An empty intersection contradicts this. Such combinations cannot have occurred. They are removed, and
  the other probabilities are divided by their sum.

These three steps are exactly {eq}`ds-rule`. They also show the assumptions: *independent* sources that
are *always correct*, and a list $X$ that contains the true outcome.

The order of the sources does not matter, because {eq}`ds-rule` treats all of them alike. A source
without any knowledge, $m(X) = 1$, changes nothing, because $B \cap X = B$.

If all masses belong to single outcomes, only equal outcomes have a common part. The rule then
multiplies the probabilities of each outcome and divides by the sum. This is the calculation of Bayes'
rule if all outcomes are equally probable before the sources speak. Otherwise, the two rules differ. For
example, a disease has a frequency of 1%, and two independent tests with this knowledge give it the
probability 0.5 each. Dempster's rule gives 0.5 again. Bayes' rule gives 0.99, because each test alone
has raised the probability from 0.01 to 0.5.

### What belief and plausibility tell

Suppose that someone knows more and divides the mass of each set among the outcomes in this set. This
gives an ordinary probability of $A$. It is at least $\text{Bel}(A)$, because the masses inside $A$ stay
inside. It is at most $\text{Pl}(A)$, because only sets that touch $A$ can contribute. So the two numbers
are the limits of all probabilities that agree with the masses.

- $\text{Bel}(A) = 0$ does not mean "$A$ is false". It means "nothing points only to $A$".
- $\text{Pl}(A) = 0$ means "$A$ is excluded".
- The beliefs of the single outcomes usually do not have the sum 1. The rest is missing knowledge.

These limits follow from the masses. They are not measured frequencies, and they are only as good as
the masses.

### An excluded outcome never returns

For a single outcome $i$, the combined sets contain $i$ only if *every* set $B_k$ contains it. So the
products can be sorted by the source:

$$
\text{Pl}(\{i\}) = \frac{\text{Pl}_1(\{i\}) \cdots \text{Pl}_n(\{i\})}{1 - K} .
$$ (ds-single)

If one factor is 0, the result is 0, whatever the other sources say. Each source has a veto. A veto
needs the plausibility 0. The mass 0 alone is not a veto: a source with $m(X) = 1$ has the mass 0 for
the outcome $i$, but its plausibility is 1.

### Zadeh's example, and how to weaken a source

Two doctors examine a patient. The first believes in meningitis with 0.99 and in a tumor with 0.01. The
second believes in a concussion with 0.99 and in a tumor with 0.01. The rule gives the tumor the belief
1, although both doctors think that it is very unlikely. The example is due to Zadeh; Sentz and Ferson
describe it on page 17.

The calculation is correct. The first doctor has excluded the concussion completely, and the second one
meningitis. If both are always right, only the tumor is left. The input is the problem: nobody is always
right.

The remedy is *discounting*. Multiply all masses of a source by $1 - \alpha$ and add $\alpha$ to the
mass of $X$. The number $\alpha$ is the doubt: the probability that the source is useless and says
nothing about the truth. Then the belief in every set except $X$
is multiplied by $1 - \alpha$, which is the equation (14) of Sentz and Ferson. With the same doubt
about both doctors:

| Doubt $\alpha$ | Conflict $K$ | Belief in the tumor | Belief in meningitis | Belief in a concussion |
| --- | --- | --- | --- | --- |
| 0 | 0.9999 | 1.000 | 0.000 | 0.000 |
| 1% | 0.9800 | 0.015 | 0.490 | 0.490 |
| 10% | 0.8099 | 0.010 | 0.469 | 0.469 |

A doubt of 1% is enough to turn the result around. This also shows how much the result depends on masses
that are nearly 0. Do not read the first row as knowledge.

The rule has been criticized because the result ignores the contradicting evidence (page 16). For this
reason, Axilentra returns the conflict together with the masses. Sentz and Ferson conclude that the rule
might be justified if all sources are reliable and the conflict is small or not relevant for the question
(page 48). They also
describe other rules, which Axilentra does not contain.

### A source that knows nothing, and a source that is wrong

The mass of $X$ means "this source says nothing". It does not mean "this source points to the wrong
outcome". The difference matters. Take a question with two outcomes and sources that are right in only half
of the cases, like the toss of a coin. All of them name the outcome 0. There are two ways to write this
down:

| Equal answers | 1 | 2 | 5 | 10 |
| --- | --- | --- | --- | --- |
| Belief for the row `[0, 0.5, 0, 0.5]`: otherwise it says nothing | 0.5 | 0.75 | 0.969 | 0.999 |
| Belief for the row `[0, 0.5, 0.5, 0]`: otherwise it is wrong | 0.5 | 0.5 | 0.5 | 0.5 |

Ten tosses of a coin prove nothing, so only the second row is right here. Give to $X$ only the part in
which the source is useless, for example because the sensor was switched off.

With more than two outcomes, one rule is enough: **if a source is sometimes wrong, use only single outcomes
for it.** Give each outcome a mass in proportion to how often the source gives this answer when the outcome
is true. For example, take four outcomes and a source that is right in 90% of the cases:

- It names the outcome 0. It says so in 90% of the cases if 0 is true. If it confuses the outcomes equally
  often, it says so in 3.3% of the cases if 1, 2, or 3 is true. The masses are 0.9 and three times 0.033.
- It names the group {0, 1}. It says so in 90% of the cases if 0 or 1 is true, and in 10% if 2 or 3 is true.
  Divided by the sum 2, the masses are 0.45, 0.45, 0.05, and 0.05.

Do not give these parts to sets. The next table shows sources that only guess and all give the same answer.
The first two name the outcome 0 and are right in 25% of the cases. The last two name the group {0, 1} and are
right in 50%:

| Equal answers | 1 | 5 | 10 |
| --- | --- | --- | --- |
| Belief in 0: 0.25 for {0}, and 0.75 for the *set* {1, 2, 3} | 0.25 | 0.0041 | 0.00002 |
| Belief in 0: 0.25 for each single outcome | 0.25 | 0.25 | 0.25 |
| Belief in {0, 1}: 0.5 for the *set* {0, 1}, and 0.25 each for 2 and 3 | 0.5 | 0.941 | 0.998 |
| Belief in {0, 1}: 0.25 for each single outcome | 0.5 | 0.5 | 0.5 |

Guessing proves nothing, so only the rows with single outcomes are right. The reason: Dempster's rule reads
a set as "correct, but not more precise". With single outcomes, the rule is the same as Bayes' rule for
outcomes that are equally probable from the start. If they are not, use Bayes' rule itself.

### The same evidence twice

Let a source give the mass $a$ to one outcome and the rest to $X$. If its row is given $n$ times, the
outcome is without support only if all $n$ readings are $X$, so

$$
\text{Bel} = 1 - (1 - a)^n .
$$ (ds-repeated)

For $a = 0.6$, this is 0.6, 0.84, 0.936, and 0.990 for $n = 1, 2, 3, 5$. Nothing new was learned, but
the belief grows to nearly 1. The conflict stays 0, so nothing warns you.

In practice, the repetition is hidden. Two reports use the same laboratory. Two experts have read the
same article. Two sensors share a cable. Dempster writes that opinions of people with overlapping
experience are not independent sources (page 335). If you suspect this, use only one of the sources, or
combine their data before you choose the masses.

### The conflict does not measure disagreement

A large conflict can arise although all sources say the same. Two identical sources that give 1/4 to
each of four outcomes have the conflict 3/4, because their readings are equal only in one of four cases.
The conflict also grows with the number of sources. The next table repeats one source with 0.5 for the
outcome 0, 0.2 for the outcome 1, and 0.3 for both:

| Equal rows | 1 | 2 | 5 | 20 |
| --- | --- | --- | --- | --- |
| Conflict | 0 | 0.200 | 0.644 | 0.988 |

On the other hand, sources that point to different sets can have the conflict 0, as in the advanced
example. So do not compare the conflict with a fixed limit. To find its reason, leave out one source at a
time and see how the conflict changes.

### Why the cost is $3^d$

With $d$ outcomes, there are $2^d$ sets and $2^d \cdot 2^d = 4^d$ pairs of sets. The function needs
fewer products. Look at one outcome $x$. Let $a_0$ be the masses of the first source for the sets
without $x$, and $a_1$ for the sets with $x$. Let $b_0$ and $b_1$ be the same for the second source. The
intersection contains $x$ only if both sets do. With $\circ$ for the same task without $x$, the results
are

$$
\begin{aligned}
\text{with } x: \quad & a_1 \circ b_1 , \\
\text{without } x: \quad & a_0 \circ (b_0 + b_1) + a_1 \circ b_0 .
\end{aligned}
$$ (ds-three)

These are three smaller tasks instead of four, for every outcome. So $3^d$ products are enough for two
sources. The formula contains no subtraction, so small masses keep their digits, and a mass that must be
0 is exactly 0.

| Outcomes $d$ | Columns $2^d$ | Products $3^d$ | All pairs $4^d$ |
| --- | --- | --- | --- |
| 5 | 32 | 243 | 1,024 |
| 10 | 1,024 | 59,049 | 1,048,576 |
| 14 | 16,384 | 4,782,969 | 268,435,456 |
| 16 | 65,536 | 43,046,721 | 4,294,967,296 |

Every additional outcome makes the calculation about three times longer. Kennes and Smets describe a
way that needs only about $d \, 2^d$ steps {footcite:p}`kennes-1990`. It has to subtract at the end.
Rounding can then leave tiny masses, even negative ones, for sets that must have the mass 0. Axilentra
therefore uses {eq}`ds-three`.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to $n \, 3^d$ for $n$ sources and $d$ outcomes |
| Auxiliary memory | Proportional to $n \, 2^d$, like the input |
| Input dimensions | 2 |
| Processes arrays in bulk | All sets at once, but the sources one after the other |

- **Many outcomes:** if the sources have masses for many sets, use at most about 14 outcomes. If only a
  few sets have a mass, the function skips the empty parts and is much faster. The table itself needs
  $8 \cdot n \cdot 2^d$ bytes.
- **Sum of the masses:** the sum of each row can differ from 1 by at most 0.000001. With two or more
  sources, the division in {eq}`ds-rule` has the same effect as dividing each row by its sum. A larger
  difference raises `ValueError`. If the rest stands for missing knowledge, give it to the last column.
- **Mass of the empty set:** it must be 0, as in Sentz and Ferson. Dempster allows such a mass and
  removes it. Here it raises `ValueError`, because it is often a mistake in the numbering.
- **Complete contradiction:** if $K = 1$, {eq}`ds-rule` divides by 0. The function raises `ValueError`.
  It does the same if the agreement of the sources is below about $10^{-292}$, where double precision
  starts to lose digits.
- **Conflict of exactly 1.0:** the result can have `conflict == 1.0` without an error. The agreement is
  then below about $10^{-16}$, and $1 - K$ cannot be seen in a `float` near 1. The masses are still
  exact to nearly all digits, unless a mass was lost as in the next point.
- **Many sources and extremely small masses:** a combined mass that falls below about $10^{-300}$ after
  some of the sources can become 0. This does no harm if later sources agree. But if 160 sources give an
  outcome the mass 0.01, and 160 later ones give it 0.99, the lost mass would matter. The function checks
  this with {eq}`ds-single` in logarithms. It raises `ValueError` if the plausibility of an outcome would
  be wrong by more than $10^{-9}$. Then give the sources in another order, with contradicting ones next to
  each other.
- **Missing outcomes:** the true outcome must be in the list. If it is not, the result still points to
  an outcome of the list. If you are not sure, add an outcome such as "another cause". This doubles the
  number of columns. Move the mass for missing knowledge to the new last column. Otherwise, each source
  excludes the new outcome.
- **Several true outcomes:** exactly one outcome must be true. If two faults can occur together, add an
  outcome for both, such as "bearing and electrics".
- **Execution:** the calculation runs on the CPU. There is no streaming interface, but you can combine
  the result with a new source later. Then $1 - K$ is the product of the values $1 - K_j$ of the steps.

**Frequent mistakes:**

- *Counting the same evidence twice.* The belief grows, and the function cannot notice it.
- *Passing probabilities of the outcomes instead of masses of the sets.* For four outcomes, the row
  needs 16 numbers, not 4. The function usually notices it, because the column 0 is not 0. But a row such
  as `[0, 0.5, 0.3, 0.2]` is accepted: it is read as two outcomes, and 0.2 belongs to both together.
- *Using probabilities that already contain a common base rate.* If every doctor includes the frequency of
  the disease, the rule counts this frequency once for each doctor.
- *Giving the share of wrong answers to the last column.* The belief then grows with every source, even if
  all of them only guess.
- *Numbering the outcomes from the left.* Some texts, and also Dempster, write "100" for the first of
  three outcomes. In Axilentra, the first outcome has the column 1, not 4. A mistake here gives a wrong
  result without an error.
- *Reading `result.belief[i]` for the outcome $i$.* The right position is `2**i`.
- *Adding beliefs of single outcomes* to get the belief in a set. Read the column of the set instead: it
  also contains the masses that belong to several of its outcomes together.
- *Using the mass 0 for "I do not know".* Missing knowledge belongs to the last column.
- *Reading a small conflict as "the sources are right"*, or a large one as "the rule is wrong".

## When, where, and why to use the method

Use the combination when:

- the sources give their evidence for groups of outcomes and cannot divide it further;
- the sources are independent, and you can say how reliable each one is;
- you want to see what the evidence supports, what is still possible, and what is unknown.

Avoid it, or take care, when:

- the errors of the sources can have a common cause, such as the same data or the same faulty device. No
  setting repairs this;
- a source could be useless, and its masses do not contain this doubt yet. Discount it first, and compare
  several values of the doubt;
- the conflict is large and important for the decision. Report the conflict, look for its reason, and
  do not rely on the combined masses alone;
- every source can give probabilities for the single outcomes. Then ordinary probabilities and Bayes'
  rule are simpler, and they can also use how probable each outcome was beforehand;
- there are many outcomes. You can join outcomes that no source distinguishes. Do not join others: a
  conflict between them disappears. If meningitis and concussion are joined to "no tumor" in Zadeh's
  example, the belief in the tumor falls from 1 to 0.0001 and the conflict from 0.9999 to 0.0198.

If you know limits for the probability of each outcome, and want the limits of an average, use
[interval probability expectation](interval_probability_expectation.md) instead. If several sources give
a range for the same number, use the [interval intersection](interval_intersection.md).

## Illustrations of the theory

```{figure} assets/dempster_shafer_combination_definition.svg
:alt: Two line plots. Left, the belief in the example of the two doctors against the doubt, on a logarithmic axis from 0.001% to 20%. The belief in the tumor falls from 0.83 to 0.01, and the belief in meningitis rises from 0.08 to 0.49 and then falls to 0.44. The lines cross at a doubt of 0.01%. Right, a source is repeated 1 to 20 times. The belief in the outcome 0 rises from 0.5 to nearly 1, and the conflict rises from 0 to 0.99.

Left: a small doubt changes Zadeh's example completely. Right: one source, given several times.
```

On the left, the lines cross at a doubt of only about 0.01%. Each step on the axis to the next label makes
the doubt ten times larger. On the right, no information
is added from one point to the next. Still, both the belief in the outcome 0 and the conflict grow.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/imprecise_probabilities.py).

## Worked practical example

### Problem statement

A parcel is late. It is either still in the warehouse, outcome 0, or in the van, outcome 1. The clerk has
a list that points to the warehouse. The list is right in 60% of the cases, and otherwise it says
nothing. The driver remembers a similar parcel in the van. This is a good hint in 50% of the cases, and
otherwise it says nothing. Where is the parcel? The numbers are constructed for this example.

### Mathematical setup

There are $d = 2$ outcomes, so $2^2 = 4$ columns: empty, {0}, {1}, and {0, 1}. "Says nothing" is a mass
for the set {0, 1}:

- clerk: $m_1(\{0\}) = 3/5$ and $m_1(\{0, 1\}) = 2/5$;
- driver: $m_2(\{1\}) = 1/2$ and $m_2(\{0, 1\}) = 1/2$.

### Step-by-step mathematical solution

*Products.* Multiply each mass of the clerk by each mass of the driver, and find the common outcomes:

| | Driver {1}: 1/2 | Driver {0, 1}: 1/2 |
| --- | --- | --- |
| **Clerk {0}: 3/5** | 3/10, nothing in common | 3/10 for {0} |
| **Clerk {0, 1}: 2/5** | 1/5 for {1} | 1/5 for {0, 1} |

*Conflict.* One product has no common outcome, so $K = 3/10$. The rest is $1 - K = 7/10$.

*Masses.* Divide the other products by $7/10$:

$$
m(\{0\}) = \frac{3}{7} , \qquad m(\{1\}) = \frac{2}{7} , \qquad m(\{0, 1\}) = \frac{2}{7} .
$$

*Belief and plausibility.* By {eq}`ds-belief`, the belief in the warehouse is $3/7 \approx 0.429$, and
its plausibility is $3/7 + 2/7 = 5/7 \approx 0.714$. For the van, they are $2/7 \approx 0.286$ and
$4/7 \approx 0.571$.

*Check.* By {eq}`ds-single`, the plausibility of the warehouse is the product $1 \cdot 1/2$, divided by
$7/10$, which is again $5/7$.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import dempster_shafer_combination

clerk = [0, 0.6, 0, 0.4]
driver = [0, 0, 0.5, 0.5]
result = dempster_shafer_combination([clerk, driver])
for outcome, place in enumerate(["warehouse", "van"]):
    column = 2**outcome
    print(f"{place:9}  {result.belief[column]:.3f} to {result.plausibility[column]:.3f}")
print(f"unknown    {result.masses[-1]:.3f}")
print(f"conflict   {result.conflict:.3f}")

# Compare with the solution above.
assert np.allclose(result.masses, [0, 3 / 7, 2 / 7, 2 / 7])
```

### Results and example visualizations

The program prints:

```text
warehouse  0.429 to 0.714
van        0.286 to 0.571
unknown    0.286
conflict   0.300
```

The numbers agree with the solution above.

```{figure} assets/dempster_shafer_combination_example.svg
:alt: Left, a square is divided into four rectangles. Their widths are the masses of the driver, 0.5 and 0.5, and their heights are the masses of the clerk, 0.6 and 0.4. The rectangle for the clerk's warehouse and the driver's van is gray and marked as conflict, 0.3. The other three are marked warehouse 0.3, van 0.2, and unknown 0.2. Right, two horizontal bars from belief to plausibility: the warehouse from 0.429 to 0.714 and the van from 0.286 to 0.571.

Left: the four products as areas. Right: belief and plausibility after the conflict is removed.
```

**How to read the figure.** On the left, the area of a rectangle is the product of its two masses. The
gray area is removed, and the other areas are enlarged until their sum is 1. On the right, a bar begins
at the belief and ends at the plausibility. The two bars overlap, so the warehouse has more support, but
the question is not decided.

## Advanced example: does the motor need a new bearing?

### Problem statement

A motor makes an unusual noise. There are four explanations: a worn bearing, an imbalance, a problem
with the electrics, or no fault at all. Two sensors and the operator give their evidence:

- the vibration sensor finds a pattern that fits a bearing or an imbalance;
- the temperature sensor finds heat that fits a bearing or the electrics;
- the operator says that the motor has always sounded like this, and is almost sure that there is no
  fault.

*How strong is the evidence for the bearing? And how much does the answer depend on the trust in the
operator?*

The trap is that all numbers look equally objective. The sensors leave much open. The operator is very
sure, and a very sure source has much more influence.

The masses are constructed for this example.

### Mathematical setup

The outcomes are 0 bearing, 1 imbalance, 2 electrics, and 3 no fault, so there are $2^4 = 16$ columns:

| Source | Set | Column | Mass |
| --- | --- | --- | --- |
| Vibration | bearing | 1 | 0.2 |
| Vibration | bearing or imbalance | 3 | 0.6 |
| Vibration | all four | 15 | 0.2 |
| Temperature | bearing or electrics | 5 | 0.7 |
| Temperature | all four | 15 | 0.3 |
| Operator | no fault | 8 | 0.9 |
| Operator | all four | 15 | 0.1 |

Four cases are compared: both sensors; the sensors and the operator; the operator with a doubt of
$\alpha = 1/2$; and, as a mistake, the vibration sensor counted twice.

### Step-by-step mathematical solution

*Both sensors.* The products are:

| | Bearing or electrics: 0.7 | All: 0.3 |
| --- | --- | --- |
| **Bearing: 0.2** | 0.14 for bearing | 0.06 for bearing |
| **Bearing or imbalance: 0.6** | 0.42 for bearing | 0.18 for bearing or imbalance |
| **All: 0.2** | 0.14 for bearing or electrics | 0.06 for all |

No intersection is empty, so $K = 0$. The belief in the bearing is $0.14 + 0.06 + 0.42 = 0.62$. All sets
in the table contain the bearing, so its plausibility is 1. "No fault" is only in the last set and has
the plausibility 0.06.

*With the operator.* The mass 0.9 for "no fault" fits only the set of all outcomes, with the mass 0.06.
All other products with 0.9 are conflict:

$$
K = 0.9 \cdot (1 - 0.06) = 0.846 , \qquad
\text{Bel}(\text{bearing}) = \frac{0.62 \cdot 0.1}{1 - 0.846} = \frac{0.062}{0.154} \approx 0.403 .
$$

*With a doubted operator.* Discounting with $\alpha = 1/2$ gives the masses 0.45 for "no fault" and 0.55
for all. In the same way, $K = 0.45 \cdot 0.94 = 0.423$, and the belief in the bearing is
$0.62 \cdot 0.55 / 0.577 \approx 0.591$.

*Vibration twice.* The two equal rows together give the bearing the mass
$0.2^2 + 2 \cdot 0.2 \cdot (0.6 + 0.2) = 0.36$, and "bearing or imbalance"
$0.6^2 + 2 \cdot 0.6 \cdot 0.2 = 0.60$. The temperature sensor turns 0.7 of the second mass into evidence
for the bearing: $0.36 + 0.60 \cdot 0.7 = 0.78$. The conflict stays 0.

### Reproduction with Python and Axilentra

```python
from axilentra.probability import dempster_shafer_combination

causes = ["bearing", "imbalance", "electrics", "no fault"]
bearing, imbalance, electrics, no_fault = range(4)
everything = (bearing, imbalance, electrics, no_fault)


def describe(statements):
    """Return the row of a source, from a mass for each set of causes."""
    row = [0.0] * 2 ** len(causes)
    for members, mass in statements.items():
        row[sum(2**cause for cause in members)] = mass
    return row


def discount(row, doubt):
    """Move a part of all masses to the set of all causes."""
    weaker = [(1 - doubt) * mass for mass in row]
    weaker[-1] += doubt
    return weaker


vibration = describe({(bearing,): 0.2, (bearing, imbalance): 0.6, everything: 0.2})
temperature = describe({(bearing, electrics): 0.7, everything: 0.3})
operator = describe({(no_fault,): 0.9, everything: 0.1})

cases = {
    "both sensors": [vibration, temperature],
    "and the operator": [vibration, temperature, operator],
    "operator, half trust": [vibration, temperature, discount(operator, 0.5)],
    "vibration twice": [vibration, vibration, temperature],
}
results = {name: dempster_shafer_combination(rows) for name, rows in cases.items()}

print("case                  conflict  bearing         no fault")
for name, result in results.items():
    limits = [
        f"{result.belief[2**cause]:.3f} to {result.plausibility[2**cause]:.3f}"
        for cause in (bearing, no_fault)
    ]
    print(f"{name:20}  {result.conflict:8.3f}  {limits[0]}  {limits[1]}")
```

### Results and example visualizations

The program prints:

```text
case                  conflict  bearing         no fault
both sensors             0.000  0.620 to 1.000  0.000 to 0.060
and the operator         0.846  0.403 to 0.649  0.351 to 0.390
operator, half trust     0.423  0.591 to 0.953  0.047 to 0.104
vibration twice          0.000  0.780 to 1.000  0.000 to 0.012
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/imprecise_probabilities.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/dempster_shafer_combination_data.svg
:alt: Three horizontal bars of the length 1, divided into the masses of each source. Vibration: bearing 0.2, bearing or imbalance 0.6, and all 0.2. Temperature: bearing or electrics 0.7 and all 0.3. Operator: no fault 0.9 and all 0.1. The parts for all causes are light gray.

The masses of the three sources. The light gray parts are missing knowledge.
```

**How to read the figure.** Each bar is the complete evidence of one source. The operator has the
smallest light gray part, so this source admits the least doubt. Neither sensor gives the bearing alone
more than 0.2.

#### Belief and plausibility

```{figure} assets/dempster_shafer_combination_advanced.svg
:alt: Four plots, one for each case, with horizontal bars from belief to plausibility for the four causes. With both sensors, the bearing reaches from 0.62 to 1, and the other causes start at 0 and end at 0.24, 0.20, and 0.06. With the operator, the bearing reaches from 0.40 to 0.65 and no fault from 0.35 to 0.39. With half trust in the operator, the bearing reaches from 0.59 to 0.95 and no fault from 0.05 to 0.10. With the vibration sensor counted twice, the bearing reaches from 0.78 to 1.

Belief, the left end of each bar, and plausibility, the right end, in the four cases.
```

**How to read the figure.** Compare the bar of the bearing in the four plots. A long bar means missing
knowledge, and a short bar means that little is left open. The number above each plot is the
conflict.

**What this means for the motor.**

- Together, the sensors support the bearing with 0.62, although neither of them gave it more than 0.2.
  This is the strength of the method: only the bearing fits both observations.
- With the operator, "no fault" jumps from a plausibility of 0.06 to a belief of 0.35. One very sure
  statement changes the result strongly. The conflict of 0.846 is 0 if the operator is left out, so it
  is the operator who does not fit the sensors.
- With half trust in the operator, the result is close to that of the sensors. So the answer depends on
  a number that no sensor delivers: the reliability of the operator. Find this out before you decide.
- Counting the vibration sensor twice raises the belief to 0.78. It looks like better evidence, and the
  conflict is still 0. Only you can notice this mistake.

**Before you use this with your own data:**

- Write down where the evidence of each source comes from. If several sources use the same data, keep only
  one of them.
- Ask for each source: how often is it useless, and how often is it wrong? Discount it by the first share,
  unless the masses already contain it. For a source that is sometimes wrong, use only single outcomes.
- Repeat the calculation with other doubts and without each source. Report how the result changes.
- Always report the conflict next to the beliefs.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Deciding with incomplete knowledge](../../tutorials/tutorial-18-incomplete-knowledge.md): two sensors that point to
  several faults, a third source that contradicts them, and evidence that is counted twice.

## References and Further Reading

Dempster introduces lower and upper probabilities on page 325 and combines independent sources in
section 5, pages 335 to 338. Sentz and Ferson compare many rules and discuss when each one fits; their
sections 2.1 and 2.2.1 cover this page. Kennes and Smets describe the fast calculation; the sets in their
diagram on page 350 have the same order as the columns here. The saving in {eq}`ds-three` is derived on
this page.

```{footbibliography}
```
