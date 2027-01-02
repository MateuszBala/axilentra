# Interval probability expectation

## Overview

A decision has several possible outcomes, and each outcome has a value, such as a profit. If you know the
probabilities, the *expected value* is the average of the values, weighted by the probabilities. But
often you know a probability only roughly: "between 10% and 40%". Then many different probabilities agree
with your knowledge, and each of them gives another expected value. This function finds the smallest and
the largest one.

The input is a value and an interval of probabilities for each outcome. The result is one interval for
the expected value.

A simple idea does not work: you cannot use all lower ends for the first limit and all upper ends for the
second, because probabilities must have the sum 1. If one becomes smaller, another one must grow. The
theory section shows how to respect this rule.

The result is easy to misread. It is not a confidence interval, and its middle is not the best estimate.
And if two decisions depend on the same outcomes, subtracting their results hides which one is better. The
advanced example shows the right way.

You need averages and probabilities. The page explains everything else.

In Axilentra, the method identifier is `probability.interval_probability_expectation` and the source
catalog entry is [C0282](../../IMPLEMENTATION_PROGRESS.md#c0282).

## Axilentra usage

```python
from axilentra.probability import interval_probability_expectation

result = interval_probability_expectation(
    values=[-10, 5, 20], lower=[0.1, 0.3, 0.2], upper=[0.4, 0.6, 0.5]
)
assert (round(result.lower, 12), round(result.upper, 12)) == (2.0, 11.0)
```

The full signature is `interval_probability_expectation(values, lower, upper, *, backend=None)`. See the
[API reference](../../api/probability.md) for accepted types and errors. The function is available from
version 0.5.0 and is part of every installation.

**The probability of an event.** Give the value 1 to the outcomes that belong to the event, and 0 to the
others. Then the expected value is the probability of the event. How probable is one of the first two
outcomes above?

```python
event = interval_probability_expectation([1, 1, 0], [0.1, 0.3, 0.2], [0.4, 0.6, 0.5])
assert (round(event.lower, 12), round(event.upper, 12)) == (0.5, 0.8)
```

The separate ends would give 0.4 to 1.0. The result is narrower, because the third outcome needs at least
0.2 and can take at most 0.5.

## API arguments and mathematical notation

| Python argument or output | Mathematical symbol | Meaning | Domain, shape, or units | Default / effect |
| --- | --- | --- | --- | --- |
| `values` | $v_1, \dots, v_n$ | Value of each outcome | One dimension, $n \ge 1$ finite numbers in any unit | Required |
| `lower` | $l_1, \dots, l_n$ | Lower end of each probability | As many numbers as `values`, at least 0, with a sum of at most 1 | Required |
| `upper` | $u_1, \dots, u_n$ | Upper end of each probability | As many numbers as `values`, at most 1, with $u_i \ge l_i$ and a sum of at least 1 | Required |
| `backend` | Not applicable | Implementation that performs the calculation | `"numpy"` | `None`: `"numpy"` |
| `result.lower` | $E_{\min}$ | Smallest expected value | `float`, unit of `values` | Not applicable |
| `result.upper` | $E_{\max}$ | Largest expected value | As `result.lower` | Not applicable |

## Mathematical formulation

Exactly one of the $n$ outcomes happens. A *distribution* is a list of probabilities
$p = (p_1, \dots, p_n)$ with the sum 1. All distributions that agree with the intervals form the set

$$
M = \left\{ p : \; l_i \le p_i \le u_i \text{ for every } i , \; \sum_{i=1}^{n} p_i = 1 \right\} .
$$ (ip-set)

The results are the limits of the expected value in this set:

$$
E_{\min} = \min_{p \in M} \sum_{i=1}^{n} p_i v_i , \qquad
E_{\max} = \max_{p \in M} \sum_{i=1}^{n} p_i v_i .
$$ (ip-definition)

In words: try every distribution that agrees with the intervals, calculate the ordinary expected value for
each, and note the smallest and the largest one. Moral, Cano, and Gómez-Olmedo describe such sets in
the equation (1) and the text after the equation (3), and the limits of the expected value on pages 10
and 11 {footcite:p}`moral-2023`. The set $M$ is called a *credal set*, and the whole field *imprecise
probability*.

## Theory and mathematical reasoning

### Does any distribution fit?

The set $M$ is not empty exactly if

$$
\sum_{i=1}^{n} l_i \le 1 \le \sum_{i=1}^{n} u_i .
$$ (ip-exists)

*Why it is needed.* If $p$ is in $M$, add up $l_i \le p_i \le u_i$ for all $i$. The sum in the middle is 1.

*Why it is enough.* Start with all probabilities at their lower ends, and move all of them evenly to their
upper ends. The sum grows without jumps from $\sum l_i$ to $\sum u_i$. So it is 1 at some moment. This is
the equation (4) of Moral and others.

If no distribution fits, the data contradict each other, and the function raises `ValueError`. The
[interval intersection](interval_intersection.md) returns `NaN` in such a case instead, because it can
handle many quantities in one call, and one contradiction must not stop the others. Here, one call answers
one question.

### How to find the smallest expected value

Every outcome gets at least its lower end. The rest

$$
r = 1 - \sum_{i=1}^{n} l_i
$$ (ip-rest)

must be divided among the outcomes. For a small expected value, give it to those with the smallest values:

1. Sort the outcomes by their values, the smallest first.
2. Set $p_i = l_i$ for all outcomes.
3. Go through the list. Raise each probability to its upper end, until the rest $r$ is used up. The last
   outcome may get only a part.

For the largest expected value, go through the list from the other end.

*Why nothing can be better.* Let $\lambda$ be the value of the outcome at which the rest is used up.
All outcomes with $v_i < \lambda$ have $p_i = u_i$, and all with $v_i > \lambda$ have $p_i = l_i$. Take
any other distribution $q$ in $M$. The sums of $p$ and $q$ are both 1, so $\sum (q_i - p_i) \lambda = 0$,
and

$$
\sum_{i=1}^{n} q_i v_i - \sum_{i=1}^{n} p_i v_i
= \sum_{i=1}^{n} (q_i - p_i)(v_i - \lambda) \ge 0 .
$$ (ip-proof)

No term is negative. For $v_i < \lambda$, $p_i$ is already at its upper end, so no factor is positive.
For $v_i > \lambda$, $p_i$ is at its lower end, so no factor is negative. For $v_i = \lambda$, the term
is 0. So $q$ cannot give a smaller expected value than $p$. For the largest value, replace every
$v_i$ by $-v_i$.

In the solution, all probabilities except at most one are at an end of their interval. If several outcomes
have the same value, different distributions can give the same limit. For this reason, the function returns
only the limits and not the distributions.

### Ends that no distribution can reach

An interval can contain numbers that are impossible because of the other intervals. The probability of the
outcome $i$ is 1 minus all others, so it always lies between

$$
\max \Big( l_i , \; 1 - \sum_{j \ne i} u_j \Big) \quad \text{and} \quad
\min \Big( u_i , \; 1 - \sum_{j \ne i} l_j \Big) .
$$ (ip-tight)

This is the equation (6) of Moral and others for a single outcome. Take the values 1, 2, 3 with the
intervals $[0, 0.9]$, $[0, 0.9]$, and $[0.5, 0.6]$. The first two probabilities can never exceed 0.5,
because the third one needs 0.5. The function accepts such intervals. The result, $[2, 2.6]$, is the same
as for the shorter intervals $[0, 0.5]$, because {eq}`ip-tight` removes no distribution from $M$.

### If the sum misses 1 only by rounding

The probabilities 0.1, 0.2, and 0.7, stored as `float32`, have a sum that is about $7 \cdot 10^{-9}$ too
small. If you pass them as lower *and* upper ends, strictly speaking no distribution fits.

If the sum of the lower ends is above 1, or the sum of the upper ends below 1, by at most 0.000001, the
function divides these ends by their sum. It uses the quotients as the probabilities, so both ends of the
result are equal:

```python
import numpy as np

shares = np.array([0.1, 0.2, 0.7], dtype=np.float32)
almost = interval_probability_expectation([1, 2, 3], shares, shares)
assert almost.lower == almost.upper
assert abs(almost.lower - 2.6) < 1e-7
```

*Why divide?* The alternative is to give the missing part to one of the outcomes. This could change a rare
outcome completely: a missing part of $6 \cdot 10^{-9}$ is six times as large as the probability
$10^{-9}$ of a rare catastrophe. The division changes every probability by at most about one millionth of
itself. A larger deviation is probably an error in the data, and raises `ValueError`.

### The result is not a confidence interval

A [confidence interval](interval_intersection.md) misses the truth in a known share of the cases. The
result here has no such share. It is certain, *if* the given intervals are certain.

If each of the given intervals is itself a confidence interval with the level 95%, all $n$ of them are
right together with a probability of at least $1 - 0.05 \, n$. For five outcomes, this is only 75%, and
only this level is guaranteed for the result. Use wider intervals from the start: the level $1 - 0.05 / n$ for each
gives 95% together.

### The middle is not the best estimate

Take four outcomes about which nothing is known, with the intervals $[0, 1]$ and the values 0, 0, 0, and 1.
The result is $[0, 1]$ with the middle $1/2$. But if you treat the four outcomes alike, the expected value
is $1/4$. The interval says which expected values are possible. It does not say which one is likely. A
best estimate needs more knowledge, namely a best estimate of the probabilities.

### Do not add or subtract results for the same outcomes

Each end belongs to its own distribution. The best case of one decision and the worst case of another one
can need different distributions, but only one of them is true.

Take two outcomes with the intervals $[0.2, 0.8]$. A bet pays 1 for the first outcome, and another bet pays
1 for the second one. Each bet has the result $[0.2, 0.8]$. Adding the ends gives $[0.4, 1.6]$. But both
bets together always pay exactly 1. The limits $[0.4, 1.6]$ are not wrong, but much too wide.

The right way is to calculate with the *values* first and to call the function once. For two decisions with
the values $v_i$ and $w_i$, pass the differences $v_i - w_i$. If the lower end is above 0, the first
decision has the larger expected value for *every* distribution that agrees with the intervals.

This needs the *same* outcomes with the same unknown probabilities. If two decisions depend on separate
questions that have nothing to do with each other, such as two projects in different markets, the two
distributions are free. Then subtract the opposite ends: the results $[40, 60]$ and $[45, 55]$ give a
difference from $40 - 55 = -15$ to $60 - 45 = 15$. Do not pass the differences of the values in this case,
because the probabilities belong to different outcomes.

The same holds for other quantities. For the expected value of the square, pass the squares. The variance
is not such an average of fixed values, so you cannot build its limits from two results.

## Properties, computational characteristics, and limitations

| Property | Value |
| --- | --- |
| Time | Proportional to $n \log n$ for $n$ outcomes, because of the sorting |
| Auxiliary memory | Proportional to $n$ |
| Input dimensions | 1 |
| Processes arrays in bulk | Yes, all outcomes at once, but only one question per call |

- **Another unit:** if you multiply all values by a positive number and add another number, both ends of
  the result change in the same way.
- **Opposite sign:** if you change the sign of all values, the ends change their sign and their places.
- **Wider intervals:** they never give a narrower result.
- **Known probabilities:** with `lower` equal to `upper`, both ends are the ordinary expected value.
- **Rounding:** each probability is an end of its interval or is rounded only once. So errors do not grow
  with the number of outcomes.
- **Unsuitable numbers:** `NaN` and infinite values raise `ValueError`. So do an end outside 0 to 1, and a
  lower end above its upper end, also if the difference is only a rounding error. The message says how to
  repair it.
- **Execution:** the calculation runs on the CPU. There is no streaming interface.

**Frequent mistakes:**

- *Multiplying each value by its own ends.* For the values $-10, 5, 20$ above, this gives $[1.5, 12]$
  instead of $[2, 11]$. It ignores that the sum of the probabilities must be 1.
- *Subtracting two results to compare two decisions about the same outcomes.* Pass the differences of the
  values.
- *Reading the middle as the best estimate*, or the result as a confidence interval.
- *Giving the outcomes in another order in one of the arguments.* The function cannot notice this. The
  same position must mean the same outcome in `values`, `lower`, and `upper`.
- *Forgetting an outcome.* The function assumes that exactly one of the given outcomes happens. If one is
  missing, its probability is often given to the others without a warning.
- *Letting two outcomes happen together.* Exactly one outcome must happen. Add an outcome for "both".
- *Taking intervals that are too narrow.* The result looks certain, but it is only as good as the
  intervals.

## When, where, and why to use the method

Use the function when:

- experts or small samples give you only a range for each probability;
- you want to know whether a decision depends on what you do not know;
- you need the limits of the probability of an event.

Avoid it, or take care, when:

- the knowledge is about groups of outcomes, such as "the first two together have 0.5". Intervals for
  single outcomes cannot express this. For the values 1, 1, 0, 0 with the probability 0.5 for the first
  two outcomes together, the expected value is exactly 0.5. The intervals $[0, 0.5]$ for each outcome
  give only $[0, 1]$. The [Dempster–Shafer combination](dempster_shafer_combination.md) works with such
  groups;
- you know a good estimate of each probability and its uncertainty. Then a simulation, or the methods of
  Bayesian statistics, can also say which results are likely;
- the intervals are so wide that the result is useless. This is an honest answer: find out more before you
  decide.

## Illustrations of the theory

```{figure} assets/interval_probability_expectation_definition.svg
:alt: Two plots. Left, the probability of the value 20 against the probability of the value minus 10. A shaded area with six corners contains all distributions that agree with the intervals. Parallel dashed lines join points with the same expected value. The corner at the lower right has the smallest expected value, 2, and the corner at the upper left the largest one, 11. Right, the limits of the expected value against the half width of the intervals from 0 to 0.3. The solid lines move from 5 to minus 4 and to 14. The dashed lines, which ignore the sum 1, move a little further apart, to minus 5.5 and 15.5.

Left: all distributions that agree with the data of the simple example. Right: how the result grows with the
width of the intervals.
```

On the left, the third probability is 1 minus the other two, so two axes are enough. The smallest and the
largest expected values are at corners of the area, because the lines of equal expected value are straight
and parallel. On the right, the probabilities are 0.3, 0.4, and 0.3, plus and minus the half width. The
dashed lines show the mistake of using all ends separately.

The figures on this page are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/imprecise_probabilities.py).

