# Hierarchical models, step by step

Three laboratories test the same fertilizer. One finds a small effect, one a medium effect, and one a
large effect. Should you believe each of them, or only their average? A *hierarchical model* does
neither. It lets the laboratories differ, and still lets them learn from each other. The data themselves
say how much.

This guide leads you there in small steps. At the end, you can calculate such a model by hand for three
groups, run `hierarchical_normal_model` on your own table, and say when its answer depends on your
assumptions.

**Who it is for.** You have read [Bayesian sampling, step by step](bayesian_sampling.md), or you know its
ideas. Chapters 1 to 7 of this guide need only its chapters
[3](bayesian_sampling.md#prior-likelihood-and-posterior),
[4](bayesian_sampling.md#continuous-quantities), and
[6](bayesian_sampling.md#averages-of-random-draws): prior, likelihood, posterior, median, the 95% interval,
and the error of an average. Chapters 8 and 9 also need the
[funnel](bayesian_sampling.md#divergent-steps-and-the-funnel) and the
[first model in PyMC](bayesian_sampling.md#a-first-model-in-pymc). Each chapter says what it needs.

**How to read it.** Each chapter uses the earlier ones, so start at the beginning. Calculate the examples
on paper, and solve the exercises before you look at the solutions.

| Chapter | You learn |
| --- | --- |
| [1](#similar-groups-but-not-equal) | to see whether groups differ by more than chance |
| [2](#two-extreme-answers) | two simple answers, and what is wrong with them |
| [3](#pulling-estimates-to-the-mean) | to improve an estimate with the help of the other groups |
| [4](#the-mean-for-a-known-spread) | to find the mean of all groups if you know how much they differ |
| [5](#the-spread-is-unknown-too) | to work without knowing how much they differ |
| [6](#a-prior-for-the-spread) | to run the complete model with Axilentra |
| [7](#few-groups-the-prior-decides) | why few groups need special care |
| [8](#two-ways-to-write-the-same-model) | why such models are hard for a sampler, and what helps |
| [9](#how-the-function-calculates) | what the function does inside, and how to check it |
| [10](#a-complete-study-of-22-trials) | to do a complete study |
| [11](#mistakes-and-limits-of-the-model) | typical mistakes, and the limits of the model |

## Before you start

### The story

A new fertilizer should increase the harvest of potatoes. Three laboratories in three regions test it.
Each one divides every field into two halves and treats only one of them. The difference between the halves
is the additional harvest of this field. The laboratory reports the average of these differences, in
kilograms per 100 square meters. The numbers are invented:

| Laboratory | 1 | 2 | 3 |
| --- | --- | --- | --- |
| Estimate $y$ in kg | 10 | 20 | 30 |
| Standard error $s$ in kg | 5 | 5 | 10 |

The third laboratory had only a few fields, so its result is less precise.

### Notation and code

- $N(m, v)$ is the normal distribution with the mean $m$ and the *variance* $v$, as in the first guide.
  The standard deviation is $\sqrt{v}$.
- The sign $\sim$ means "has the distribution". So $y \sim N(18, 25)$ says that $y$ is random, with the
  mean 18 and the standard deviation 5.
- $\sum$ means "add up for all groups", and $\prod$ means "multiply for all groups".
- $e^x$ is the exponential function, and $\ln$ is the natural logarithm.

All code blocks belong together: a later block uses what an earlier one has defined. You need Axilentra
with the extra `pymc`:

```bash
pip install "axilentra[pymc]"
```

```python
import numpy as np

estimates = np.array([10.0, 20.0, 30.0])  # kg
errors = np.array([5.0, 5.0, 10.0])  # kg
```

(similar-groups-but-not-equal)=

## 1. Similar groups, but not equal

**Goal.** You can say which part of the difference between groups may be chance.

**You need** the normal distribution and the 95% interval, from
[chapter 4 of the first guide](bayesian_sampling.md#continuous-quantities). The error of an average, and the
rule that variances add up, are in [chapter 6](bayesian_sampling.md#averages-of-random-draws) there.

### Estimate and truth

Think of region 1. If its laboratory tested thousands of fields, it would find the *true effect* of the
fertilizer in this region. We write it as $\theta_1$ (the Greek letter theta). The laboratory had only
some fields. So its estimate $y_1 = 10$ differs from $\theta_1$ by chance.

The *standard error* says how large this chance difference typically is. For the average of $n$ values, it
is

$$
s = \frac{\text{standard deviation of the single values}}{\sqrt{n}} .
$$ (hm-standard-error)

Here, each field gives one value: the difference between its two halves.

*By hand.* These differences vary a lot from field to field, say with a standard deviation of 20 kg. With
16 fields, the standard error is $20 / \sqrt{16} = 5$. With only 4 fields, it is $20 / \sqrt{4} = 10$.
This explains the numbers of laboratories 1 and 3.

Written as a formula, for the group number $j$:

$$
y_j \sim N(\theta_j, s_j^2) .
$$ (hm-estimate)

In words: the estimate falls around the true effect, and its typical distance is the standard error. In
95% of all cases, it is at most $1.96 \, s_j$ away.

### Is a difference real?

Laboratories 1 and 2 differ by 10 kg. Both numbers contain chance, so their difference contains the
chance of both. For independent numbers, **the variances add up**, and not the standard errors:

$$
\text{error of the difference} = \sqrt{s_1^2 + s_2^2} = \sqrt{25 + 25} = 7.07 .
$$ (hm-difference)

A difference of 10 with an error of 7.07 is nothing special. It is only $10 / 7.07 = 1.4$ errors. Even if
both true effects were equal, chance alone would often give as much.

You need the same rule if a laboratory compares treated fields with *other* fields that are untreated. Then
its estimate is a difference of two averages. Each one has an error of its own, and their variances add up.

So the truth can lie anywhere between two stories. In the first one, the fertilizer works equally well in
all three regions, and only chance made the numbers different. In the second one, the soils are different,
and so are the true effects.

```{figure} assets/hierarchical_models_labs.svg
:alt: Three points with horizontal bars for the additional harvest. Laboratory 1 at 10 kg with a bar from 0.2 to 19.8, laboratory 2 at 20 kg with a bar from 10.2 to 29.8, and laboratory 3 at 30 kg with a longer bar from 10.4 to 49.6. All three bars share the region between about 10 and 20 kg.

The three estimates with 95% intervals. All bars have a part in common, from 10.4 to 19.8 kg. So the
data do not exclude that the three true effects are equal. They do not prove it either.
```

```python
low, high = estimates - 1.96 * errors, estimates + 1.96 * errors
for number in range(3):
    print(f"laboratory {number + 1}: from {low[number]:.1f} to {high[number]:.1f} kg")
difference_error = np.sqrt(errors[0] ** 2 + errors[1] ** 2)
print(f"error of the difference between 1 and 2: {difference_error:.2f} kg")
```

```text
laboratory 1: from 0.2 to 19.8 kg
laboratory 2: from 10.2 to 29.8 kg
laboratory 3: from 10.4 to 49.6 kg
error of the difference between 1 and 2: 7.07 kg
```

### Exercises

1. Laboratories 1 and 3 differ by 20 kg. Calculate the error of this difference. How many errors is the
   difference?
2. A fourth laboratory has 25 fields, and the differences of single fields have a standard deviation of
   15 kg. What is its standard error?
3. A colleague says: "The errors are 5 and 5, so the error of the difference is 10." What is wrong?

### Solutions

1. $\sqrt{25 + 100} = \sqrt{125} = 11.2$. The difference is $20 / 11.2 = 1.8$ errors. This is more
   suspicious than before, but still below 1.96.
2. $15 / \sqrt{25} = 3$ kg.
3. The variances add up, and not the errors. Both accidents rarely point in the same direction with full
   strength, and often they cancel in part. So the typical error is 7.07, which is smaller than 10.

(two-extreme-answers)=

## 2. Two extreme answers

**Goal.** You can calculate a common mean with weights, and say what is wrong with both simple answers.

**You need** chapter 1.

### Everyone alone

The first answer is: use each estimate as it is. Region 3 gets 30 kg. This treats the laboratories as if
they had nothing in common. But it is the same fertilizer. If two regions find 10 and 20, an effect of 30
in the third one, measured badly, is probably exaggerated.

### All together

The second answer is: there is only one true effect, and all three laboratories measured it. Then the
best estimate is an average. A precise laboratory should count more. You know the right weights from the
[first guide](bayesian_sampling.md#continuous-quantities): one divided by the variance.

$$
w_j = \frac{1}{s_j^2}, \qquad
\text{common mean} = \frac{\sum w_j y_j}{\sum w_j}, \qquad
\text{its error} = \frac{1}{\sqrt{\sum w_j}} .
$$ (hm-common-mean)

*By hand.* The weights are $1/25 = 0.04$, $0.04$, and $1/100 = 0.01$. Their sum is 0.09.

- The common mean is $(0.04 \cdot 10 + 0.04 \cdot 20 + 0.01 \cdot 30) / 0.09 = 1.5 / 0.09 = 16.67$ kg.
- Its error is $1 / \sqrt{0.09} = 3.33$ kg.

The third laboratory has only $0.01 / 0.09 = 1/9$ of the weight.

### What is wrong with both

The common mean says that the effect is 16.67 in *every* region, with an error of only 3.33. If the soils
really differ, this is false, and it is far too certain. The single estimates say that no region tells us
anything about another one. This is also false.

Ask both the question of a farmer in a fourth region: what can I expect? The first answer has nothing to
say. The second one says "16.67, quite surely". An honest answer would use all three results, and would
admit that regions differ.

```{figure} assets/hierarchical_models_extremes.svg
:alt: Two panels with the additional harvest on the vertical axis. Left, each laboratory has its own point and bar at 10, 20, and 30 kg. Right, all three laboratories have the same point at 16.67 kg with the same short bar from 10.1 to 23.2, and the original estimates are shown as small gray crosses.

Two extreme answers. Left: each group alone. Right: one common mean for all. The bars are 95% intervals.
```

```python
weights = 1 / errors**2
common_mean = np.sum(weights * estimates) / np.sum(weights)
common_error = 1 / np.sqrt(np.sum(weights))
print(f"common mean {common_mean:.2f} kg, error {common_error:.2f} kg")
```

```text
common mean 16.67 kg, error 3.33 kg
```

### Exercises

1. Two groups have the estimates 4 and 8 with the errors 1 and 2. Calculate the common mean and its error.
2. Somebody adds a fourth laboratory with the estimate 90 and the error 1000. How does the common mean
   change? You do not need an exact calculation.
3. For which true situation would the common mean be the right answer? For which one would the single
   estimates be right?

### Solutions

1. The weights are 1 and $1/4$. The mean is $(4 + 2) / 1.25 = 4.8$, and the error is $1 / \sqrt{1.25} =
   0.894$.
2. Almost not at all. The new weight is $1/1{,}000{,}000$, and the sum of the others is 0.09.
3. The common mean is right if the true effects are equal. The single estimates are right if the groups
   have nothing to do with each other, so that one never helps to guess another. Most real groups lie in
   between.

(pulling-estimates-to-the-mean)=

## 3. Pulling estimates to the mean

**Goal.** You can improve the estimate of a group by hand, if somebody tells you the mean and the spread of
all groups.

**You need** chapter 2, and how to combine a prior with a measurement, from
[chapter 4 of the first guide](bayesian_sampling.md#continuous-quantities).

### The idea

Imagine that the fertilizer was already tested in hundreds of other regions. From them, we know: the true
effects are 18 kg on average, and they differ from region to region with a standard deviation of 5 kg. Now
laboratory 1 reports 10 kg.

What do we believe about region 1? Before its result, we expected $18 \pm 5$. This is a *prior*. The
laboratory measured $10 \pm 5$. This is a *measurement*. We already know how to combine the two. The
other regions play the role of the prior.

We need two names for the whole family of groups:

- $\mu$ (mu) is the *mean* of the true effects of all possible groups, here 18.
- $\tau$ (tau) is the *spread*: the standard deviation of the true effects, here 5. It says how much
  groups really differ. It has nothing to do with errors of measurement.

As a formula, each true effect is drawn from this family:

$$
\theta_j \sim N(\mu, \tau^2) .
$$ (hm-family)

Together with {eq}`hm-estimate`, we have two steps: nature draws a true effect, and the laboratory
measures it with an error. A model that is built in such levels is called *hierarchical*.

### The formula

The weight of the measurement is $1/s_j^2$, and the weight of the prior is $1/\tau^2$. The share of the
prior in the sum of both is

$$
B_j = \frac{1/\tau^2}{1/s_j^2 + 1/\tau^2} = \frac{s_j^2}{s_j^2 + \tau^2} .
$$ (hm-share)

(For the second form, multiply numerator and denominator by $s_j^2 \tau^2$.) The improved estimate and
its standard deviation are

$$
(1 - B_j) \, y_j + B_j \, \mu, \qquad \tau \sqrt{B_j} .
$$ (hm-effect)

This is equation (5.17) in the book of Gelman and others {footcite:p}`gelman-2013`, written with the share
$B_j$. The estimate moves from $y_j$ toward $\mu$, and $B_j$ is the part of the way. This is called
*shrinkage*, because the distances between the groups shrink.

### By hand

For $\mu = 18$ and $\tau = 5$:

| Laboratory | $y_j$ | $s_j^2$ | $B_j$ | Improved estimate | Its standard deviation |
| --- | --- | --- | --- | --- | --- |
| 1 | 10 | 25 | $25/50 = 0.5$ | $0.5 \cdot 10 + 0.5 \cdot 18 = 14$ | $5 \sqrt{0.5} = 3.54$ |
| 2 | 20 | 25 | $25/50 = 0.5$ | $0.5 \cdot 20 + 0.5 \cdot 18 = 19$ | $5 \sqrt{0.5} = 3.54$ |
| 3 | 30 | 100 | $100/125 = 0.8$ | $0.2 \cdot 30 + 0.8 \cdot 18 = 20.4$ | $5 \sqrt{0.8} = 4.47$ |

Laboratory 3 moves most: from 30 to 20.4. Its own result is imprecise, so the knowledge about other
regions counts more. Look also at the last column. All three numbers are smaller than the errors 5, 5,
and 10. The other groups really add information.

```{figure} assets/hierarchical_models_pull.svg
:alt: Three horizontal arrows, one for each laboratory. They start at the estimates 10, 20, and 30 kg and end at 14, 19, and 20.4 kg. A dashed vertical line marks the mean of 18 kg. The arrow of laboratory 3 is by far the longest.

Each estimate moves toward the mean of 18 kg. The least precise one moves most.
```

### Two limits

The spread decides how far the estimates move:

- If $\tau = 0$, then $B_j = 1$. All groups get the mean. This is the answer "all together".
- If $\tau$ is very large, then $B_j$ is almost 0. All groups keep their estimates. This is the answer
  "everyone alone".

So the two extremes of chapter 2 are the two ends of one scale. The book describes them in the same way
on page 115.

### Does it really help?

Let us test it. The computer invents 100,000 regions. Each one has a true effect from $N(18, 5^2)$, and a
laboratory with the error 5 measures it. Because the computer knows the truth, it can say how wrong each
method is. We take the average of the squared errors. The same is done for laboratories with the error 10.

```python
generator = np.random.default_rng(0)
truth = generator.normal(18, 5, 100_000)
print("error   alone   mean of all   pulled")
for error in (5, 10):
    measured = generator.normal(truth, error)
    share = error**2 / (error**2 + 5**2)
    pulled = (1 - share) * measured + share * 18
    squares = [np.mean((guess - truth) ** 2) for guess in (measured, 18, pulled)]
    print(f"{error:5} {squares[0]:7.0f} {squares[1]:13.0f} {squares[2]:8.1f}")
```

```text
error   alone   mean of all   pulled
    5      25            25     12.5
   10     100            25     20.0
```

The pulled estimates win in both cases. You can also find these numbers without a computer. The average
squared error of an estimate is its variance: $s^2 = 25$ for the measurement alone, $\tau^2 = 25$ for the
mean of all, and $\tau^2 B = 25 \cdot 0.5 = 12.5$ for the combination.

This holds *on average over many regions*. A single region with an unusual effect can become worse.

### Exercises

1. Keep $\mu = 18$, but let $\tau = 10$. Calculate the three improved estimates. Do they move more or less
   than before?
2. Two groups have the estimates 4 and 8 with the errors 1 and 2. Use $\mu = 5$ and $\tau = 2$.
3. A laboratory measures with the error $s = \tau$. Which share of the way does its estimate move?

### Solutions

1. $B = 25/125 = 0.2$, $0.2$, and $100/200 = 0.5$. So the estimates are $0.8 \cdot 10 + 0.2 \cdot 18 =
   11.6$, then $0.8 \cdot 20 + 0.2 \cdot 18 = 19.6$, and $0.5 \cdot 30 + 0.5 \cdot 18 = 24$. They move
   less. If groups differ a lot, one group says little about another.
2. $B = 1/5 = 0.2$ and $4/8 = 0.5$. The estimates are $0.8 \cdot 4 + 0.2 \cdot 5 = 4.2$ and $0.5 \cdot 8 +
   0.5 \cdot 5 = 6.5$.
3. Exactly one half: $B = s^2 / (s^2 + s^2) = 1/2$.

(the-mean-for-a-known-spread)=

## 4. The mean for a known spread

**Goal.** You can estimate the mean $\mu$ of all groups, if you know only the spread $\tau$.

**You need** chapters 2 and 3, and again the rule that variances add up, from chapter 1 or from
[chapter 6 of the first guide](bayesian_sampling.md#averages-of-random-draws).

### The idea

In chapter 3, somebody told us the mean of 18. In reality, we must find it from the three laboratories.

How far is an estimate $y_j$ from $\mu$? There are two reasons for a distance. First, the region is not an
average region: this is the spread $\tau$. Second, the laboratory makes an error: this is $s_j$. Both are
independent, so their variances add up, as in chapter 1:

$$
y_j \sim N(\mu, s_j^2 + \tau^2) .
$$ (hm-marginal)

The true effect $\theta_j$ does not appear in this formula. We have included it in the variance. This
small step is important, and we use it again in chapters 5 and 9.

Now the problem is an old one: three measurements of the same number $\mu$, with known errors. We take the
average with weights from chapter 2. Only the variances are different.

### The formula

Before the data, we treat all values of $\mu$ as equally plausible. Then the posterior of $\mu$ is
$N(\hat\mu, V)$ with

$$
V = \frac{1}{\sum \frac{1}{s_j^2 + \tau^2}}, \qquad
\hat\mu = V \sum \frac{y_j}{s_j^2 + \tau^2} .
$$ (hm-mean)

Here, $\hat\mu$ ("mu hat") is the best estimate of $\mu$, and $V$ is its variance. This is equation (5.20)
in the book {footcite:p}`gelman-2013`.

### By hand

For $\tau = 5$, the variances are $25 + 25 = 50$, again $50$, and $100 + 25 = 125$. So the weights are
0.02, 0.02, and 0.008. Their sum is 0.048.

- $V = 1 / 0.048 = 20.83$, and the standard deviation is $\sqrt{20.83} = 4.56$.
- $\hat\mu = (0.02 \cdot 10 + 0.02 \cdot 20 + 0.008 \cdot 30) / 0.048 = 0.84 / 0.048 = 17.5$.

For $\tau = 0$, the variances are only the $s_j^2$. We get the common mean of chapter 2: 16.67 with the
variance 11.11.

With a larger spread, two things happen. The weights become more equal, because now the differences between
regions dominate, and they are the same for all. So laboratory 3 counts more, and the mean rises. And the
mean becomes less certain: three regions cannot tell us much about all regions if regions differ a lot.

```{figure} assets/hierarchical_models_mean.svg
:alt: The estimate of the mean against the spread from 0 to 30 kg. A blue line rises slowly from 16.7 toward 20 kg. A light band around it, one standard deviation on each side, widens from 13 to 20 kg at the spread 0 to about 2 to 38 kg at the spread 30.

The mean of all groups for each possible spread. The band is one standard deviation on each side. Three
dots mark the values that we calculate by hand.
```

```python
def find_mean(spread):
    """Return the best mean and its variance for a known spread."""
    weights = 1 / (errors**2 + spread**2)
    variance = 1 / np.sum(weights)
    return variance * np.sum(weights * estimates), variance


for spread in (0, 5, 10):
    center, variance = find_mean(spread)
    print(f"spread {spread:2}: mean {center:.2f}, variance {variance:.2f}")
```

```text
spread  0: mean 16.67, variance 11.11
spread  5: mean 17.50, variance 20.83
spread 10: mean 18.57, variance 47.62
```

### The effects again

If you do not know $\mu$, use $\hat\mu$ in equation {eq}`hm-effect`. For laboratory 1 and $\tau = 5$, this
gives $0.5 \cdot 10 + 0.5 \cdot 17.5 = 13.75$. The effect is then less certain than in chapter 3, because
the mean itself is uncertain. Chapter 6 includes this automatically.

### Exercises

1. Calculate $\hat\mu$ and $V$ for $\tau = 10$ by hand.
2. To which number does $\hat\mu$ tend if $\tau$ becomes very large? Explain it without a formula.
3. Calculate the improved estimate of laboratory 1 for $\tau = 10$, with $\hat\mu$ from exercise 1.

### Solutions

1. The variances are 125, 125, and 200, so the weights are 0.008, 0.008, and 0.005, with the sum 0.021.
   Then $V = 1 / 0.021 = 47.6$ and $\hat\mu = (0.08 + 0.16 + 0.15) / 0.021 = 18.57$.
2. To the plain average, $(10 + 20 + 30) / 3 = 20$. If regions differ much more than the laboratories err,
   each laboratory tells us about one region, and each region counts the same.
3. $B_1 = 25 / 125 = 0.2$, so the estimate is $0.8 \cdot 10 + 0.2 \cdot 18.57 = 11.71$.

(the-spread-is-unknown-too)=

## 5. The spread is unknown too

**Goal.** You can find out which spreads fit the data, and average over them instead of choosing one.

**You need** chapter 4, and a posterior on a grid, from
[chapter 3 of the first guide](bayesian_sampling.md#prior-likelihood-and-posterior).

### The idea

Nobody tells us the spread. So we ask the data. For each candidate, we check how well it explains the three
results:

- A spread of 0 says that all effects are equal. Then 10, 20, and 30 are a little too far apart.
- A spread of 100 says that regions differ by about 100 kg. Then it would be strange that the three results
  are so close together.
- Something between fits better.

Each candidate gets a likelihood, and the likelihoods become probabilities. This is the same calculation
as with the grid in the first guide. Only the unknown number is now the spread.

### The formula

Let $v_j = s_j^2 + \tau^2$ be the variance from {eq}`hm-marginal`. Then, apart from a constant factor, the
likelihood of the spread is

$$
L(\tau) = \frac{\sqrt{V}}{\sqrt{v_1 v_2 \cdots v_J}} \; e^{-Q/2}, \qquad
Q = \sum \frac{(y_j - \hat\mu)^2}{v_j} ,
$$ (hm-spread-likelihood)

where $J$ is the number of groups, and $\hat\mu$ and $V$ come from {eq}`hm-mean`. It is equation (5.21)
in the book {footcite:p}`gelman-2013`, without the prior. You do not need to derive it. But each part has a
simple meaning:

- $Q$ measures the *misfit*: how far the results are from the mean, compared with what $\tau$ allows. A
  large misfit makes $e^{-Q/2}$ small. This part prefers a large spread.
- $1 / \sqrt{v_1 v_2 \cdots v_J}$ is the height of the normal curves. A wide curve is low everywhere. So
  this part punishes a spread that is larger than necessary.
- $\sqrt{V}$ says how wide the range of good means is. We do not know $\mu$ either, so a spread that works
  with many means gets more credit.

### By hand

We allow only three values: 0, 5, and 10. Before the data, they are equally plausible.

| $\tau$ | $v_1, v_2, v_3$ | $\hat\mu$ | $V$ | $Q$ | $L(\tau)$ |
| --- | --- | --- | --- | --- | --- |
| 0 | 25, 25, 100 | 16.67 | 11.11 | 4.000 | 0.00180 |
| 5 | 50, 50, 125 | 17.50 | 20.83 | 2.500 | 0.00234 |
| 10 | 125, 125, 200 | 18.57 | 47.62 | 1.257 | 0.00208 |

Here are the details for $\tau = 5$. The distances from 17.5 are $-7.5$, $2.5$, and $12.5$. So

$$
Q = \frac{56.25}{50} + \frac{6.25}{50} + \frac{156.25}{125} = 1.125 + 0.125 + 1.25 = 2.5 .
$$

The product of the variances is $50 \cdot 50 \cdot 125 = 312{,}500$, and its root is 559. Together:

$$
L(5) = \frac{\sqrt{20.83}}{559} \; e^{-1.25} = \frac{4.564}{559} \cdot 0.2865 = 0.00234 .
$$

The sum of the three likelihoods is 0.00623. Divide each one by it:

| $\tau$ | 0 | 5 | 10 |
| --- | --- | --- | --- |
| Probability | 0.290 | 0.376 | 0.334 |

The data prefer 5 a little. But they do not exclude the others. **Three groups say very little about the
spread.** Remember this, because it is the main difficulty of these models.

### Do not choose, average

It is tempting to take the best value, 5, and to continue as if it were true. Then we would forget that 0
and 10 are almost as plausible. The Bayesian way is to keep all of them. Each spread gives its own answer,
and we average the answers with the probabilities.

For laboratory 1, the improved estimates are 16.67 for $\tau = 0$, 13.75 for 5, and 11.71 for 10. You know
all three from chapter 4. So

$$
0.290 \cdot 16.67 + 0.376 \cdot 13.75 + 0.334 \cdot 11.71 = 13.91 .
$$

```{figure} assets/hierarchical_models_three_spreads.svg
:alt: Two panels over the spreads 0, 5, and 10 kg. Left, three bars with the probabilities 0.29, 0.38, and 0.33. Right, the improved estimate of laboratory 1 falls from 16.7 through 13.75 to 11.7 kg, and a dashed line marks the average of 13.9 kg.

Left: how plausible each spread is. Right: the estimate for laboratory 1 that belongs to it. The dashed
line is the average with the probabilities from the left.
```

The next function does the same for any number of candidates. It returns the likelihood, the best mean, and
the variance of the mean for each spread. It works with a table that has a row for each spread and a column
for each group. For this, `[:, np.newaxis]` turns the list of spreads into a column, and NumPy then combines
each spread with each group.

```python
def judge_spreads(estimates, errors, spreads):
    """Return the likelihood of each spread, and the best mean and its variance for it."""
    v = errors**2 + np.asarray(spreads)[:, np.newaxis] ** 2  # a row for each spread
    variance = 1 / np.sum(1 / v, axis=1)
    center = variance * np.sum(estimates / v, axis=1)
    misfit = np.sum((estimates - center[:, np.newaxis]) ** 2 / v, axis=1)
    likelihood = np.sqrt(variance / np.prod(v, axis=1)) * np.exp(-misfit / 2)
    return likelihood, center, variance


spreads = np.array([0, 5, 10])
likelihood, center, _ = judge_spreads(estimates, errors, spreads)
probability = likelihood / np.sum(likelihood)
share = errors[0] ** 2 / (errors[0] ** 2 + spreads**2)
effect = (1 - share) * estimates[0] + share * center
print("likelihood: ", likelihood.round(5))
print("probability:", probability.round(3))
print("laboratory 1:", effect.round(2), f"average {np.sum(probability * effect):.2f}")
```

```text
likelihood:  [0.0018  0.00234 0.00208]
probability: [0.29  0.376 0.334]
laboratory 1: [16.67 13.75 11.71] average 13.91
```

### Exercises

1. Allow only the spreads 5 and 10, again equally plausible. What are their probabilities?
2. Calculate the average of $\hat\mu$ over the three spreads.
3. Why does the misfit $Q$ become smaller and smaller for larger spreads, while the likelihood does not
   grow for ever?

### Solutions

1. The sum is $0.00234 + 0.00208 = 0.00442$. So the probabilities are $0.00234 / 0.00442 = 0.529$ and
   $0.471$.
2. $0.290 \cdot 16.67 + 0.376 \cdot 17.5 + 0.334 \cdot 18.57 = 17.62$.
3. A large spread allows large distances, so nothing looks strange, and $Q$ falls. But it also allows
   results such as $-100$ or 200, which did not happen. The curves become low and wide, and the part $1 /
   \sqrt{v_1 v_2 v_3}$ makes the likelihood fall again.

(a-prior-for-the-spread)=

## 6. A prior for the spread, and eight schools

**Goal.** You can run the complete model with `hierarchical_normal_model` and read its result.

**You need** chapter 5, and median and quantiles from
[chapter 4 of the first guide](bayesian_sampling.md#continuous-quantities).

### Which spreads are possible?

Three values for the spread were enough for a calculation by hand. In reality, every number from 0 upward
is possible. So we need a prior for a positive number. It should

- allow a spread of 0 and small spreads, because groups can be almost equal;
- prefer spreads of a sensible size;
- not forbid large spreads, in case the data demand them.

The *half-Cauchy distribution* does this. Its density is

$$
p(\tau) = \frac{2}{\pi A} \cdot \frac{1}{1 + (\tau / A)^2}, \qquad \tau \ge 0 .
$$ (hm-half-cauchy)

The number $A$ is its *scale*. It has the same unit as the data. What does it mean? The probability of a
spread below $x$ is $\frac{2}{\pi} \arctan(x / A)$, with the angle in radians. For $x = A$, this is
$\frac{2}{\pi} \cdot \frac{\pi}{4} = \frac{1}{2}$. So

- **half of the prior lies below $A$**, and the other half above it;
- about 80% lies below $3A$, because $\frac{2}{\pi} \arctan 3 = 0.795$;
- 10% lies above $6.3 A$. So large spreads are unlikely, but far from impossible.

Is this the usual choice? For about five groups or more, Gelman starts with a prior that treats all spreads
as equally plausible (page 527). Chapter 7 shows what goes wrong with it if there are fewer groups. For
them, and whenever very large spreads should be unlikely, he recommends a family of distributions to which
the half-Cauchy belongs. He calls it a reasonable starting point, with a scale that is "high but not off the
scale" (page 528) {footcite:p}`gelman-2006`. Our function always uses the half-Cauchy distribution, for any
number of groups. Röver and others include it in their review of such priors (section 3.3)
{footcite:p}`rover-2021`.

```{figure} assets/hierarchical_models_prior.svg
:alt: The density of the half-Cauchy distribution with the scale 7.9 kg for spreads from 0 to 50 kg. It starts at its highest point at 0, falls to one half of this height at 7.9, and then forms a long low tail. The area below 7.9 kg is marked with 50 percent, the area from there to 23.7 kg with 30 percent, and the long tail with 20 percent.

The prior for the spread with $A = 7.9$ kg. Half of the area lies left of $A$.
```

### Where does the scale come from?

If you know how much such groups usually differ, use this knowledge, and take a slightly larger number. If
you do not know it, the function calculates $A$ from the data. Its rule is our own choice, and not a law:

$$
A = \sqrt{(\text{median of the } s_j)^2 + T}, \qquad
T = \max\left(0, \; \frac{Q_0 - (J - 1)}{\sum w_j - \sum w_j^2 / \sum w_j}\right) .
$$ (hm-scale)

Here, $w_j = 1/s_j^2$, and $Q_0$ is the misfit for $\tau = 0$. The idea is simple. If all true effects
were equal, the misfit $Q_0$ would be about $J - 1$. A larger misfit suggests that the groups differ. $T$
translates the surplus into a variance. This part is a well-known formula of DerSimonian and Laird (given
by Yang and others on page 2 of the preprint) {footcite:p}`yang-2025`. We add the typical error of a
group, so that $A$ is never 0.

*By hand,* for the three laboratories:

- $Q_0 = 4$, from the table in chapter 5. The surplus is $4 - 2 = 2$.
- $\sum w_j = 0.09$, and $\sum w_j^2 = 0.0016 + 0.0016 + 0.0001 = 0.0033$. So the denominator is $0.09 -
  0.0033 / 0.09 = 0.0533$.
- $T = 2 / 0.0533 = 37.5$. The median of 5, 5, and 10 is 5.
- $A = \sqrt{25 + 37.5} = \sqrt{62.5} = 7.91$ kg.

### The first run

Now everything is ready. The complete model has three lines:

$$
y_j \sim N(\theta_j, s_j^2), \qquad \theta_j \sim N(\mu, \tau^2), \qquad
\tau \sim \text{half-Cauchy}(A) .
$$ (hm-model)

All values of $\mu$ are equally plausible before the data. The function returns draws from the posterior,
as in the first guide.

```python
from axilentra.probability import hierarchical_normal_model

labs = hierarchical_normal_model(estimates, errors, 8000)
print(f"scale of the prior: {labs.spread_scale:.3f} kg")
print("shapes:", labs.mean.shape, labs.spread.shape, labs.effects.shape)
print(f"mean of all regions: {labs.mean.mean():.1f} kg")
print(f"spread, median:      {np.median(labs.spread):.1f} kg")
print("effects of the three regions:", *(f"{value:.1f}" for value in labs.effects.mean(axis=0)))
print("more than 400 independent draws:", labs.effective_size > 400)
```

```text
scale of the prior: 7.906 kg
shapes: (8000,) (8000,) (8000, 3)
mean of all regions: 17.8 kg
spread, median:      5.4 kg
effects of the three regions: 13.5 18.7 21.2
more than 400 independent draws: True
```

Your numbers can differ slightly, because the draws are random. This is what the fields mean:

| Field | Content |
| --- | --- |
| `mean` | draws of $\mu$, one number for each draw |
| `spread` | draws of $\tau$ |
| `effects` | draws of $\theta_1, \dots, \theta_J$: a row for each draw, a column for each group |
| `spread_scale` | the scale $A$ that was used |
| `effective_size` | how many independent draws the draws are worth, see [chapter 7 of the first guide](bayesian_sampling.md#markov-chains) |

One row of all arrays belongs together: it is one complete story that fits the data.

Compare the effects with the calculation by hand. With three candidates for the spread, we found 13.91 for
laboratory 1. With all possible spreads, it is 13.5.

### The famous example: eight schools

In eight American schools, pupils took a course that should improve their result in a test. Each school
was a separate experiment. The data are from the book, table 5.2 on page 120 {footcite:p}`gelman-2013`:

| School | A | B | C | D | E | F | G | H |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Effect in points | 28 | 8 | −3 | 7 | −1 | 1 | 18 | 12 |
| Standard error | 15 | 10 | 16 | 11 | 9 | 11 | 10 | 18 |

Did the course in school A really bring 28 points? The errors are large. The common mean is 7.69 with the
error 4.07. And the misfit is $Q_0 = 4.7$, which is less than $J - 1 = 7$. So the eight results do not
differ more than chance alone would allow. Therefore, $T = 0$, and the scale is the median error: $A =
11$.

```python
school_estimates = np.array([28.0, 8.0, -3.0, 7.0, -1.0, 1.0, 18.0, 12.0])
school_errors = np.array([15.0, 10.0, 16.0, 11.0, 9.0, 11.0, 10.0, 18.0])

schools = hierarchical_normal_model(school_estimates, school_errors, 8000)
print(f"scale {schools.spread_scale:.1f}, mean {schools.mean.mean():.1f} points")
print(f"spread, median: {np.median(schools.spread):.1f} points")
print("school  estimate  improved")
for name, before, after in zip("ABCDEFGH", school_estimates, schools.effects.mean(axis=0)):
    print(f"{name:>6} {before:9.0f}  {after:.1f}")
above = np.mean(schools.effects[:, 0] > 28)
print(f"probability that the effect in A is above 28: {above:.2f}")
```

```text
scale 11.0, mean 7.8 points
spread, median: 4.0 points
school  estimate  improved
     A        28  10.2
     B         8  7.9
     C        -3  6.6
     D         7  7.5
     E        -1  5.7
     F         1  6.5
     G        18  9.8
     H        12  8.3
probability that the effect in A is above 28: 0.02
```

```{figure} assets/hierarchical_models_schools.svg
:alt: Eight horizontal arrows for the schools A to H. They start at the estimates between -3 and 28 points and end between about 6 and 10 points, close to a dashed line at 7.8 points. The arrow of school A is the longest one, from 28 to 10.

From the estimate of each school to its improved estimate. The dashed line is the mean of all schools.
```

The eight estimates range from −3 to 28. The improved ones range only from 6 to 10. School A falls from 28
to 10. The probability that its true effect is above 28 is only about 2%. If you take the estimate of
school A alone, this probability is 50%.

### Exercises

1. Why does school A not keep its 28 points?
2. School H has the estimate 12, and its error is 18. School G has 18 with the error 10. Which one moves a
   larger *share* of its way to the mean? Explain it without a calculation.
3. What is the probability that school A is really better than school C? Use `schools.effects`.
4. Calculate the default scale $A$ for two groups with the estimates 10 and 12, and both errors 1.

### Solutions

1. Its error is 15, so 28 is not precise. The seven other schools suggest effects near 8. And among eight
   results, the largest one is usually a lucky one. So most of the surplus is probably chance.
2. School H. Its error is larger, so its own result counts less. For every spread, $B = s^2 / (s^2 +
   \tau^2)$ is larger for $s = 18$ than for $s = 10$.
3. `np.mean(schools.effects[:, 0] > schools.effects[:, 2])` gives about 0.65. The estimates differ by 31
   points, but it is far from certain that A is better.
4. The common mean is 11, so $Q_0 = 1 + 1 = 2$. The surplus is $2 - 1 = 1$. The denominator is $2 - 2/2 =
   1$. So $T = 1$, and $A = \sqrt{1 + 1} = 1.41$.

(few-groups-the-prior-decides)=

## 7. Few groups: the prior decides

**Goal.** You can check how much your result depends on the scale $A$, and you know why two or three
groups are difficult.

**You need** chapters 5 and 6.

### The exact distribution on a grid

Random draws are not good for a comparison of small differences. But chapter 5 gave us a formula for the
spread. So we use a fine grid with 20,001 spreads, from almost 0 to extremely large ones. Each grid point
is larger than the previous one by the same factor, so small spreads get small steps, and large ones get
large steps. Because the steps are not equal, we multiply each density by the width of its step.

```python
def find_spread(estimates, errors, scale):
    """Return a grid of spreads and the posterior probability of each one."""
    smallest = min(scale, np.min(errors)) / 1e4
    spreads = np.geomspace(smallest, np.max(errors) * 1e5, 20_001)  # equal factors
    likelihood, _, _ = judge_spreads(estimates, errors, spreads)
    prior = 1 / (1 + (spreads / scale) ** 2)
    weight = prior * likelihood * np.gradient(spreads)  # times the width of each step
    return spreads, weight / np.sum(weight)


def find_quantile(values, probability, share):
    """Return the value below which a share of the probability lies."""
    below = np.cumsum(probability) - probability / 2  # half of each step lies below its point
    return np.interp(share, below, values)


grid, chance = find_spread(estimates, errors, 7.906)
print(f"three laboratories: median of the spread {find_quantile(grid, chance, 0.5):.2f} kg")
```

```text
three laboratories: median of the spread 5.59 kg
```

The draws in chapter 6 gave 5.4, which is nearly the same. So the grid and the sampler agree.

### Change the scale and look

Now we double the scale again and again, and watch the median of the spread and the improved estimate of
the first group.

```python
def describe(estimates, errors, scale):
    """Return the median of the spread and the average effect of the first group."""
    grid, chance = find_spread(estimates, errors, scale)
    _, center, _ = judge_spreads(estimates, errors, grid)
    share = errors[0] ** 2 / (errors[0] ** 2 + grid**2)
    effect = np.sum(chance * ((1 - share) * estimates[0] + share * center))
    return find_quantile(grid, chance, 0.5), effect


print("eight schools            three laboratories")
print("scale  spread  school A  scale  spread  laboratory 1")
for factor in (0.5, 1, 2, 4):
    first = describe(school_estimates, school_errors, 11 * factor)
    second = describe(estimates, errors, 7.906 * factor)
    left = f"{11 * factor:5.1f} {first[0]:7.2f} {first[1]:9.1f}"
    print(left, f"{7.906 * factor:6.1f} {second[0]:7.2f} {second[1]:13.1f}")
```

```text
eight schools            three laboratories
scale  spread  school A  scale  spread  laboratory 1
  5.5    2.92       9.4    4.0    3.57          14.3
 11.0    3.95      10.2    7.9    5.59          13.5
 22.0    4.69      10.9   15.8    7.84          12.8
 44.0    5.06      11.2   31.6   10.09          12.3
```

For the eight schools, the scale grows by a factor of 8, and the median of the spread grows by a factor of
1.7. For the three laboratories, it grows by a factor of 2.8, and there is no end in sight. With few groups,
the prior decides a large part of the answer.

This is not a mistake of the method. Three groups contain little information about the spread, so
something else must fill the gap. But you should know it, and say it in your report.

### Why not simply "all spreads are equally plausible"?

This prior is called *flat*. It seems to be neutral. Look at very large spreads to see the problem. If
$\tau$ is much larger than all errors, then each $v_j$ is almost $\tau^2$. So

$$
\frac{1}{\sqrt{v_1 \cdots v_J}} \approx \frac{1}{\tau^J}, \qquad \sqrt{V} \approx \frac{\tau}{\sqrt{J}},
\qquad \text{and} \qquad L(\tau) \approx \frac{\text{constant}}{\tau^{J - 1}} .
$$ (hm-tail)

For two groups, this is $1 / \tau$. We use a known result without a proof: the area below $1/\tau$ between
$a$ and $b$ is $\ln b - \ln a$. *By hand:* how much area is there between 1 and 2? It is $\ln 2 - \ln 1 =
0.693$. Between 2 and 4? It is $\ln 4 - \ln 2 = 0.693$ again. And between 4 and 8, the same. Each
doubling adds the same area, without end. So the total is infinite, and no probability can be calculated.
With a flat prior and two groups, **there is no posterior**.

With three groups, the tail is $1 / \tau^2$. The area is finite, but the tail is still very long. The
half-Cauchy prior adds another factor of about $1 / \tau^2$. Then the tails are $1/\tau^3$ for two groups
and $1/\tau^4$ for three.

Gelman shows this with the first three of the eight schools (pages 524 and 525)
{footcite:p}`gelman-2006`. We repeat the calculation with our grid. An infinite scale makes the prior
equal to 1 everywhere, so it is flat.

```python
first_three = school_estimates[:3], school_errors[:3]
print("schools  prior              median  97.5%")
for name, data in (("three  ", first_three), ("eight  ", (school_estimates, school_errors))):
    for prior, scale in (("flat              ", np.inf), ("half-Cauchy, A=25 ", 25)):
        grid, chance = find_spread(*data, scale)
        half, high = (find_quantile(grid, chance, share) for share in (0.5, 0.975))
        print(f"{name}  {prior} {half:6.1f} {high:6.0f}")
```

```text
schools  prior              median  97.5%
three    flat                 23.0    571
three    half-Cauchy, A=25    10.9     58
eight    flat                  5.2     21
eight    half-Cauchy, A=25     4.8     18
```

```{figure} assets/hierarchical_models_few_groups.svg
:alt: Two panels with the posterior density of the spread from 0 to 80 points. Left, three schools. The curve for the flat prior starts low and has a long tail that is still clearly above 0 at 80. The curve for the half-Cauchy prior with the scale 25 starts twice as high and falls much faster. Right, eight schools. Both curves are close together and almost 0 beyond 30.

The posterior of the spread with two priors. With three schools, the prior matters a lot. With eight, both
curves are similar.
```

With three schools and the flat prior, the result allows spreads of more than 500 points. But all results
of this test lie between 200 and 800 points, so this makes no sense. With eight schools, both priors give
similar answers.

### One useless group must not decide

A fourth laboratory reports 20 kg with the error 1000 kg. This result is worthless, so nothing should
change. What does our rule for $A$ do? *By hand:*

- The errors are now 5, 5, 10, and 1000. Their median is the middle between 5 and 10, so 7.5 instead of 5.
- The new weight is $1/1000^2$, which is almost 0. So $Q_0 = 4$ and the denominator 0.0533 stay the same. But
  there are four groups now, so the surplus is $4 - 3 = 1$ instead of 2. Therefore, $T = 1/0.0533 = 18.75$
  instead of 37.5.
- $A = \sqrt{7.5^2 + 18.75} = \sqrt{75} = 8.66$.

One part grows and the other one falls, and $A$ changes only from 7.9 to 8.7. A rule that uses the average
of the squared errors would give about 500. Then the prior would allow enormous spreads, and the mean of
all regions would become very uncertain.

The next function calculates the 95% interval for the mean. For each spread, $\mu$ has a normal
distribution from chapter 4. For a number $x$, we ask for the chance that $\mu$ is below $x$. This chance is
called the *distribution function*, and `stats.norm.cdf` calculates it. We average it over all spreads, and
look for the two $x$ at which the average is 2.5% and 97.5%.

```python
from scipy import stats


def find_mean_interval(estimates, errors, scale):
    """Return the ends of the 95% interval for the mean of all groups."""
    grid, chance = find_spread(estimates, errors, scale)
    _, center, variance = judge_spreads(estimates, errors, grid)
    values = np.linspace(-200, 200, 401)
    below = [np.sum(chance * stats.norm.cdf(x, center, np.sqrt(variance))) for x in values]
    return np.interp([0.025, 0.975], below, values)


four_estimates, four_errors = np.append(estimates, 20), np.append(errors, 1000)
for name, data, scale in (
    ("three laboratories", (estimates, errors), 7.906),
    ("four, scale 8.7   ", (four_estimates, four_errors), 8.66),
    ("four, scale 500   ", (four_estimates, four_errors), 500),
):
    low, high = find_mean_interval(*data, scale)
    print(f"{name} from {low:.0f} to {high:.0f} kg")
```

```text
three laboratories from 5 to 33 kg
four, scale 8.7    from 5 to 33 kg
four, scale 500    from -39 to 79 kg
```

### What to do with few groups

- Use medians and intervals. With two groups, the tail is so long that the standard deviation of the
  spread and of the mean does not even exist.
- Repeat the calculation with half and with twice the scale. If your conclusion changes, say so.
- Use what you know. If regions have never differed by more than about 10 kg, then `spread_scale=10` is a
  better choice than any rule.

### Exercises

1. Is there a posterior for two groups and a flat prior? And for two groups and the half-Cauchy prior?
2. Calculate the area of $1/\tau^2$ between 1 and 2, between 2 and 4, and between 4 and 8. The area between
   $a$ and $b$ is $1/a - 1/b$. What is the difference from $1/\tau$?
3. You have results from two hospitals. Which field of the result is most in danger of being
   misunderstood?

### Solutions

1. With the flat prior, no: each doubling of $\tau$ adds the same area, so the total is infinite. With the
   half-Cauchy prior, yes: the tail is $1/\tau^3$, and its area is finite.
2. $1 - 1/2 = 0.5$, then $0.25$, then $0.125$. Each doubling adds only half as much as the one before. So
   the total stays finite: it approaches 1.
3. The `spread`. Two hospitals say almost nothing about how much hospitals differ. The answer comes
   mostly from the prior. Say which scale you used, and show the interval.

(two-ways-to-write-the-same-model)=

## 8. Two ways to write the same model

**Goal.** You can explain why a hierarchical model can be hard for a sampler, and write it in the form that
fits your data.

**You need** chapter 3, and from the first guide
[chapter 12](bayesian_sampling.md#divergent-steps-and-the-funnel) about the funnel and
[chapter 13](bayesian_sampling.md#a-first-model-in-pymc) about PyMC.

### The funnel is back

Until now, the function did all the work. If your model is a little different, you must write it yourself
in PyMC. Then you meet a difficulty that is typical of hierarchical models.

Think of one effect $\theta_1$ and the spread $\tau$. If $\tau = 10$, the effect can be anywhere within
about 10 points of the mean. If $\tau = 0.1$, it must be within about 0.1 points. So the possible region is
wide for large spreads, and extremely narrow for small ones. This is the funnel from the first guide. A
step that is good for the wide part is much too long for the neck. The sampler then gives divergent steps,
or it does not enter the neck at all.

### The other form

There is a second way to say the same thing. Draw a number $z_j$ from $N(0, 1)$, multiply it by the
spread, and add the mean:

$$
\theta_j = \mu + \tau z_j, \qquad z_j \sim N(0, 1) .
$$ (hm-non-centered)

*By hand,* for $\mu = 18$ and $\tau = 5$: the values $z = -1$, 0, and 2 give the effects 13, 18, and 28.

This is exactly the same model, because $\tau z_j$ has the standard deviation $\tau$. But now the sampler
moves $z_j$, and not $\theta_j$. And $z_j$ has the same width of about 1 for *every* spread. The funnel has
disappeared. The two forms have names:

- The *centered* form draws the effects $\theta_j$ directly.
- The *non-centered* form draws the $z_j$ and calculates the effects from them.

```{figure} assets/hierarchical_models_forms.svg
:alt: Two scatter plots of the same posterior draws for eight schools, with the spread on a logarithmic vertical axis from 0.1 to 50 points. Left, the horizontal axis is the effect in school A minus the mean. The cloud is about 40 points wide at the top and becomes a narrow vertical line below a spread of 1. Right, the horizontal axis is z for school A. The cloud has the same width from top to bottom.

The same draws for school A in both forms. Left: the distance of the effect from the mean, with a narrow
neck at small spreads. Right: $z$ has almost the same width everywhere.
```

### Try it

The function below writes the model in both forms. The line with `pm.Flat` says that all values of the
mean are equally plausible. `solve` returns the draws also if the sampler failed, because we want to
look at them.

```python
import warnings

import pymc as pm

from axilentra.errors import ConvergenceError
from axilentra.probability import no_u_turn_sampling


def write_model(estimates, errors, form):
    """Write the hierarchical model in one of the two forms."""
    with pm.Model() as model:
        mean = pm.Flat("mean")
        spread = pm.HalfCauchy("spread", 11)
        if form == "centered":
            effects = pm.Normal("effects", mean, spread, shape=len(estimates))
        else:
            z = pm.Normal("z", 0, 1, shape=len(estimates))
            effects = pm.Deterministic("effects", mean + spread * z)
        pm.Normal("estimates", effects, errors, observed=estimates)
    return model


def solve(model):
    """Return the draws, whether they are good or not."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # we look at the numbers ourselves
        try:
            return no_u_turn_sampling(model, 500)
        except ConvergenceError as error:
            return error.result


def find_smallest_size(sample):
    """Return the effective size of the variable with the worst draws."""
    return min(np.min(size) for size in sample.effective_sizes.values())


centered = solve(write_model(school_estimates, school_errors, "centered"))
other = solve(write_model(school_estimates, school_errors, "non-centered"))
print("more than 10 divergent steps, centered:    ", centered.divergences.sum() > 10)
print("more than 10 divergent steps, non-centered:", other.divergences.sum() > 10)
ratio = find_smallest_size(other) / find_smallest_size(centered)
print("non-centered draws are worth at least 3 times more:", ratio > 3)
```

```text
more than 10 divergent steps, centered:     True
more than 10 divergent steps, non-centered: False
non-centered draws are worth at least 3 times more: True
```

We print only comparisons, because the exact counts change from run to run. In eight runs with different
seeds, the centered form had between 27 and 205 divergent steps, and its 2,000 draws were worth between 4
and 159 independent ones. The non-centered form had at most 2 divergent steps, and its draws were worth
more than 650. Even 2 divergent steps are a reason for a second run with a larger `target_accept`.

### Is the second form always better?

No. Suppose that the same eight schools had tested many more pupils, so that all errors are five times
smaller.

```python
precise_errors = school_errors / 5
centered = solve(write_model(school_estimates, precise_errors, "centered"))
other = solve(write_model(school_estimates, precise_errors, "non-centered"))
ratio = find_smallest_size(centered) / find_smallest_size(other)
print("precise data: centered draws are worth at least 1.5 times more:", ratio > 1.5)
```

```text
precise data: centered draws are worth at least 1.5 times more: True
```

Now the centered form wins. Why? With precise data, each effect $\theta_j$ is almost known, and the spread
is clearly not 0. So the sampler never comes near the neck of the funnel. But $z_j = (\theta_j - \mu) /
\tau$ is not known: if $\mu$ or $\tau$ changes a little, all $z_j$ must change with it. The sampler has to
move along a narrow diagonal path.

Papaspiliopoulos and others describe this balance. They write that neither form is the best one in
general, and that one form works well where the other one fails (page 5 of the preprint)
{footcite:p}`papaspiliopoulos-2007`. A rule of thumb:

| Your data | Better form |
| --- | --- |
| Errors are as large as the spread, or larger | non-centered |
| Errors are much smaller than the spread | centered |

### The same trick for the mean

`hierarchical_normal_model` uses a similar trick for $\mu$. Chapter 4 showed that the mean becomes less
certain if the spread grows. This is another funnel. So the function does not draw $\mu$ in kilograms. It
draws it in units of

$$
\sqrt{s_\text{min}^2 + \tau^2} ,
$$ (hm-unit)

where $s_\text{min}$ is the smallest error. *By hand,* for the three laboratories, the unit is $\sqrt{25 +
25} = 7.07$ kg for $\tau = 5$, and $\sqrt{25 + 2500} = 50.2$ kg for $\tau = 50$. So the unit grows
together with the uncertainty, and the width in this unit stays nearly the same. The result is
translated back into kilograms. You do not notice any of this.

### Exercises

1. Let $\mu = 8$ and $\tau = 4$. Which effects belong to $z = -2$, $0.5$, and 1? Which $z$ belongs to the
   effect 28?
2. A factory has 12 machines. Each one was measured so often that the errors are 50 times smaller than the
   differences between machines. Which form do you choose?
3. A colleague has divergent steps in a centered model. He removes the divergent draws and uses the
   rest. Why is this wrong?

### Solutions

1. $8 - 8 = 0$, $8 + 2 = 10$, and $8 + 4 = 12$. For 28: $z = (28 - 8) / 4 = 5$.
2. The centered one. The effects are almost known, and the spread is far from 0.
3. Divergent steps are a signal that the sampler does not get into the neck, so small spreads are
   missing. Removing some draws does not bring them back. Use a larger `target_accept` first. If this does
   not help, write the model in the other form.

(how-the-function-calculates)=

## 9. How the function calculates

**Goal.** You can rebuild `hierarchical_normal_model` in a few lines, and check a sampler against an exact
calculation.

**You need** chapters 3, 4, 5, and 8.

### First two numbers, then the effects

For the eight schools, the model has ten unknown numbers: the mean, the spread, and eight effects. But in
chapter 4, we found a formula without the effects:

$$
y_j \sim N(\mu, s_j^2 + \tau^2) .
$$

So we can work in two steps.

- **Step 1.** Draw only $\mu$ and $\tau$, with this short model. There are two unknown numbers, for 8
  schools and also for 800. This is the work of PyMC.
- **Step 2.** For each pair of $\mu$ and $\tau$, draw the effects. Chapter 3 tells us their distribution
  exactly: it is normal, with the mean $(1 - B_j) y_j + B_j \mu$ and the standard deviation $\tau
  \sqrt{B_j}$. No sampler is needed, only normal random numbers.

The funnel between the spread and the effects cannot cause trouble, because PyMC never sees the effects.

### One row by hand

Suppose that PyMC has drawn $\tau = 5$ and $\mu = 18$ for the three laboratories. From the table in
chapter 3, the effect of laboratory 1 has the distribution $N(14, 12.5)$, so its standard deviation is
3.54. We draw a number from $N(0, 1)$ and get, for example, 0.6. Then

$$
\theta_1 = 14 + 3.54 \cdot 0.6 = 16.1 .
$$

Do the same for laboratories 2 and 3. Now one row is complete: $\mu$, $\tau$, and three effects that belong
together. For the next row, take the next pair from PyMC. This repetition is the average over all spreads
from chapter 5. Nobody has to choose one.

### In code

`pm.math.sqrt` is a square root that PyMC understands. A `target_accept` of 0.99 makes small and careful
steps. The function does the same.

```python
with pm.Model() as two_numbers:
    mean = pm.Flat("mean")
    spread = pm.HalfCauchy("spread", 7.906)
    pm.Normal("estimates", mean, pm.math.sqrt(errors**2 + spread**2), observed=estimates)

sample = no_u_turn_sampling(two_numbers, 2000, target_accept=0.99)
means, spreads = sample.draws["mean"].ravel(), sample.draws["spread"].ravel()

share = errors**2 / (errors**2 + spreads[:, np.newaxis] ** 2)
noise = np.random.default_rng(1).standard_normal((len(means), 3))
effects = (1 - share) * estimates + share * means[:, np.newaxis]
effects += spreads[:, np.newaxis] * np.sqrt(share) * noise

grid, chance = find_spread(estimates, errors, 7.906)
_, center, _ = judge_spreads(estimates, errors, grid)
exact_share = errors**2 / (errors**2 + grid[:, np.newaxis] ** 2)
exact_effects = chance @ ((1 - exact_share) * estimates + exact_share * center[:, np.newaxis])

print("              spread  effects")
for name, middle, average in (
    ("our own model", np.median(spreads), effects.mean(axis=0)),
    ("the function ", np.median(labs.spread), labs.effects.mean(axis=0)),
    ("exact        ", find_quantile(grid, chance, 0.5), exact_effects),
):
    print(f"{name} {middle:6.1f} ", *(f"{value:.1f}" for value in average))
```

```text
              spread  effects
our own model    5.6  13.5 18.6 21.4
the function     5.4  13.5 18.7 21.2
exact            5.6  13.5 18.7 21.3
```

All three agree. The last row comes from the grid and uses no random numbers at all. An *independent*
check of this kind is worth a lot: two programs with the same mistake would also agree with each other, but
here the methods are different.

```{figure} assets/hierarchical_models_check.svg
:alt: Histogram of 8,000 draws of the spread for three laboratories from 0 to 40 kg, with a curve of the exact density on top. The bars follow the curve closely. The density is highest at small spreads and falls to almost 0 at 40 kg.

The draws of the spread from the function, and the exact density from the grid.
```

### The function checks itself

The function makes this comparison in every call. It calculates the exact distribution of the spread with a
similar grid, and compares it with the draws. If a part is missing, you get a `ConvergenceWarning`. If a
large part is missing, or if the chains disagree clearly, you get a `ConvergenceError`. It also checks
R-hat, the effective size, and divergent steps, as in
[chapter 11 of the first guide](bayesian_sampling.md#do-the-chains-agree).

The comparison covers only the spread. And no check can tell you whether the model fits the real world.

### Exercises

1. PyMC has drawn $\tau = 5$ and $\mu = 18$. From which distribution do you draw the effect of laboratory 3?
   Which effect belongs to the random number $-1$?
2. How many unknown numbers does PyMC draw for 300 groups, in the centered form and in the form of this
   chapter?
3. Why is it wrong to draw the effects for the *median* of $\tau$ and $\mu$ only?

### Solutions

1. From $N(20.4, 20)$, because $\tau^2 B_3 = 25 \cdot 0.8 = 20$. The standard deviation is 4.47. So the
   effect is $20.4 - 4.47 = 15.9$.
2. In the centered form, 302: the mean, the spread, and 300 effects. In this chapter, only 2.
3. Then we pretend to know both numbers. The effects would look too certain. This is the mistake "choose
   instead of average" from chapter 5.

(a-complete-study-of-22-trials)=

## 10. A complete study of 22 trials

**Goal.** You can go the whole way from raw counts to a conclusion.

**You need** chapters 1 to 7. This chapter connects them.

### The question

Beta-blockers are drugs that calm the heart. Do they save lives after a heart attack? In 22 clinical
trials, patients were assigned by chance to a group with the drug or to a *control group* without it. The
book reports how many patients died (table 5.4 on page 124) {footcite:p}`gelman-2013`. We have three
questions:

- What is the average effect of the drug?
- Do the trials really differ?
- What can we expect in a new trial?

### Step 1: one number for each trial

We need an estimate and a standard error for each trial. The *odds* of an event are its probability divided
by the probability of the opposite. If 1 of 5 patients dies, the odds are 1 to 4, or 0.25. The effect of
the drug is the ratio of the odds with the drug to the odds without it. A ratio below 1 is good. We take
its logarithm, because then "no effect" is 0, and the distribution is close to a normal one (pages 124 and
125):

$$
y = \ln \frac{a_1}{n_1 - a_1} - \ln \frac{a_0}{n_0 - a_0}, \qquad
s = \sqrt{\frac{1}{a_1} + \frac{1}{n_1 - a_1} + \frac{1}{a_0} + \frac{1}{n_0 - a_0}} .
$$ (hm-log-odds)

Here, $a_1$ of $n_1$ patients died with the drug, and $a_0$ of $n_0$ without it.

*By hand,* for trial 7: 98 of 945 patients died with the drug, and 152 of 939 without it.

- The odds are $98 / 847 = 0.1157$ and $152 / 787 = 0.1931$.
- $y = \ln 0.1157 - \ln 0.1931 = -2.157 + 1.644 = -0.512$.
- $s = \sqrt{1/98 + 1/847 + 1/152 + 1/787} = \sqrt{0.01923} = 0.139$.

```python
deaths_control = np.array(
    [3, 14, 11, 127, 27, 6, 152, 48, 37, 188, 52, 47, 16, 45, 31, 38, 12, 6, 3, 40, 43, 39]
)
control = np.array(
    [39, 116, 93, 1520, 365, 52, 939, 471, 282, 1921, 583]
    + [266, 293, 883, 147, 213, 122, 154, 134, 218, 364, 674]
)
deaths_drug = np.array(
    [3, 7, 5, 102, 28, 4, 98, 60, 25, 138, 64, 45, 9, 57, 25, 33, 28, 8, 6, 32, 27, 22]
)
drug = np.array(
    [38, 114, 69, 1533, 355, 59, 945, 632, 278, 1916, 873]
    + [263, 291, 858, 154, 207, 251, 151, 174, 209, 391, 680]
)

log_ratios = np.log(deaths_drug / (drug - deaths_drug))
log_ratios -= np.log(deaths_control / (control - deaths_control))
trial_errors = np.sqrt(
    1 / deaths_drug
    + 1 / (drug - deaths_drug)
    + 1 / deaths_control
    + 1 / (control - deaths_control)
)
print("trial 7:", log_ratios[6].round(3), trial_errors[6].round(3))
print("trials with a negative estimate:", np.sum(log_ratios < 0), "of", len(log_ratios))
distance = np.abs(log_ratios) / trial_errors
print("trials more than 1.96 errors away from 0:", np.sum(distance > 1.96))
```

```text
trial 7: -0.512 0.139
trials with a negative estimate: 16 of 22
trials more than 1.96 errors away from 0: 4
```

### Step 2: look at the data

Most trials point in the right direction. But only few of them are convincing alone. The errors range from
0.117 to 0.850, so some trials are seven times more precise than others. The figure below shows all of
them.

### Step 3: the two extremes

```python
weights = 1 / trial_errors**2
common = np.sum(weights * log_ratios) / np.sum(weights)
print(f"common mean {common:.3f}, error {1 / np.sqrt(np.sum(weights)):.3f}")
misfit = np.sum(weights * (log_ratios - common) ** 2)
print(f"misfit {misfit:.1f}, expected about {len(weights) - 1} for equal effects")
```

```text
common mean -0.260, error 0.050
misfit 23.3, expected about 21 for equal effects
```

The misfit is a little larger than 21, but this is nothing special. Even if all true effects were equal,
chance alone would give such a misfit or a larger one in about one of three cases. So the data do not prove
that the trials differ. They do not exclude it either. If the trials do differ, the error of the common mean
is too small. The next model takes both possibilities into account.

### Step 4: the model

```python
trials = hierarchical_normal_model(log_ratios, trial_errors, 8000)
new_trial = trials.mean + trials.spread * np.random.default_rng(2).standard_normal(8000)

print(f"scale of the prior: {trials.spread_scale:.2f}")
print(f"mean effect:  {trials.mean.mean():.2f}, standard deviation {trials.mean.std():.2f}")
print(f"spread, median: {np.median(trials.spread):.2f}")
print(f"probability that the mean is below 0: {np.mean(trials.mean < 0):.3f}")
print(f"probability that a new effect is below 0: {np.mean(new_trial < 0):.2f}")
print(f"trial 14: estimate {log_ratios[13]:.2f}, improved {trials.effects[:, 13].mean():.2f}")
```

```text
scale of the prior: 0.28
mean effect:  -0.25, standard deviation 0.06
spread, median: 0.11
probability that the mean is below 0: 1.000
probability that a new effect is below 0: 0.95
trial 14: estimate 0.28, improved -0.12
```

```{figure} assets/hierarchical_models_trials.svg
:alt: The logarithm of the odds ratio for 22 trials, one in each row. Gray points with long gray bars show the estimates, which range from -0.74 to 0.44. Blue points with short blue bars show the improved effects, which all lie between -0.35 and -0.12. A dashed line marks the mean at -0.25, and a solid line marks 0.

Gray: the estimates with their 95% intervals. Blue: the improved effects. Trials with long bars move
close to the mean.
```

### Step 5: the answers

**The average effect.** The mean is about −0.25. Translate it back: $e^{-0.25} = 0.78$, so the drug lowers
the odds of dying by about 22%. What does this mean for a patient? If 10 of 100 patients die without the
drug, the odds are $10 / 90 = 0.111$. With the drug, they are $0.111 \cdot 0.78 = 0.087$. This is a
probability of $0.087 / 1.087 = 8\%$. So about 2 of 100 patients are saved.

**The differences.** The spread is about 0.1. It is smaller than the mean effect, so the trials agree
quite well.

**A new trial.** The effect in a new, similar trial is $\mu + \tau z$ with a new random $z$. The line
`new_trial` in the code does this for each draw. It is below 0 with a probability of about 95%. This is
less than for the mean, because the new trial can differ from the average. Remember the farmer in the fourth
region: this is the honest answer to his question.

**Trial 14.** Its estimate was positive, 0.28, as if the drug did harm. The model moves it to about −0.1.
The other 21 trials and the error of 0.205 say: this was probably bad luck.

### Step 6: does the prior matter?

```python
print("scale  spread  trial 1")
for factor in (0.5, 1, 2, 4):
    scale = trials.spread_scale * factor
    middle, first = describe(log_ratios, trial_errors, scale)
    print(f"{scale:5.2f} {middle:7.3f} {first:8.3f}")
```

```text
scale  spread  trial 1
 0.14   0.089   -0.246
 0.28   0.110   -0.242
 0.57   0.120   -0.240
 1.14   0.124   -0.240
```

With 22 trials, the scale can grow by a factor of 8, and the answer stays almost the same. Compare this with
the three laboratories in chapter 7. Here, the data decide.

### Exercises

1. Calculate $y$ and $s$ for trial 1 by hand: 3 of 38 patients died with the drug, and 3 of 39 without it.
2. Why can the common mean with its error of 0.05 be too certain?
3. In which trial does the estimate move most? Find it with the program, and explain it.
4. The improved effects of all 22 trials are negative. Does this prove that the drug works in every trial?

### Solutions

1. The odds are $3/35$ and $3/36$. Their ratio is $36/35$, so $y = \ln(36/35) = 0.028$. And $s = \sqrt{1/3 +
   1/35 + 1/3 + 1/36} = \sqrt{0.723} = 0.850$.
2. It takes for granted that all trials have the same true effect. The data do not prove this. If there is a
   spread between trials, the error is larger. The hierarchical model considers all spreads that fit the
   data, and gives a standard deviation of about 0.06 for the mean.
3. `np.argmax(np.abs(trials.effects.mean(axis=0) - log_ratios))` gives 18. Python counts from 0, so this is
   trial 19. Only 3 and 6 patients died, so its error is 0.717. Its estimate of 0.44 means almost nothing.
4. No. These are averages over the draws. For trial 14, the draws also contain positive effects. Look at
   `np.mean(trials.effects[:, 13] > 0)`: it is about 0.2.

(mistakes-and-limits-of-the-model)=

## 11. Mistakes and limits of the model

**Goal.** You can find the typical mistakes in your own analysis, and say when this model is the wrong
one.

**You need** chapters 3, 6, and 7.

### Three mistakes with numbers

**Mistake 1: the standard deviation instead of the standard error.** In chapter 1, the differences of
single fields had a standard deviation of 20 kg in all three laboratories. The standard errors are 5, 5,
and 10 kg, because the numbers of fields were 16, 16, and 4. If you enter 20 three times, two things go
wrong. First, for $\tau = 5$, the share of the mean is $B_1 = 400 / 425 = 0.94$ and not 0.5. The function
believes that each laboratory knows almost nothing. Second, it no longer knows that laboratory 3 had fewer
fields. So this laboratory counts as much as the others, and the mean of all regions rises to 20 kg.

**Mistake 2: a scale in another unit.** You expect a spread of about 8 kg, but you enter it in tons:
`spread_scale=0.008`. The prior then says that regions are practically equal. The data of three laboratories
cannot overrule it. All regions get nearly the same effect. This is the answer "all together" from
chapter 2, and often no warning appears, because the calculation itself is right. If the scale is even
smaller, the function can also stop with a `ConvergenceError` that names the scale.

**Mistake 3: one group is really different.** The model assumes that the true effects follow a normal
distribution. Imagine six regions with effects near 0, and one region with a special soil and a result of
20, all with the error 3. The model pulls the special region toward the others, although it is right.

The code calculates all three with the exact grid. For mistakes 1 and 3, the scale comes from the rule in
chapter 6, as the function would do it. In mistake 1, the misfit is only $Q_0 = 200/400 = 0.5$, so $T = 0$,
and $A$ is the median error, 20. In mistake 3, the special region makes $T$ large: $T = 49.8$, and $A =
\sqrt{9 + 49.8} = 7.67$.

```python
def find_effects(estimates, errors, scale):
    """Return the average effect of each group."""
    grid, chance = find_spread(estimates, errors, scale)
    _, center, _ = judge_spreads(estimates, errors, grid)
    share = errors**2 / (errors**2 + grid[:, np.newaxis] ** 2)
    return chance @ ((1 - share) * estimates + share * center[:, np.newaxis])


print("correct:                 ", find_effects(estimates, errors, 7.906).round(1))
print("1. standard deviations:  ", find_effects(estimates, np.full(3, 20.0), 20).round(1))
print("2. scale in tons:        ", find_effects(estimates, errors, 0.0079).round(1))

special = np.array([0.0, 1.0, -1.0, 2.0, -2.0, 0.0, 20.0])
print("3. one different region: ", find_effects(special, np.full(7, 3.0), 7.67).round(1))
```

```text
correct:                  [13.5 18.7 21.3]
1. standard deviations:   [17.3 20.  22.7]
2. scale in tons:         [16.7 16.7 16.7]
3. one different region:  [ 0.5  1.3 -0.4  2.1 -1.2  0.5 17.2]
```

In the last row, the special region falls from 20 to about 17. This is not a disaster, because the large
distance makes the spread large, and then groups move little. But the other six groups also pay: they get
less help from each other than they could.

### More traps

- **The winner.** School A has the largest estimate. The probability that it is better than school C was
  only 0.65. Do not choose a "best" group without such a number.
- **Groups that are not comparable.** The model treats all groups alike before the data. If you know that
  two laboratories have sandy soil and the third one has clay, this knowledge should be in the model. Then
  you need a model of your own, with PyMC.
- **Two groups.** The function accepts them, but the intervals can be too narrow. The same holds for three
  groups if one is at least about 10 times less precise than the others. The
  [theory page](../probability/hierarchical_normal_model.md) gives the details.
- **Errors that are only guesses.** The model takes the standard errors as exactly known. An error that
  comes from only three or four measurements is itself very uncertain.

### A checklist

Before you report a result, answer these questions:

- Are the groups comparable, so that one can teach us something about another?
- Did I enter standard errors, in the same unit as the estimates?
- Did a warning appear? If yes, what does it say?
- How many groups are there? Did I try half and twice the scale?
- Do I report the spread with an interval, and not only the mean?
- Is there a group far away from all others, and do I know why?

### Exercises

1. Somebody enters standard deviations of 20, 20, and 20, and each group had 16 measurements. Which numbers
   are right?
2. A result says that the spread has the median 0.01 kg, and all effects are 16.7 kg. What do you check
   first?
3. You want to compare the prices of apples in five cities and the weight of five dogs. Can you put all ten
   numbers into one hierarchical model?

### Solutions

1. $20 / \sqrt{16} = 5$ for each group.
2. The unit of `spread_scale`. Such a small spread means that the prior, and not the data, has decided.
3. No. The price of apples says nothing about the weight of a dog. The groups are not comparable, and they
   do not even have the same unit.

## What you can do now

You can combine the results of similar groups, and you know what happens inside. The
[theory page of `hierarchical_normal_model`](../probability/hierarchical_normal_model.md) contains the
exact definition, all limits of the input, and more examples.

If you want to go further:

- [Learning from few data](../../tutorials/tutorial-21-learning-from-few-data.md) is a tutorial with
  two notebooks. You combine the eight schools yourself, and repair a model that fails.
- [Variational inference, step by step](variational_inference.md) shows how to approximate a posterior
  without a sampler, and where this goes wrong. The eight schools return there.
- Chapter 5 of the book of Gelman and others {footcite:p}`gelman-2013` treats hierarchical models in depth,
  with both examples of this guide.
- The article of Gelman {footcite:p}`gelman-2006` compares priors for the spread.
- The article of Papaspiliopoulos and others {footcite:p}`papaspiliopoulos-2007` explains the two forms of
  chapter 8 in general. It is written for specialists.

## References and Further Reading

```{footbibliography}
```