## Worked practical example

### Problem statement

A small project can lose 10, earn 5, or earn 20, in thousands. A consultant gives only rough probabilities:
a loss between 10% and 40%, the middle result between 30% and 60%, and the good result between 20% and 50%.
What is the expected profit? The numbers are constructed for this example.

### Mathematical setup

There are $n = 3$ outcomes with $v = (-10, 5, 20)$, $l = (0.1, 0.3, 0.2)$, and $u = (0.4, 0.6, 0.5)$. The
sum of the lower ends is 0.6 and the sum of the upper ends is 1.5, so {eq}`ip-exists` holds.

### Step-by-step mathematical solution

*Rest.* By {eq}`ip-rest`, $r = 1 - 0.6 = 0.4$.

*Smallest expected value.* Begin with the smallest value, $-10$. Its probability can grow by 0.3, from 0.1
to 0.4. The remaining 0.1 goes to the value 5. The value 20 keeps its lower end:

$$
p = (0.4, \; 0.4, \; 0.2) , \qquad E_{\min} = -4 + 2 + 4 = 2 .
$$

*Largest expected value.* Begin with the value 20. Its probability grows by 0.3, from 0.2 to 0.5. The
remaining 0.1 goes to the value 5:

$$
p = (0.1, \; 0.4, \; 0.5) , \qquad E_{\max} = -1 + 2 + 10 = 11 .
$$

So the expected profit is between 2 and 11 thousand. It is positive for every distribution that agrees with
the consultant. A single project can still lose 10.

### Reproduction with Python and Axilentra

```python
from axilentra.probability import interval_probability_expectation

values = [-10, 5, 20]
lower = [0.1, 0.3, 0.2]
upper = [0.4, 0.6, 0.5]
result = interval_probability_expectation(values, lower, upper)
print(f"expected profit: {result.lower:.2f} to {result.upper:.2f}")

# The probability of a profit: the second or the third outcome.
profit = interval_probability_expectation([0, 1, 1], lower, upper)
print(f"probability of a profit: {profit.lower:.2f} to {profit.upper:.2f}")

# Compare with the solution above.
assert abs(result.lower - 2) < 1e-12
assert abs(result.upper - 11) < 1e-12
```

### Results and example visualizations

The program prints:

```text
expected profit: 2.00 to 11.00
probability of a profit: 0.60 to 0.90
```

The numbers agree with the solution above.

```{figure} assets/interval_probability_expectation_example.svg
:alt: Two bar charts with the three outcomes, loss 10, profit 5, and profit 20. Vertical lines show the given intervals. Left, the distribution for the smallest expected value has the probabilities 0.4, 0.4, and 0.2. The loss is at its upper end and the profit 20 at its lower end. Right, the distribution for the largest expected value has the probabilities 0.1, 0.4, and 0.5, with the loss at its lower end and the profit 20 at its upper end.

The dark part of each bar is the lower end, and the light part is the share of the rest.
```

**How to read the figure.** The vertical lines are the intervals of the consultant. On the left, the rest is
given from left to right, and on the right from right to left. In both cases, only the outcome in the middle
is not at an end of its interval.

## Advanced example: how many units to order

### Problem statement

A shop orders a seasonal product once. A unit costs 6 and is sold for 10. Unsold units are thrown away. The
demand is not known. From a few earlier seasons, the owner can only give an interval for the probability of
each demand. *How many units should the shop order?*

In the simple example, one decision was evaluated. Here, several decisions are compared. The trap is that
their results overlap, so it seems that nothing can be said.

The numbers are constructed for this example.

### Mathematical setup

| Demand | 0 | 50 | 100 | 150 | 200 | 250 |
| --- | --- | --- | --- | --- | --- | --- |
| Lower end | 0.02 | 0.10 | 0.20 | 0.15 | 0.05 | 0 |
| Upper end | 0.10 | 0.25 | 0.40 | 0.35 | 0.20 | 0.10 |

For the demand $x_i$ and the order $q$, the shop sells the smaller of the two numbers. The value is the
profit

$$
v_i(q) = 10 \min(x_i, q) - 6 q .
$$ (ip-profit)

Orders between two possible demands need no separate look. For each demand, the profit is a straight line
between these two orders. So for any probabilities, an order in between is never better than both neighbors.

### Step-by-step mathematical solution

*Single results.* For $q = 50$ and $q = 100$, the function gives the intervals $[150, 190]$ and
$[175, 330]$. They overlap between 175 and 190. Subtracting the ends would give
$175 - 190 = -15$ to $330 - 150 = 180$ for the advantage of 100. This looks undecided.

*The difference of the values.* Compare the two orders for each demand. If the demand is at most 50, the
order 100 costs 300 more and sells nothing more. Otherwise, it earns $500 - 300 = 200$ more:

$$
v(100) - v(50) = (-300, \, -300, \, 200, \, 200, \, 200, \, 200) .
$$

So only one number matters: the probability $P$ of a demand of at most 50. The expected difference is
$-300 P + 200 (1 - P) = 200 - 500 P$. It is positive for $P < 0.4$. By the intervals, $P$ is at most
$0.10 + 0.25 = 0.35$ and at least $0.02 + 0.10 = 0.12$. The other outcomes can take the rest in both
cases. So the difference is between $200 - 175 = 25$ and $200 - 60 = 140$.

The order 100 is better than 50 for *every* distribution that agrees with the intervals. The overlap
was misleading: the 190 of the order 50 and the 175 of the order 100 belong to different distributions.

*100 or 150?* In the same way, 150 is better than 100 only if the demand is at least 150 with a probability
above 0.6. The function gives $[0.25, 0.65]$ for this probability. So the data do not decide.

### Reproduction with Python and Axilentra

```python
import numpy as np

from axilentra.probability import interval_probability_expectation

price, cost = 10, 6
demand = np.array([0, 50, 100, 150, 200, 250])
lower = np.array([0.02, 0.10, 0.20, 0.15, 0.05, 0.00])
upper = np.array([0.10, 0.25, 0.40, 0.35, 0.20, 0.10])
orders = [50, 100, 150, 200, 250]


def profit(order):
    return price * np.minimum(demand, order) - cost * order


alone = {
    order: interval_probability_expectation(profit(order), lower, upper) for order in orders
}
advantage = {
    order: interval_probability_expectation(profit(100) - profit(order), lower, upper)
    for order in orders
    if order != 100
}

print("order  expected profit    advantage of 100")
for order in orders:
    line = f"{order:5}  {round(alone[order].lower):5} to {round(alone[order].upper):4}"
    if order in advantage:
        line += f"  {round(advantage[order].lower):7} to {round(advantage[order].upper):3}"
    print(line)

high_demand = interval_probability_expectation(demand >= 150, lower, upper)
print(f"demand of at least 150: {high_demand.lower:.2f} to {high_demand.upper:.2f}")
```

### Results and example visualizations

The program prints:

```text
order  expected profit    advantage of 100
   50    150 to  190       25 to 140
  100    175 to  330
  150      0 to  355      -25 to 175
  200   -275 to  205      125 to 450
  250   -575 to  -45      375 to 750
demand of at least 150: 0.25 to 0.65
```

The [script that draws the
figures](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/probability/assets/imprecise_probabilities.py)
runs this code, so both use the same data.

#### The data

```{figure} assets/interval_probability_expectation_data.svg
:alt: Left, vertical bars from the lower to the upper end of the probability for the demands 0 to 250. The highest bar, for the demand 100, reaches from 0.2 to 0.4. Right, the profit against the demand for the orders 50, 100, 150, and 200. Each line rises until the demand reaches the order and is then flat. Larger orders start lower and end higher.

Left: what the owner knows about the demand. Right: the profit of four orders for each demand.
```

**How to read the figure.** On the left, a longer bar means less knowledge. On the right, look at the two
ends of each line. The order 200 can earn 800, but it loses 1200 if nobody buys. The lines for 50 and 100
cross between the demands 50 and 100: above it, the order 100 is better.

#### Single results and differences

```{figure} assets/interval_probability_expectation_advanced.svg
:alt: Left, horizontal bars with the limits of the expected profit for five orders: 50 from 150 to 190, 100 from 175 to 330, 150 from 0 to 355, 200 from minus 275 to 205, and 250 from minus 575 to minus 45. The bars for 50 to 200 overlap. Right, the advantage of the order 100 over the others: over 50 from 25 to 140, over 150 from minus 25 to 175, over 200 from 125 to 450, and over 250 from 375 to 750. Only the bar for 150 crosses the line at 0.

Left: each order alone. Right: the order 100 compared with the others.
```

**How to read the figure.** On the left, the first four bars overlap, and the figure decides little. On the
right, the dashed line marks "no difference". A bar completely to the right of it means that the order 100
is better in every case. Only the bar for the order 150 crosses the line.

**What this means for the shop.**

- The orders 50, 200, and 250 can be excluded. The order 100 has a larger expected profit for every
  distribution that agrees with the intervals, although the single results of 50 and 200 overlap with it.
- Between 100 and 150, the data do not decide. The order 150 can be better by at most 25, and worse by up
  to 175.
- The useful next question is now clear: is the probability of a demand of at least 150 above 0.6? The
  other probabilities do not matter for this choice.
- If the shop must decide now, the order 100 is the cautious choice: its worst expected profit, 175, is the
  largest of all.

**Before you use this with your own data:**

- Check that the list of outcomes is complete, and that exactly one of them happens.
- Ask where the intervals come from. If they are confidence intervals, choose their level for all outcomes
  together.
- Compare decisions about the same outcomes by the differences of their values, in one call for each pair.
- An expected value is an average over many cases. For a single decision, also look at the worst outcome:
  even the order 100 loses 600 if nobody buys.

## Tutorials

This tutorial uses the method in practice, with a simple and an advanced notebook:

- [Deciding with incomplete knowledge](../../tutorials/tutorial-18-incomplete-knowledge.md): the profit of a
  contract, and orders of spare parts whose limits overlap.

## References and Further Reading

Moral, Cano, and Gómez-Olmedo describe intervals of probabilities on pages 2 and 3, and an extension to
groups of outcomes in the rest of the paper. Take care on pages 10 and 11: the order of the outcomes is
exchanged there between the smallest and the largest expected value. For the values 0 and 1 with the
intervals $[0.2, 0.8]$, their steps give 0.8 as the smallest value, but the distribution $(0.8, 0.2)$ gives
0.2. The proof on this page does not depend on the paper.

```{footbibliography}
```
