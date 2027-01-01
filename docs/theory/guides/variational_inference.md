# Variational inference, step by step

A sampler explores a posterior by walking through it, draw after draw. There is another way. Take a simple
curve, such as a bell curve. Move it and stretch it until it fits the posterior as well as possible. Then
use this curve instead of the posterior. This is *variational inference*. A search for the best curve
replaces the walk.

The simple curve never fits perfectly. So this guide has two questions: how does the search work, and how
wrong can the answer be? At the end, you can calculate a small example by hand, write your own version in
30 lines, run `gaussian_variational_inference` on a model in PyMC, and say when you must not trust it.

**Who it is for.** You have read [Bayesian sampling, step by step](bayesian_sampling.md), or you know its
ideas. You need most of all its chapters
[3](bayesian_sampling.md#prior-likelihood-and-posterior) and
[4](bayesian_sampling.md#continuous-quantities) about the posterior, and the first part of
[chapter 9](bayesian_sampling.md#moving-with-the-slope) about slopes. From chapter 7 of this guide on, you
also need models in [PyMC](bayesian_sampling.md#a-first-model-in-pymc). One example in chapter 9 comes
from [Hierarchical models, step by step](hierarchical_models.md#a-prior-for-the-spread).

**How to read it.** Each chapter uses the earlier ones, so start at the beginning. Calculate the examples
on paper, and solve the exercises before you look at the solutions. Chapters 3 and 4 are the heart of the
guide.

| Chapter | You learn |
| --- | --- |
| [1](#approximating-instead-of-sampling) | the idea, and what an approximation can get wrong |
| [2](#how-far-apart-are-two-distributions) | to measure the distance between two distributions |
| [3](#a-score-without-the-unknown-constant) | to judge an approximation without knowing the exact answer |
| [4](#several-unknown-numbers) | what gets lost if unknown numbers depend on each other |
| [5](#climbing-to-the-best-approximation) | to find the best approximation step by step |
| [6](#noisy-slopes) | to do the same for any model, with random numbers |
| [7](#finished-and-good) | to ask whether the search is finished, and whether the result is good |
| [8](#is-the-uncertainty-always-too-small) | that the uncertainty can be wrong in both directions |
| [9](#a-comparison-with-sampling) | to compare the approximation with a sampler |
| [10](#when-to-use-which-method) | to choose between the methods |

## Before you start

### The story

Two examples from the first guide return:

- **The pipe.** From old plans, you guess that a pipe is 10 m long, with a standard deviation of 4 m. A
  device shows 12 m, with an error of 2 m. The exact posterior is $N(11.6, 3.2)$. We know the answer, so we
  can check everything.
- **The seals.** Ten seals were tested at each of six pressures. This is a real problem with two unknown
  numbers, and it comes in chapter 9.

### Notation and code

- $N(m, v)$ is the normal distribution with the mean $m$ and the *variance* $v$.
- $p$ is the distribution that we want, usually a posterior. It is called the *target*.
- $q$ is the approximation. Its mean is $m$, and its standard deviation is $w$, like "width".
- $\ln$ is the natural logarithm. Remember that $\ln(a/b) = \ln a - \ln b$, and that $\ln$ of a number
  below 1 is negative.

All code blocks belong together: a later block uses what an earlier one has defined. You need Axilentra
with the extra `pymc`:

```bash
pip install "axilentra[pymc]"
```

```python
import numpy as np
from scipy import stats
```

(approximating-instead-of-sampling)=

## 1. Approximating instead of sampling

**Goal.** You can name the three parts of every variational method, and you know which kind of mistakes an
approximation makes.

**You need** density, mean, and the 95% interval, from
[chapter 4 of the first guide](bayesian_sampling.md#continuous-quantities).

### The idea

Think of buying a coat. A tailor measures you and makes a coat that fits exactly. This takes long. In a
shop, you choose the best one of ten sizes. This is fast, and often good enough. But if your arms are
unusually long, no size fits, and the best one is still wrong.

Variational inference is the shop. It has three parts:

1. **A family of simple distributions.** In this guide, they are normal distributions. Each pair of $m$ and
   $w$ is one member, like a size in the shop.
2. **A distance** that says how badly a member fits the target.
3. **A search** for the member with the smallest distance.

Chapters 2 and 3 are about the distance, chapter 4 is about the family, and chapters 5 and 6 are about the
search.

### A wrong width

Let the target be $N(0, 2^2)$. Somebody uses $N(0, 1)$ as an approximation. The mean is right, but the
width is not.

*By hand.* The 95% interval of the target is $0 \pm 1.96 \cdot 2 = \pm 3.92$. The approximation says $\pm
1.96$. It is half as long. How much of the target lies in the short interval? The end 1.96 is only $1.96 /
2 = 0.98$ standard deviations away from the center. In a table of the normal distribution, you find that
67% lies within 0.98 standard deviations. So you would promise 95% and deliver 67%.

This is the typical danger: the best guess is right, but you are too sure of it.

### A wrong shape

In the first guide, three of four seals held. The posterior of the share of good seals is $20 p^3 (1 - p)$.
It has the mean 0.667 and the standard deviation 0.178, and it is not symmetric. Take the normal
distribution with the same mean and the same standard deviation. In the code, `sf(x)` is the probability of a
value above $x$, and `cdf(x)` is the probability of a value below $x$:

```python
share = stats.beta(4, 2)  # the distribution with the density 20 p^3 (1 - p)
bell = stats.norm(share.mean(), share.std())
print("                         exact   bell curve")
print(f"share is above 0.5      {share.sf(0.5):6.3f} {bell.sf(0.5):8.3f}")
print(f"share is below 0.3      {share.cdf(0.3):6.3f} {bell.cdf(0.3):8.3f}")
print(f"share is above 1        {share.sf(1):6.3f} {bell.sf(1):8.3f}")
```

```text
                         exact   bell curve
share is above 0.5       0.812    0.825
share is below 0.3       0.031    0.020
share is above 1         0.000    0.031
```

The first line is good. The second one is wrong by a third. The third one is impossible: a share cannot be
above 1, but the bell curve gives it 3%. So an approximation can be good for one question and bad for
another one.

```{figure} assets/variational_inference_idea.svg
:alt: Two panels. Left, a wide bell curve with the standard deviation 2 as the target, and three thinner curves as candidates: one of them is too narrow, one is moved to the right, and one nearly fits. Right, the density of the share of good seals, which rises slowly from 0 and falls fast to 0 at 1, and a bell curve with the same mean. The part of the bell curve above 1 is shaded.

Left: a target and three candidates. Which one is the best? Right: a target that no bell curve can fit
exactly. The shaded part is impossible.
```

### Exercises

1. The target is $N(5, 3^2)$, and the approximation is $N(5, 1.5^2)$. Compare the 95% intervals.
2. Which of the three parts of a variational method is responsible for the impossible shares above 1?
3. Would a perfect search repair the approximation in the right panel?

### Solutions

1. The target has $5 \pm 5.88$, so from $-0.88$ to 10.88. The approximation has $5 \pm 2.94$, so from 2.06 to
   7.94. Again, it is half as long.
2. The family. Each member allows values above 1.
3. No. The search can only find the best member of the family. If no member fits, the best one is still
   wrong. Chapter 8 shows a trick for quantities with limits.

(how-far-apart-are-two-distributions)=

## 2. How far apart are two distributions?

**Goal.** You can calculate the Kullback–Leibler divergence, and you know why its direction matters.

**You need** chapter 1.

### The idea

We need one number that says how badly $q$ fits $p$. Here is the idea. Draw a value from $q$. Ask: how much
more plausible is it under $q$ than under $p$? If $q$ calls a value common and $p$ calls it rare, then $q$
makes a bad mistake there. Average this over all values, as often as $q$ draws them.

### The formula

For a few possible results $i$ with the probabilities $q_i$ and $p_i$, the *Kullback–Leibler divergence*
is

$$
\text{KL}(q \,\|\, p) = \sum_i q_i \ln \frac{q_i}{p_i} .
$$ (vi-kl)

We say "KL" for short. Each part is the logarithm of the ratio, weighted with $q_i$. Two facts are
important:

- KL is 0 if both distributions are equal. Otherwise, it is positive.
- The two sides have different roles. In general, $\text{KL}(q \,\|\, p)$ and $\text{KL}(p \,\|\, q)$ are
  different numbers.

### By hand

The weather tomorrow can be sunny, cloudy, or rainy. The target is $p = (0.5, 0.25, 0.25)$. The
approximation is $q = (0.8, 0.1, 0.1)$, which is too sure of the sun.

| | sunny | cloudy | rainy | sum |
| --- | --- | --- | --- | --- |
| $q_i$ | 0.8 | 0.1 | 0.1 | 1 |
| $p_i$ | 0.5 | 0.25 | 0.25 | 1 |
| $\ln(q_i / p_i)$ | $\ln 1.6 = 0.470$ | $\ln 0.4 = -0.916$ | $-0.916$ | |
| $q_i \ln(q_i / p_i)$ | 0.376 | $-0.092$ | $-0.092$ | **0.193** |

In the other direction, $0.5 \ln 0.625 + 2 \cdot 0.25 \ln 2.5 = -0.235 + 0.458 = 0.223$.

### Why the direction matters

Take an extreme case. Two results are equally probable, $p = (0.5, 0.5)$. The approximation knows only the
first one: $q = (1, 0)$.

- $\text{KL}(q \,\|\, p) = 1 \cdot \ln(1 / 0.5) = 0.693$. The second result has the weight 0, so it does
  not count. This is a moderate penalty for forgetting half of the truth.
- $\text{KL}(p \,\|\, q)$ contains $0.5 \ln(0.5 / 0)$, which is infinite.

Now turn it around: $p = (1, 0)$ and $q = (0.5, 0.5)$. Then $\text{KL}(q \,\|\, p)$ is infinite, because
$q$ puts weight where $p$ has nothing.

Variational inference uses $\text{KL}(q \,\|\, p)$, with $q$ in front. The average is over $q$, and we can
easily draw from $q$. But this direction has a character: **it punishes $q$ hard for going where $p$ is
small, and only mildly for staying away from a place where $p$ is large.** So the best $q$ is careful. It
often stays inside the target and becomes too narrow. Remember this for chapter 4.

### Normal distributions

For quantities with any value, densities replace the probabilities, and an area replaces the sum. For two
normal distributions, the result is a formula:

$$
\text{KL}\big(N(m_1, s_1^2) \,\|\, N(m_2, s_2^2)\big)
= \ln \frac{s_2}{s_1} + \frac{s_1^2 + (m_1 - m_2)^2}{2 s_2^2} - \frac12 .
$$ (vi-kl-normal)

*Example.* Both widths are 1, and the means differ by 1. Then KL is $\ln 1 + (1 + 1)/2 - 1/2 = 0.5$. So a
shift by one standard deviation costs 0.5. This gives you a feeling for the size of the numbers: 0.01 is
very good, 0.5 is a clear difference, and 2 is a bad fit.

```{figure} assets/variational_inference_distance.svg
:alt: Two panels. Left, pairs of bars for the weather. The approximation has 0.8, 0.1, and 0.1, and the target has 0.5, 0.25, and 0.25. Above each pair, the contribution to the sum is written: plus 0.376, minus 0.092, and minus 0.092. Right, the divergence between a target of width 1 and an approximation of width w from 0.2 to 3. The curve with q in front rises slowly toward small widths and fast toward large widths. The curve with p in front does the opposite. Both are 0 at the width 1.

Left: the calculation by hand. Right: the KL between the target $N(0, 1)$ and $N(0, w^2)$ for both
directions. With $q$ in front, a width that is too large costs much more.
```

```python
def kl(q, p):
    """Return the KL divergence for two lists of probabilities."""
    q, p = np.array(q), np.array(p)
    return np.sum(q * np.log(q / p))


def kl_normal(mean_1, width_1, mean_2, width_2):
    """Return the KL divergence between two normal distributions."""
    squares = (width_1**2 + (mean_1 - mean_2) ** 2) / (2 * width_2**2)
    return np.log(width_2 / width_1) + squares - 0.5


weather, guess = [0.5, 0.25, 0.25], [0.8, 0.1, 0.1]
print(f"weather: {kl(guess, weather):.3f}, other direction: {kl(weather, guess):.3f}")
print(f"shift by one standard deviation: {kl_normal(1, 1, 0, 1):.3f}")

x = np.linspace(-15, 15, 30_001)  # many narrow bars, to check the formula
bars = stats.norm.pdf(x, 1, 1) * 0.001, stats.norm.pdf(x, 0, 2) * 0.001
print(f"formula: {kl_normal(1, 1, 0, 2):.4f}, sum over bars: {kl(*bars):.4f}")
```

```text
weather: 0.193, other direction: 0.223
shift by one standard deviation: 0.500
formula: 0.4431, sum over bars: 0.4431
```

### Exercises

1. Calculate $\text{KL}(q \,\|\, p)$ for $q = (1/3, 1/3, 1/3)$ and the weather $p$.
2. Calculate the KL between $N(0, 1)$ and $N(0, 2^2)$ in both directions.
3. Which of the two directions in exercise 2 is larger? Which sentence of this chapter explains it?

### Solutions

1. The ratios are $2/3$, $4/3$, and $4/3$, with the logarithms $-0.405$, $0.288$, and $0.288$. So KL is
   $(-0.405 + 0.288 + 0.288) / 3 = 0.057$.
2. With the narrow one in front: $\ln 2 + 1/8 - 1/2 = 0.318$. With the wide one in front: $\ln(1/2) + 4/2 -
   1/2 = -0.693 + 1.5 = 0.807$.
3. The second one. There, the distribution in front is wide, and it goes to places where the other one is
   small. This is punished hard.

(a-score-without-the-unknown-constant)=

## 3. A score without the unknown constant

**Goal.** You can calculate the lower bound for an approximation, and explain why the largest bound
belongs to the best approximation.

**You need** chapter 2. From the first guide, you need the two boxes in
[chapter 2](bayesian_sampling.md#bayes-rule), prior times likelihood in
[chapter 3](bayesian_sampling.md#prior-likelihood-and-posterior), and the pipe in
[chapter 4](bayesian_sampling.md#continuous-quantities).

### The problem

To calculate the KL to the posterior, we need the posterior. But we do not have it. If we had it, we would
not need an approximation.

What do we have? We can calculate prior times likelihood for each value $\theta$ of the unknown number.
Call it $h(\theta)$. The posterior is $h(\theta)$ divided by its sum (or its area). This sum is the unknown
constant. It has a name, the *evidence*, and we write $Z$:

$$
\text{posterior}(\theta) = \frac{h(\theta)}{Z} .
$$

With many unknown numbers, nobody can calculate $Z$. The first guide shows why in
[chapter 5](bayesian_sampling.md#why-a-grid-is-not-enough).

### The trick

Put this into the KL. The logarithm turns the division into a difference. So the logarithm of the
posterior is $\ln h - \ln Z$, and we get

$$
\text{KL}(q \,\|\, \text{posterior})
= \text{average of } \big( \ln q - \ln h \big) + \ln Z .
$$

The average is over values from $q$. The unknown $\ln Z$ is now a separate number, and it does not depend
on $q$ at all. So leave it out. What remains, with the opposite sign, is the *evidence lower bound*, or
*ELBO*:

$$
\text{ELBO}(q) = \text{average of } \ln h(\theta) \;-\; \text{average of } \ln q(\theta) .
$$ (vi-elbo)

Together, both equations say

$$
\ln Z = \text{ELBO}(q) + \text{KL}(q \,\|\, \text{posterior}) .
$$ (vi-parts)

Read it slowly, because the whole method is in this line. The left side is fixed. So if the ELBO grows, the
KL must shrink by the same amount. **The largest ELBO belongs to the smallest distance.** And because the KL
is never negative, the ELBO is never above $\ln Z$. This explains the name "lower bound". These are
equations (13) and (14) in the review of Blei and others, page 862 {footcite:p}`blei-2017`.

### By hand: two boxes

In the first guide, you took a blue seal from one of two boxes. Prior times likelihood was $3/8$ for box A
and $1/8$ for box B. So $Z = 1/2$, and the posterior is $(3/4, 1/4)$.

Suppose that somebody approximates it by $q = (1/2, 1/2)$.

- The average of $\ln h$ is $\frac12 \ln \frac38 + \frac12 \ln \frac18 = -0.490 - 1.040 = -1.530$.
- The average of $\ln q$ is $\ln \frac12 = -0.693$.
- So the ELBO is $-1.530 + 0.693 = -0.837$.

Now check equation {eq}`vi-parts`. We have $\ln Z = \ln \frac12 = -0.693$. The KL is $\frac12 \ln
\frac{1/2}{3/4} + \frac12 \ln \frac{1/2}{1/4} = -0.203 + 0.347 = 0.144$. And indeed, $-0.837 + 0.144 =
-0.693$.

For the ELBO itself, we used neither $Z$ nor the posterior.

### By hand: the pipe

Now the unknown number is a length, and $q$ is $N(m, w^2)$. We need averages of squares, and one fact is
enough: **if $\theta$ comes from $N(m, w^2)$, the average of $(\theta - a)^2$ is $(m - a)^2 + w^2$.** The
first part comes from the distance of the center, and the second one from the width.

For the pipe, $h$ is the prior $N(10, 16)$ times the likelihood, which is the density of the measurement
12 with the variance 4. The logarithm of a normal density is $-\ln(s \sqrt{2\pi})$ minus the square
divided by $2 s^2$. So the ELBO has three parts:

$$
\underbrace{-\ln(2 \sqrt{2\pi}) - \frac{(12 - m)^2 + w^2}{2 \cdot 4}}_{\text{fits the measurement?}}
\;\; \underbrace{- \ln(4 \sqrt{2\pi}) - \frac{(m - 10)^2 + w^2}{2 \cdot 16}}_{\text{fits the prior?}}
\;\; \underbrace{+ \ln(w \sqrt{2\pi}) + \frac12}_{\text{not too narrow?}}
$$ (vi-pipe)

The first two parts want $q$ close to 12 and close to 10, and as narrow as possible. The third part grows
with the width. It is the minus average of $\ln q$, and it is called the *entropy*. Without it, the best
$q$ would be a needle.

Where does its $\frac12$ come from? We have $-\ln q = \ln(w \sqrt{2\pi}) + \frac{(\theta - m)^2}{2 w^2}$. By
the fact above, with $a = m$, the average of $(\theta - m)^2$ is $w^2$. And $\frac{w^2}{2 w^2} = \frac12$.

*Try the candidate* $N(12, 2^2)$, so $m = 12$ and $w = 2$. It simply believes the device.

- Measurement: $-1.612 - \frac{0 + 4}{8} = -2.112$.
- Prior: $-2.305 - \frac{4 + 4}{32} = -2.555$.
- Width: $1.612 + 0.5 = 2.112$.

The sum is $-2.555$. Is this good? Here, we can calculate the exact $\ln Z$. The measurement differs from 10
because of the uncertain guess and because of the device, and both variances add up: 12 comes from
$N(10, 20)$. The logarithm of this density is $-\ln(\sqrt{20} \sqrt{2\pi}) - \frac{4}{40} = -2.517$. So the
candidate loses 0.038.

And the KL between $N(12, 4)$ and the exact posterior $N(11.6, 3.2)$ is, by formula {eq}`vi-kl-normal`,
$\ln \frac{1.789}{2} + \frac{4 + 0.16}{6.4} - 0.5 = -0.112 + 0.650 - 0.5 = 0.038$. The same number!

```python
def lower_bound(m, w):
    """Return the lower bound for the pipe and the approximation N(m, w^2)."""
    measurement = -np.log(2 * np.sqrt(2 * np.pi)) - ((12 - m) ** 2 + w**2) / 8
    prior = -np.log(4 * np.sqrt(2 * np.pi)) - ((m - 10) ** 2 + w**2) / 32
    entropy = np.log(w * np.sqrt(2 * np.pi)) + 0.5
    return measurement + prior + entropy


evidence = stats.norm.logpdf(12, 10, np.sqrt(20))
print(f"exact logarithm of the evidence: {evidence:.4f}")
print("   m      w    bound   missing      KL")
for m, w in ((10, 4), (12, 2), (11.6, np.sqrt(3.2))):
    bound, distance = lower_bound(m, w), kl_normal(m, w, 11.6, np.sqrt(3.2))
    print(f"{m:4.1f} {w:6.3f} {bound:8.4f} {abs(evidence - bound):9.4f} {distance:7.4f}")
```

```text
exact logarithm of the evidence: -2.5168
   m      w    bound   missing      KL
10.0  4.000  -4.1121    1.5953  1.5953
12.0  2.000  -2.5552    0.0384  0.0384
11.6  1.789  -2.5168    0.0000  0.0000
```

The last two columns are equal in each row. For the exact posterior, nothing is missing.

```{figure} assets/variational_inference_bound.svg
:alt: Two panels with the lower bound on the vertical axis and a dashed line at the exact value -2.517 on top. Left, the bound against the mean from 7 to 16 m is a hill that touches the dashed line at 11.6. Right, the bound against the width from 0.5 to 5 m rises fast, touches the line at 1.79, and falls slowly.

The bound for the pipe. Left: for different means, with the best width. Right: for different widths, with
the best mean. It never crosses the dashed line, and it touches it at the exact posterior.
```

### Exercises

1. Calculate the ELBO of the boxes for $q = (3/4, 1/4)$. What do you expect before you calculate?
2. Calculate the ELBO of the pipe for $N(11, 1^2)$. How much is missing?
3. Somebody says: "My ELBO is $-320$, so my approximation is bad." What do you answer?

### Solutions

1. This $q$ is the posterior, so the KL is 0 and the ELBO must be $\ln Z = -0.693$. Check: $\frac34 \ln
   \frac{3/8}{3/4} + \frac14 \ln \frac{1/8}{1/4} = \frac34 \ln \frac12 + \frac14 \ln \frac12 = -0.693$.
2. Measurement: $-1.612 - (1 + 1)/8 = -1.862$. Prior: $-2.305 - (1 + 1)/32 = -2.368$. Width: $0.919 + 0.5 =
   1.419$. The sum is $-2.811$, so 0.294 is missing.
3. The number alone says nothing. It contains the unknown $\ln Z$, which can be $-320$ as well. You can only
   compare two approximations *of the same model*.

(several-unknown-numbers)=

## 4. Several unknown numbers

**Goal.** You can calculate how much uncertainty gets lost if the approximation ignores a relation between
unknown numbers.

**You need** chapters 2 and 3.

### What is a correlation?

A *correlation* is a number from $-1$ to 1. It says how closely two numbers move together. If both have the
mean 0 and the standard deviation 1, it is simply the average of their product.

*Example.* Draw ten pairs, in which each number is $+1$ or $-1$. In eight pairs, both numbers have the same
sign: four times $(1, 1)$, and four times $(-1, -1)$. Their product is 1. In the other two pairs, $(1, -1)$
and $(-1, 1)$, the product is $-1$. So the correlation is $(8 - 2)/10 = 0.6$.

If both numbers always agree, the correlation is 1. If one tells you nothing about the other, it is 0. If
one is usually high when the other one is low, it is negative. We write it as $\rho$ (rho).

### A bell curve for each number

With two or more unknown numbers, we need a larger family. The simplest choice is this: each unknown number
gets its own bell curve, and the numbers do not influence each other.

$$
q(\theta_1, \theta_2, \dots) = N(\theta_1; m_1, w_1^2) \cdot N(\theta_2; m_2, w_2^2) \cdots
$$ (vi-mean-field)

(Here, $N(\theta; m, v)$ is the height of the curve at $\theta$.) This family is called *mean-field*. It is
equation (15) of Blei and others {footcite:p}`blei-2017`, with normal curves. For 100 unknown numbers, it
needs 200 numbers, a mean and a width for each. A family with all correlations would need 5,150: 100 means,
100 widths, and a correlation for each of the $100 \cdot 99 / 2 = 4950$ pairs. This is why the simple family
is so popular.

The price: the approximation says "knowing $\theta_1$ tells you nothing about $\theta_2$". For many
posteriors, this is false.

### What the best approximation does

Let the target have two unknown numbers, each with the mean 0 and the standard deviation 1, and with the
correlation $\rho$. Seen from above, the target is a tilted ellipse. The approximation is a circle or
an ellipse without a tilt. Which one is the best?

Remember chapter 2: the KL punishes $q$ hard for going where $p$ is small. A circle as wide as the whole
ellipse would cover two corners where the target has almost nothing. So the best circle is much smaller. It
sticks out a little at the narrow sides of the ellipse, and it leaves both long ends uncovered.

The mean is right. For the width, the calculation gives

$$
w = \sqrt{1 - \rho^2}, \qquad \text{KL} = -\tfrac12 \ln(1 - \rho^2) .
$$ (vi-correlation)

The true standard deviation is 1. So the uncertainty is too small by the factor $\sqrt{1 - \rho^2}$. This
width is not arbitrary. It is the standard deviation of $\theta_1$ *if you already know* $\theta_2$. The
approximation reports how uncertain one number is while the other one is held fixed. With more than two
numbers, *all* others are held fixed.

*By hand,* for $\rho = 0.6$: $w = \sqrt{1 - 0.36} = \sqrt{0.64} = 0.8$, and the KL is $-\frac12 \ln 0.64 =
0.223$.

| $\rho$ | 0 | 0.3 | 0.6 | 0.8 | 0.95 |
| --- | --- | --- | --- | --- | --- |
| Width instead of 1 | 1 | 0.95 | 0.8 | 0.6 | 0.31 |
| KL | 0 | 0.05 | 0.22 | 0.51 | 1.16 |

A weak correlation does almost no harm. A strong one is a disaster.

Kucukelbir and others show the same effect for such a target on page 14: the means are right, and the
variances are less than half as large as they should be {footcite:p}`kucukelbir-2017`.

```{figure} assets/variational_inference_correlation.svg
:alt: Two panels. Left, a narrow ellipse that is tilted to the upper right, for the target with the correlation 0.8, and a smaller circle with the same center. The circle sticks out at the narrow sides of the ellipse and does not reach its long ends. Both mark the region of 95 percent. Right, the width of the best approximation against the correlation from 0 to 1. The curve stays close to 1 at first, passes 0.8 at 0.6 and 0.6 at 0.8, and falls steeply to 0 at 1.

Left: the target with the correlation 0.8 and its best approximation without correlation. Each line
encloses 95%. Right: how the width shrinks with the correlation.
```

### Check it with a search

For this target, the KL is a formula with the common width $w$:

$$
\text{KL} = \frac{w^2}{1 - \rho^2} - 1 + \frac12 \ln(1 - \rho^2) - 2 \ln w .
$$

The first part grows with $w$: it punishes a wide circle. The last part punishes a narrow one. The program
tries 100,000 widths and takes the best one.

```python
def kl_circle(w, rho):
    """Return the KL between a circle of the width w and a target with the correlation rho."""
    return w**2 / (1 - rho**2) - 1 + np.log(1 - rho**2) / 2 - 2 * np.log(w)


widths = np.linspace(0.00001, 1, 100_000)
print("correlation  best width  formula     KL")
for rho in (0.3, 0.6, 0.8, 0.95):
    distance = kl_circle(widths, rho)
    best = widths[np.argmin(distance)]
    print(f"{rho:11.2f} {best:11.3f} {np.sqrt(1 - rho**2):8.3f} {distance.min():6.3f}")
```

```text
correlation  best width  formula     KL
       0.30       0.954    0.954  0.047
       0.60       0.800    0.800  0.223
       0.80       0.600    0.600  0.511
       0.95       0.312    0.312  1.164
```

### Sums and differences

The single numbers are too certain. What about quantities that you calculate from them? For the sum of two
numbers with the variance 1 and the correlation $\rho$, the variance is $2 + 2\rho$. For the difference, it
is $2 - 2\rho$. The reason is $(a + b)^2 = a^2 + b^2 + 2ab$: on average, $a^2$ and $b^2$ are 1, and $ab$ is
$\rho$. For the difference, the last part is subtracted. The approximation believes that the correlation is 0.

*By hand,* for $\rho = 0.8$. The approximation has the variance $w^2 = 0.36$ for each number.

| | Target | Approximation |
| --- | --- | --- |
| Standard deviation of the sum | $\sqrt{2 + 1.6} = 1.90$ | $\sqrt{0.36 + 0.36} = 0.85$ |
| Standard deviation of the difference | $\sqrt{2 - 1.6} = 0.63$ | $\sqrt{0.36 + 0.36} = 0.85$ |

The sum is much *too certain*. The difference is *not certain enough*. So do not trust a quantity only
because you know in which direction the single numbers are wrong.

### Exercises

1. Calculate the width and the KL for $\rho = 0.9$.
2. Two unknown numbers have the standard deviations 3 and 2 and the correlation 0.6. The factor of formula
   {eq}`vi-correlation` holds for each of them. Which standard deviations does the approximation report?
3. Calculate the standard deviation of the sum for $\rho = -0.8$, exactly and in the approximation.

### Solutions

1. $w = \sqrt{1 - 0.81} = \sqrt{0.19} = 0.436$, and the KL is $-\frac12 \ln 0.19 = 0.830$.
2. The factor is 0.8. So it reports 2.4 and 1.6.
3. Exactly: $\sqrt{2 - 1.6} = 0.63$. The approximation: the factor contains $\rho^2$, so $w = 0.6$ again, and
   the sum has $\sqrt{0.72} = 0.85$. For a negative correlation, the *sum* is not certain enough.

(climbing-to-the-best-approximation)=

## 5. Climbing to the best approximation

**Goal.** You can find the best approximation with small steps uphill, and choose a sensible step.

**You need** chapter 3, and the slope from
[chapter 9 of the first guide](bayesian_sampling.md#moving-with-the-slope).

### The idea

The ELBO is a hill over all pairs $(m, w)$. We want its top. Imagine that you stand on the hill in thick
fog. You cannot see the top, but you feel the slope under your feet. So you take a step uphill, feel again,
and continue. Where the ground is flat, you are on the top.

$$
\text{new } m = m + \text{step} \cdot \text{slope}
$$ (vi-ascent)

The slope is positive if the hill rises to the right. Then $m$ grows. This is *gradient ascent*. "Gradient"
is another word for the slopes in all directions.

### The slopes for the pipe

From {eq}`vi-pipe`, the parts with $m$ are $-(12 - m)^2/8$ and $-(m - 10)^2/32$. Their slopes are

$$
\text{slope for } m: \quad \frac{12 - m}{4} + \frac{10 - m}{16} .
$$ (vi-slope-mean)

The measurement pulls $m$ toward 12, and the prior pulls it toward 10. At $m = 11.6$, both pulls cancel:
$0.1 - 0.1 = 0$.

The width must stay positive. So we do not move $w$ itself, but its logarithm. A step can then never lead
below 0.

Which parts of {eq}`vi-pipe` contain $w$? The first two contain $-\frac{w^2}{8} - \frac{w^2}{32} =
-\frac{5}{32} w^2$, and the third one contains $\ln w$. We need the slopes of both, if we move $\ln w$:

- $\ln w$ itself has the slope 1.
- $w^2$ has the slope $2 w^2$. Check it with a tiny step: if $\ln w$ grows by 0.001, then $w$ grows by the
  factor $e^{0.001}$, and $w^2$ grows by the factor $e^{0.002} \approx 1.002$. So $w^2$ grows by $0.002 \,
  w^2$, which is $2 w^2$ for each unit of $\ln w$.

Together, this is $1 - \frac{5}{32} \cdot 2 w^2$:

$$
\text{slope for } \ln w: \quad 1 - \frac{5}{16} w^2 .
$$ (vi-slope-width)

It is 0 for $w^2 = 16/5 = 3.2$. This is the variance of the exact posterior, as it should be.

### By hand

Start at $m = 0$ with the step 1.

- The slope is $12/4 + 10/16 = 3.625$. So $m = 3.625$.
- The slope is $8.375/4 + 6.375/16 = 2.492$. So $m = 6.117$.
- Continue: 7.831, 9.009, and so on, toward 11.6.

Look at the distance from the top: 11.6, 7.975, 5.483, ... Each one is 0.6875 times the previous one. Why?
Write the slope {eq}`vi-slope-mean` as one fraction:

$$
\frac{12 - m}{4} + \frac{10 - m}{16} = \frac{58 - 5m}{16} = \frac{5}{16} (11.6 - m) .
$$

So the slope is $\frac{5}{16}$ of the distance. A step takes away $\text{step} \cdot \frac{5}{16}$ of the
distance, and the factor $1 - \text{step} \cdot \frac{5}{16}$ remains. The step decides everything:

| Step | Factor | What happens |
| --- | --- | --- |
| 0.1 | 0.97 | safe, but slow |
| 1 | 0.6875 | fine |
| 3.2 | 0 | reaches the top in a single step |
| 6 | $-0.875$ | jumps over the top again and again, but comes closer |
| 8 | $-1.5$ | jumps farther and farther away |

The limit is 6.4. Beyond it, the factor is below $-1$, and the search runs away.

Each unknown has its own limit. For $\ln w$, it is only 1, as the program will show. So one step for
everything is not ideal. Chapter 6 solves this.

```{figure} assets/variational_inference_climb.svg
:alt: The mean m against the number of the step from 0 to 20, for three step sizes, with a dashed line at 11.6. With the step 0.1, the curve rises slowly and reaches only about 5.5. With the step 1, it approaches the line within 10 steps. With the step 6, it jumps above and below the line with shrinking jumps.

The same search with three steps. A small step is slow, and a large one jumps.
```

```python
def climb(m, log_w, step, count):
    """Return all places of a climb on the lower bound of the pipe."""
    places = [(m, log_w)]
    for _ in range(count):
        slope_m = (12 - m) / 4 + (10 - m) / 16
        slope_w = 1 - 5 / 16 * np.exp(2 * log_w)
        m, log_w = m + step * slope_m, log_w + step * slope_w
        places.append((m, log_w))
    return np.array(places)


print("first means:", climb(0, 0, 1, 4)[:, 0].round(3))
for step in (1, 0.5):
    m, log_w = climb(0, 0, step, 50)[-1]
    print(f"step {step}, after 50 steps: mean {m:.3f}, variance {np.exp(2 * log_w):.3f}")
```

```text
first means: [0.    3.625 6.117 7.831 9.009]
step 1, after 50 steps: mean 11.600, variance 2.854
step 0.5, after 50 steps: mean 11.598, variance 3.200
```

The exact values are 11.6 and 3.2. With the step 1, the mean is right, but the width still jumps from one side
of the top to the other. With the step 0.5, both are right.

### Exercises

1. What is the factor for the step 5? And for the step 7? What does the search do in both cases?
2. Start at $m = 12$ with the step 1. Calculate the next place.
3. Why is a slope of almost 0 a better sign of the end than an ELBO that hardly changes?

### Solutions

1. $1 - 5 \cdot 5/16 = -0.5625$: each step jumps over the top, but the distance shrinks to 56%. So the search
   arrives. $1 - 7 \cdot 5/16 = -1.1875$: each step makes the distance 19% larger, and the search runs away.
2. The slope is $0 - 2/16 = -0.125$. So $m = 11.875$.
3. If the steps are tiny, the ELBO hardly changes, although the top is far away. The slope does not depend
   on the step. It is 0 only where the ground is flat. Chapter 7 uses this.

(noisy-slopes)=

## 6. Noisy slopes

**Goal.** You can write a search that works for any model with slopes.

**You need** chapter 5, and averages of random draws from
[chapter 6 of the first guide](bayesian_sampling.md#averages-of-random-draws).

### The problem

For the pipe, we had a formula for the averages in the ELBO. For a real model, there is none. But we know
what to do with an average that we cannot calculate: draw random numbers.

Draw $z$ from $N(0, 1)$, and set $\theta = m + w z$. This is a draw from $q$. Let $g(\theta)$ be the slope
of $\ln h$ at this place. PyMC can calculate it for every model. Then

$$
\text{slope for } m = \text{average of } g(\theta), \qquad
\text{slope for } \ln w = \text{average of } g(\theta) \, w z + 1 .
$$ (vi-noisy)

The idea behind it: if you move $m$ by a little, each $\theta$ moves with it by the same amount. If you
stretch $w$, a draw with a large $z$ moves far, and a draw with $z = 0$ does not move. The $+1$ comes from
the entropy. These are equations (7) and (8) of Kucukelbir and others, page 10
{footcite:p}`kucukelbir-2017`.

### By hand

Take the pipe with $m = 12$ and $w = 2$, and the two draws $z = 0.5$ and $z = -1$. Then $\theta = 13$ and
$\theta = 10$. For the pipe, $g(\theta) = \frac{12 - \theta}{4} + \frac{10 - \theta}{16}$.

- $g(13) = -0.25 - 0.1875 = -0.4375$.
- $g(10) = 0.5 + 0 = 0.5$.

The average is $0.031$. From chapter 5, we know the exact slope: $-0.125$. So two draws give a poor
estimate, here even with the wrong sign. The function uses 10 draws in each step. This is still noisy.

Is this a problem? Not as much as you may think. Each single step goes in a slightly wrong direction. But
the next step uses new draws, and the errors cancel over many steps.

### Steps that become smaller

With noise, a search with a fixed step never comes to rest. It reaches the top and then trembles around it.
So make the steps smaller with time: large ones at the beginning, to come near the top, and small ones at
the end, to calm down. Bottou and others explain this in their section 4: with a fixed step, an error
remains. With shrinking steps, it goes to 0, if they do not shrink too fast {footcite:p}`bottou-2018`.
Otherwise, the search stops before it reaches the top.

A real search has to end, so a little noise always remains. Our function stops shrinking at a small value,
0.001. This is why it takes the average of the last steps at the end.

### Steps in the right unit

There is one more problem. The slope depends on the unit. Measure the pipe in millimeters, and all slopes
become 1000 times smaller, while the way becomes 1000 times longer. No single step is right for both.

*Adam* is a popular rule that solves this {footcite:p}`kingma-2015`. It does not use the size of the slope
directly. It remembers two averages of the recent slopes:

- $a$: the average slope, in which older slopes count less and less;
- $b$: the average of the squared slopes, with a longer memory.

Then it moves by

$$
\text{rate} \cdot \frac{a}{\sqrt{b}} .
$$ (vi-adam)

(The original rule adds a tiny number to $\sqrt b$, so that nobody divides by 0. We leave it out.)

If all recent slopes are equal, then $a$ is the slope, and $\sqrt b$ is its size. So the fraction is 1 or
$-1$, and the move is exactly the *rate*. If the slopes change their sign again and again, $a$ is almost 0,
and Adam makes tiny moves. This is what we want near the top.

*By hand.* The rate is 0.1, and the first three slopes are 4, 2, and $-1$. In each step, $a$ keeps 90% of
its value and takes 10% of the new slope. $b$ keeps 99.9% and takes 0.1% of the new square. Both start at 0,
so they are too small at first. Adam corrects this by dividing by $1 - 0.9^t$ and $1 - 0.999^t$ in step $t$.

| $t$ | Slope | $a$, corrected | $b$, corrected | Move |
| --- | --- | --- | --- | --- |
| 1 | 4 | 4.00 | 16.0 | $0.1 \cdot 4 / 4 = 0.100$ |
| 2 | 2 | 2.95 | 10.0 | $0.1 \cdot 2.95 / 3.16 = 0.093$ |
| 3 | $-1$ | 1.49 | 7.0 | $0.1 \cdot 1.49 / 2.64 = 0.056$ |

The row $t = 2$ in detail. After the first step, $a = 0.1 \cdot 4 = 0.4$ and $b = 0.001 \cdot 16 = 0.016$.

- $a = 0.9 \cdot 0.4 + 0.1 \cdot 2 = 0.56$. Corrected: $0.56 / (1 - 0.9^2) = 0.56 / 0.19 = 2.95$.
- $b = 0.999 \cdot 0.016 + 0.001 \cdot 2^2 = 0.01998$. Corrected:
  $0.01998 / (1 - 0.999^2) = 0.01998 / 0.001999 = 10.0$.
- The move is $0.1 \cdot 2.95 / \sqrt{10.0} = 0.093$.

If all slopes were 1000 times larger, the moves would be the same. This is good, but it has a consequence:
one step moves by about the rate, and hardly ever by much more. **If the target is far away, a small rate
needs very many steps.**

### Your own variational inference

Now we have everything. The function below starts at the mean 0 and the width 1. The rate is `first_rate`
in the first quarter of the search, then falls to 0.001, and stays there in the last quarter. At the end,
we average the last eighth of the steps, to remove the rest of the noise. The function of Axilentra uses
the same plan for the rate. Two details are different in PyMC. It starts at a typical value of the prior,
such as its mean. And to keep the width positive, it does not move $\ln w$, but a number $u$ with $w =
\ln(1 + e^u)$. The best approximation is the same.

```python
def approximate(slope, size, steps=20_000, first_rate=1.0):
    """Find the means and the widths of the best approximation without correlations."""
    generator = np.random.default_rng(0)
    place = np.zeros((2, size))  # the means, and the logarithms of the widths
    a, b, total, path = np.zeros((2, size)), np.zeros((2, size)), 0, []
    for t in range(1, steps + 1):
        z = generator.standard_normal((10, size))  # ten draws
        mean, width = place[0], np.exp(place[1])
        g = slope(mean + width * z)
        slopes = np.array([np.mean(g, axis=0), np.mean(g * width * z, axis=0) + 1])
        a = 0.9 * a + 0.1 * slopes
        b = 0.999 * b + 0.001 * slopes**2
        part = np.clip((t / steps - 0.25) / 0.5, 0, 1)  # 0 at first, and 1 at the end
        rate = first_rate * (0.001 / first_rate) ** part
        place = place + rate * (a / (1 - 0.9**t)) / np.sqrt(b / (1 - 0.999**t))
        path.append(place[0, 0])
        if t > steps * 7 // 8:
            total = total + place / (steps // 8)
    return total[0], np.exp(total[1]), np.array(path)


def slope_of_pipe(x):
    return (12 - x) / 4 + (10 - x) / 16


mean, width, path = approximate(slope_of_pipe, 1)
print(f"pipe: mean {mean[0]:.2f}, width {width[0]:.2f}")

inverse = np.linalg.inv([[1, 0.8], [0.8, 1]])
mean, width, _ = approximate(lambda x: -x @ inverse, 2)
print("correlation 0.8: widths", width.round(2))

for rate in (0.1, 1.0):
    mean, width, _ = approximate(lambda x: (1000 - x) / 100, 1, first_rate=rate)
    print(f"target N(1000, 10^2), first rate {rate}: mean {mean[0]:.0f}, width {width[0]:.0f}")
```

```text
pipe: mean 11.59, width 1.79
correlation 0.8: widths [0.6 0.6]
target N(1000, 10^2), first rate 0.1: mean 653, width 10
target N(1000, 10^2), first rate 1.0: mean 1000, width 10
```

The first line is the exact posterior of the pipe. The second one is the result of chapter 4: the width 0.6,
although the true one is 1. (The slope of $\ln h$ for two numbers with a correlation is minus the vector
times the inverse of the table of variances. You can take it as given.)

The last two lines show the danger of a far target. With the rate 0.1, 5,000 steps in the first quarter move
by at most about 500. While the rate falls, the remaining steps add at most about 220. So the search stops on
the way, here at 653, and 1000 is out of reach. Nothing in the path looks wrong. With the rate 1, it arrives.

```{figure} assets/variational_inference_noise.svg
:alt: Two panels with the mean of the pipe against the number of the step up to 2,000, and a dashed line at 11.6. Left, with the fixed rate 0.3, the curve rises quickly and then trembles around the line by about 0.5 until the end. Right, with a shrinking rate, it trembles at first, calms down after about 1,000 steps, and ends on the line.

The search for the mean of the pipe with noisy slopes. Left: a fixed rate never comes to rest. Right: a
shrinking rate does.
```

### Exercises

1. Take $m = 12$, $w = 2$, and the draws $z = 0.5$ and $z = -1$ from above. Calculate the noisy slope for
   $\ln w$, and compare it with the exact one from chapter 5.
2. In the table for Adam, multiply all three slopes by 1000. What are the moves?
3. A target has the mean 50,000, and the search starts at 0 with the rate 1. It has 20,000 steps. Can it
   arrive? What would you do?

### Solutions

1. The products $g(\theta) \, w z$ are $-0.4375 \cdot 1 = -0.4375$ and $0.5 \cdot (-2) = -1$. Their average
   is $-0.719$, so the slope is $0.281$. The exact one is $1 - \frac{5}{16} \cdot 4 = -0.25$. Two draws are
   really not enough.
2. The same: 0.100, 0.093, and 0.056. Both $a$ and $\sqrt b$ are multiplied by 1000, and this cancels.
3. No. In the first quarter, it moves by at most about 5,000, and later by at most about 1,500 more. Use
   another unit. In thousands, the target is at 50.

(finished-and-good)=

## 7. Finished, and good?

**Goal.** You can read the result of `gaussian_variational_inference`, and you keep two questions apart: has
the search arrived, and is the approximation good?

**You need** chapters 4 to 6, the effective sample size from
[chapter 7 of the first guide](bayesian_sampling.md#markov-chains), and
[models in PyMC](bayesian_sampling.md#a-first-model-in-pymc).

### The first run

The function takes a model and does the work of chapter 6. We begin with the pipe, because we know the
answer: 11.6 and 1.79.

```python
import pymc as pm

from axilentra.probability import gaussian_variational_inference

with pm.Model() as pipe:
    length = pm.Normal("length", 10, 4)
    pm.Normal("measurement", length, 2, observed=12)

result = gaussian_variational_inference(pipe)
print(f"mean: {result.means['length']:.1f}")
print(f"standard deviation: {result.standard_deviations['length']:.1f}")
print("shape of the draws:", result.draws["length"].shape)
print(f"lower bound, last 2000 steps: {result.lower_bounds[-2000:].mean():.1f}")
```

```text
mean: 11.6
standard deviation: 1.8
shape of the draws: (4000,)
lower bound, last 2000 steps: -2.5
```

The fields `means`, `standard_deviations`, and `draws` describe the approximation. The draws come from $q$,
and not from the posterior. They are independent, so there is no warmup and no chain. `lower_bounds` contains
a noisy ELBO for each step. Its last values are close to the exact $-2.517$ from chapter 3.

### Question 1: has the search arrived?

At the top, the slopes are 0. So the function draws 50,000 values at the end and calculates the slopes
once more, in units of the width. A slope that is not 0 means that the bound would still change. If one of
them is above 0.25, the search has not arrived. Then the function stops with a `ConvergenceError`. It says
that the search "has not settled, because its lower bound still changes". The error contains the
unfinished result in its attribute `result`, so that you can look at it.

Let us provoke it. The measurement is 1000 with the error 10, all values are equally plausible before, and
the search starts at 0. We allow only 1,000 steps.

```python
from axilentra.errors import ConvergenceError

with pm.Model() as far_away:
    x = pm.Flat("x")
    pm.Normal("measurement", x, 10, observed=1000)

try:
    gaussian_variational_inference(far_away, iterations=1000)
except ConvergenceError as error:
    print("the function refuses, and the search stopped at", error.result.means["x"].round(-1))
```

```text
the function refuses, and the search stopped at 300.0
```

The true mean is 1000. What can you do about such an error?

- Use more `iterations`.
- Write the model in units in which all unknown numbers are about 1, or at most about 100.
- In a regression, subtract the mean from the predictors, as for the seals in the first guide.

### Question 2: is the best approximation good?

The search can arrive, and the result can still be bad. Chapter 4 is an example: for a correlation of 0.8,
the best width is 0.6. No search can find a better one.

How can we notice this without the exact answer? We can compare $q$ with $h$, because we can calculate both.
Take a draw from $q$, and calculate the ratio $r = h / q$. If $q$ is perfect, all ratios are equal. A large
ratio says: "the target is much higher here than $q$ believes".

*By hand.* Four draws have the values 0, 1, 2, and 3, and the ratios 1, 1, 1, and 5.

**How equal are the ratios?** If a few draws have much larger ratios than all others, only these few really
count. So we ask: how many equally important draws would be worth as much? The question is the same as for
the effective sample size in the first guide, but the reason and the formula are new. There, draws were
worth less because they depended on each other. Here, they are independent, but not equally important:

$$
\frac{(\sum r)^2}{\sum r^2} = \frac{8^2}{1 + 1 + 1 + 25} = \frac{64}{28} = 2.29 .
$$

The four draws are worth only 2.29. As a share, this is $2.29 / 4 = 0.57$. The field
`relative_effective_size` contains this share. It is 1 for a perfect approximation.

**How much would the answer change?** Use the ratios as weights. The plain average of the values is 1.5. The
weighted average is $(0 + 1 + 2 + 5 \cdot 3)/8 = 18/8 = 2.25$. This is a large change, so the approximation is
bad. The function does this for the mean and the standard deviation of each variable. The field `correction`
contains the largest change, in units of the standard deviation. Before this, the function smooths the
largest ratios, so that a single one cannot decide everything.

**Are there extremely large ratios?** If the target has more weight far outside than $q$, then a few draws
have enormous ratios. The field `pareto_shape` measures how long this tail of large ratios is. Yao and others
call it $\hat k$ ("k hat"). They recommend not to trust the approximation above 0.7 (page 3)
{footcite:p}`yao-2018`.

Each of these numbers has a weak side. For two numbers with a correlation of 0.7, the standard deviation is
too small by 29%, but the Pareto shape usually stays below 0.7. And for a nearly perfect approximation, the
Pareto shape can be large by accident. So the function combines them. It gives a `ConvergenceWarning`

- if `correction` is above 0.15, so if a mean or a standard deviation seems to be wrong by more than 15%; or
- if `pareto_shape` is above 0.7, and `relative_effective_size` is below 0.99.

The limit 0.7 comes from the article. The other two come from trials of Axilentra.

The warning says what was noticed, and what to do. If a mean or a standard deviation seems to be wrong, its
first advice is to subtract the mean from the predictors of a regression. Chapter 10 shows how much this can
help. Otherwise, use a sampler.

```python
import warnings


def approximate_model(model):
    """Return the approximation, and say whether there was a warning."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = gaussian_variational_inference(model)
    return result, len(caught) > 0


with pm.Model() as related:
    pm.MvNormal("x", [0, 0], [[1, 0.8], [0.8, 1]])  # the correlation 0.8

for name, model in (("pipe", pipe), ("correlation 0.8", related)):
    result, warned = approximate_model(model)
    print(f"{name}: correction above 0.15: {result.correction > 0.15}, warning: {warned}")
print("standard deviations:", result.standard_deviations["x"].round(1), "instead of 1")
```

```text
pipe: correction above 0.15: False, warning: False
correlation 0.8: correction above 0.15: True, warning: True
standard deviations: [0.6 0.6] instead of 1
```

(`pm.MvNormal` is a normal distribution for several numbers. It gets the means and a table: the variances
are on the diagonal, and the other entries contain the correlation times both standard deviations.)

The warning works: the function does not know the exact answer, and still notices that the widths are
wrong.

```{figure} assets/variational_inference_ratios.svg
:alt: Two scatter plots of 2,000 draws of the approximation for two unknown numbers with the ellipse of the target. The size of each point shows its ratio. Left, for the correlation 0.3, all points have a similar size. Right, for the correlation 0.8, most points are tiny, and a few very large ones lie in the upper right and in the lower left corner of the cloud, near the long axis of the ellipse.

Draws from the approximation, with the size of their ratio. Left: the correlation 0.3, and all draws count
nearly the same. Right: the correlation 0.8. A few draws at the edge count most, because the target
continues there.
```

### What the function cannot see

**No warning does not prove that the result is right.** There are three known gaps:

- *Heavy tails.* If the target has more extreme values than a bell curve, the draws from $q$ rarely get
  there.
- *A second peak.* If the target has two separate hills, $q$ sits on one of them. No draw reaches the other
  one, so nothing looks wrong.
- *Quantities that you calculate yourself.* The function checks only the variables of the model.

The third gap is easy to overlook. Here are 20 unknown numbers. Each pair has only the small correlation
0.1. You want to know their sum.

```python
table = np.full((20, 20), 0.1) + 0.9 * np.eye(20)  # 1 on the diagonal, and 0.1 elsewhere
with pm.Model() as many:
    pm.MvNormal("x", np.zeros(20), table)

result, _ = approximate_model(many)
total = result.draws["x"].sum(axis=1)
print("correction below 0.15:", result.correction < 0.15)
print(f"standard deviation of x[0]: {result.standard_deviations['x'][0]:.2f} instead of 1")
print(f"standard deviation of the sum: {total.std():.1f} instead of {np.sqrt(table.sum()):.1f}")
```

```text
correction below 0.15: True
standard deviation of x[0]: 0.96 instead of 1
standard deviation of the sum: 4.3 instead of 7.6
```

Each single number is almost right, but the sum is much too certain. Where does the error come from? The
exact variance of the sum is 20 from the single numbers, plus $2 \cdot 0.1$ for each of the 190 pairs. This
is $20 + 38 = 58$, and $\sqrt{58} = 7.6$. The approximation leaves out all pairs. Each one is unimportant,
but together they are almost two thirds of the variance.

The function did not check the sum. In eight of ten runs with different seeds, there was no warning at all.

**The remedy for checking:** put the sum into the model, with `pm.Deterministic("total",
pm.math.sum(x))`. Then the function checks it too. This does not repair the result. It only tells you that
you need a sampler.

### Exercises

1. Four draws have the ratios 2, 2, 2, and 2. Calculate how many draws they are worth.
2. The values are 1, 2, and 3, and the ratios are 1, 2, and 1. Calculate the plain and the weighted average.
   Does this prove that the approximation is good?
3. The lower bound has been flat for 10,000 steps, and `pareto_shape` is 0.9 with a
   `relative_effective_size` of 0.3. What do you conclude?
4. Add the sum to the model with 20 numbers, and run it again. What does `correction` say now?

### Solutions

1. $8^2 / (4 \cdot 4) = 4$. All draws count fully, so these draws show no difference between $q$
   and the target.
2. Both are 2: $(1 + 4 + 3)/4 = 2$. It proves nothing. The mean fits, but the standard deviation may be wrong.
   Here, the weights prefer the middle value, so the target is narrower than $q$.
3. The search is finished, but the approximation is bad. More steps do not help. Use `no_u_turn_sampling`.
4. Write `x = pm.MvNormal(...)`, and then `pm.Deterministic("total", pm.math.sum(x))`. The correction is now
   about 0.7, and there is a warning. The standard deviation of the sum stays 4.3.

(is-the-uncertainty-always-too-small)=

## 8. Is the uncertainty always too small?

**Goal.** You can explain how the function treats quantities with limits, and why its uncertainty can also
be too large.

**You need** chapters 3 to 5, and chapter 7 for the code.

### A bell curve for the logarithm

Many unknown numbers are positive: a waiting time, a standard deviation, a speed. In chapter 1, we saw the
problem: a bell curve also allows impossible values. There is a simple way out. If $x$ is positive, its
logarithm $\zeta = \ln x$ (zeta) can be any number. So use the bell curve for $\zeta$, and calculate $x =
e^\zeta$ at the end. Then $x$ is always positive.

The function does this by itself. For a share between 0 and 1, it uses the logit.

So in the original unit, the approximation is not a bell curve. It is the curve that you get if the
logarithm is normal: steep on the left, with a long tail on the right.

### By hand: a waiting time

The target is the *exponential distribution* with the mean 1. Its density is $e^{-x}$ for positive $x$. Its
standard deviation is also 1.

*The density of the logarithm.* A small step of $\zeta$ corresponds to a step of $x$ that is $x$ times as
large. So the density of $\zeta$ is $e^{-x} \cdot x$, and its logarithm is $\ln x - x = \zeta - e^\zeta$.

*The ELBO.* We need the average of this for $\zeta$ from $N(m, w^2)$. The average of $\zeta$ is $m$. For the
average of $e^\zeta$, there is a known formula: $e^{m + w^2/2}$. Together with the entropy:

$$
\text{ELBO} = m - e^{m + w^2/2} + \ln w + \text{constant} .
$$

*The top.* Both slopes must be 0:

- for $m$: $1 - e^{m + w^2/2} = 0$, so $e^{m + w^2/2} = 1$;
- for $\ln w$: $1 - w^2 \, e^{m + w^2/2} = 0$. With the first line, $w^2 = 1$.

So $w = 1$ and $m = -\frac12$. Now go back to $x$. Its mean is $e^{m + w^2/2} = 1$, which is **exact**. Its
standard deviation is $\sqrt{e^{w^2} - 1}$ times the mean, which is $\sqrt{e - 1} = 1.31$. The true
value is 1. So the uncertainty is **31% too large**.

### Too large and too small at once

Look at the ends of the distribution:

| | Exact | Approximation |
| --- | --- | --- |
| $x$ is above 5 | $e^{-5} = 0.0067$ | 0.0175 |
| $x$ is below 0.05 | $1 - e^{-0.05} = 0.0488$ | 0.0063 |

Very long times are almost three times as common in the approximation. Very short times are almost eight times
too rare. (For the approximation, compare $\ln 5 = 1.609$ with the center $-0.5$: the distance is 2.109
widths, and 1.75% lies above this.)

So the sentence "variational inference always gives too little uncertainty" is wrong. It is true for each
single number if the target is a bell curve with correlations. But even then, a quantity that you
calculate from several numbers can get too much uncertainty, such as the difference in chapter 4. And for
skewed targets, the error of a single number can go in both directions.

```{figure} assets/variational_inference_skewed.svg
:alt: Two panels. Left, the densities of a waiting time from 0 to 6. The exact curve starts at 1 and falls evenly. The approximation starts at 0, rises steeply to about 1.1 at 0.2, falls below the exact curve at about 0.9, and is slightly above it again beyond 4. Right, the same two distributions for the logarithm of the waiting time from -6 to 3. The exact curve leans to the right and has a long tail on the left, and the approximation is a symmetric bell curve around -0.5.

The same target and the same approximation. Left: as a waiting time. Right: as a logarithm, where the
search takes place.
```

```python
with pm.Model() as waiting:
    pm.Exponential("time", 1)

result, warned = approximate_model(waiting)
print(f"mean {result.means['time']:.1f}, standard deviation", end=" ")
print(f"{result.standard_deviations['time']:.1f}, warning: {warned}")
bell = stats.norm(-0.5, 1)
print(f"above 5:    exact {np.exp(-5):.4f}, approximation {bell.sf(np.log(5)):.4f}")
print(f"below 0.05: exact {1 - np.exp(-0.05):.4f}, approximation {bell.cdf(np.log(0.05)):.4f}")
```

```text
mean 1.0, standard deviation 1.3, warning: True
above 5:    exact 0.0067, approximation 0.0175
below 0.05: exact 0.0488, approximation 0.0063
```

The function notices the problem here, because the weights would change the standard deviation by more than
15%.

### More data help

The *gamma distribution* with the shape $a$ is the sum of $a$ such waiting times. For it, the same
calculation gives $w^2 = 1/a$, and a relative standard deviation of $\sqrt{e^{1/a} - 1}$ instead of
$\sqrt{1/a}$. For $a = 1$, this is 1.31 instead of 1. For $a = 50$, it is 0.1421 instead of 0.1414. The
target has become almost a bell curve, and so the approximation is almost perfect. Posteriors often behave
like this: with more data, they come closer to a bell curve.

But be careful. This helps only against a wrong *shape*. With several unknown numbers, the posterior becomes
a bell curve that can still be tilted, as in chapter 4. More data do not remove a correlation. Chapter 10 has
an example.

### Exercises

1. Calculate the relative standard deviation for $a = 2$, exactly and in the approximation.
2. For the waiting time, calculate the median of the approximation. The exact one is $\ln 2 = 0.693$.
3. Why does the function not simply use a bell curve for $x$ itself?

### Solutions

1. Exactly: $\sqrt{1/2} = 0.707$. Approximation: $\sqrt{e^{0.5} - 1} = \sqrt{0.6487} = 0.805$.
2. The median of $\zeta$ is $-0.5$. The logarithm keeps the order of numbers, so the median of $x$ is
   $e^{-0.5} = 0.607$. This is 12% too small, although the mean is exact.
3. Then it would allow negative waiting times. There, the target is 0, and the KL would be infinite.

(a-comparison-with-sampling)=

## 9. A comparison with sampling

**Goal.** You can compare an approximation with a sampler on two real models, and decide which result to
use.

**You need** chapters 7 and 8, the seals from
[chapter 14 of the first guide](bayesian_sampling.md#when-does-a-seal-fail), and the eight schools from
[chapter 6 of the second guide](hierarchical_models.md#a-prior-for-the-spread).

### The seals

Ten seals were tested at each of six pressures. The chance of a failure follows a logistic curve with a
level $a$ and a steepness $b$. We also want the chance of a failure at 4 bar. Because of the warning in
chapter 7, we put this quantity into the model.

```python
from axilentra.probability import no_u_turn_sampling

pressure = np.array([2, 3, 4, 5, 6, 7])
failures = np.array([0, 1, 3, 6, 8, 10])

with pm.Model() as seals:
    level = pm.Normal("level", 0, 5)
    steepness = pm.Normal("steepness", 0, 5)
    pm.Binomial("failures", 10, logit_p=level + steepness * (pressure - 4.5), observed=failures)
    pm.Deterministic("chance", pm.math.invlogit(level - 0.5 * steepness))  # at 4 bar

fast, warned = approximate_model(seals)
sample = no_u_turn_sampling(seals, 2000)
print("           approximation    sampling")
for name in ("level", "steepness", "chance"):
    left = f"{fast.means[name]:6.2f} ({fast.standard_deviations[name]:.2f})"
    right = f"{sample.draws[name].mean():6.2f} ({sample.draws[name].std():.2f})"
    print(f"{name:10} {left} {right}")
print("warning:", warned)
```

```text
           approximation    sampling
level       -0.30 (0.39)  -0.32 (0.40)
steepness    1.53 (0.33)   1.54 (0.36)
chance       0.26 (0.08)   0.26 (0.08)
warning: False
```

The numbers in parentheses are standard deviations. The means agree well. The steepness is a little too
certain, by about 8%. For most purposes, this is good enough, and the function gives no warning.

### The eight schools

Eight schools measured the effect of a course. The model has a mean, a spread between the schools, and an
effect for each school. We write it in the non-centered form from
[chapter 8 of the second guide](hierarchical_models.md#two-ways-to-write-the-same-model).

```python
from axilentra.probability import hierarchical_normal_model

estimates = np.array([28, 8, -3, 7, -1, 1, 18, 12])
errors = np.array([15, 10, 16, 11, 9, 11, 10, 18])

with pm.Model() as schools:
    mean = pm.Flat("mean")
    spread = pm.HalfCauchy("spread", 11)
    z = pm.Normal("z", 0, 1, shape=8)
    effects = pm.Deterministic("effects", mean + spread * z)
    pm.Normal("estimates", effects, errors, observed=estimates)

rough, warned = approximate_model(schools)
exact = hierarchical_normal_model(estimates, errors, 8000)
print("          approximation    sampling")
for name, first, second in (
    ("mean", rough.draws["mean"], exact.mean),
    ("spread", rough.draws["spread"], exact.spread),
    ("school A", rough.draws["effects"][:, 0], exact.effects[:, 0]),
):
    print(f"{name:8} {first.mean():6.1f} ({first.std():.1f})  {second.mean():6.1f} ({second.std():.1f})")
print("warning:", warned)
```

```text
          approximation    sampling
mean        7.7 (4.0)     7.8 (4.7)
spread      3.8 (2.9)     4.9 (4.0)
school A    8.9 (6.2)    10.2 (7.2)
warning: True
```

Here, the approximation is not good enough. For the mean of all schools, only the center is right. Its
standard deviation is 4.0 instead of 4.7. The spread is too small and much too certain, and so the effect
in school A is pulled too far toward the others.

The reason is the structure of the model. Its unknown numbers are the mean, the spread, and the eight $z$.
The data connect them: for example, a larger spread needs smaller $z$ for the same effects. The
approximation treats them as independent. The effects are calculated from them, so in the approximation,
they still depend on the mean and the spread. But they inherit the errors. The function gives a warning.

```{figure} assets/variational_inference_comparison.svg
:alt: Two panels with horizontal 95% intervals, blue for sampling and orange for the approximation. Left, the seals: for the level, the steepness, and the chance at 4 bar, both intervals are nearly equal. Right, the eight schools: for the mean, the spread, and the effect in school A, the orange intervals are shorter than the blue ones, most clearly on the upper side of the spread and of school A.

The 95% intervals of both methods. Left: the seals. Right: the eight schools.
```

### Which result do you use?

The rule is simple. If there is a warning, follow its advice first: for example, subtract the mean from the
predictors of a regression, or check the formula of a derived value. If the warning stays, use the sampler.
If there is no warning, the approximation is a good first look. For a conclusion that matters, run the sampler once as well.

### Exercises

1. Which result do you use for the eight schools, and why?
2. By how many percent is the standard deviation of school A too small in the approximation?
3. You want the difference of school A and school C. What do you have to do before you trust the
   approximation?

### Solutions

1. The sampler, or `hierarchical_normal_model`. The approximation gives a warning, and its spread is clearly
   too small.
2. From the table, about $1 - 6.2/7.2 = 14\%$.
3. Add `pm.Deterministic("difference", effects[0] - effects[2])` to the model and look at the warning. But
   here, the function has already warned, so use the sampler.

(when-to-use-which-method)=

## 10. When to use which method

**Goal.** You can choose between the methods and name the limits of an approximation.

**You need** all earlier chapters.

### The comparison

| | Sampling | Variational inference |
| --- | --- | --- |
| What it gives | draws from the posterior itself | the best member of a simple family |
| With more computing time | the random error goes to 0 | the error of the family remains |
| Relations between unknown numbers | included | ignored |
| How you notice problems | R-hat, effective size, divergent steps | `ConvergenceError`, `correction`, `pareto_shape` |
| What it can miss | a separate second peak | the same, and heavy tails, and sums of many numbers |

### Recommendations

- **Sample by default.** If `no_u_turn_sampling` finishes in a time that you can accept, its result is
  better.
- **Approximate for a first look,** if the sampler is slow for your model. While you still build the model, a
  rough answer can be enough.
- **Approximate if sampling takes hours,** and if the unknown numbers are not closely related. With very much
  data, a single slope takes long, and a sampler needs many of them. Then the posterior is often close to a
  bell curve. But the approximation is good only if this bell curve is not tilted. See the example below.
- **Do not use it to escape from divergent steps.** They warn that the sampler may not reach a part of
  the posterior, as in the funnel. A bell curve without relations does not fit such a shape either, and it has
  no divergent steps that could tell you. First try a larger `target_accept`. If that does not help, write the
  model in another form, as in [chapter 8 of the second guide](hierarchical_models.md#two-ways-to-write-the-same-model).
- **Do not expect speed for small models.** In this guide, the approximation took about as long as the
  sampler, or longer. It makes 20,000 steps with 10 slopes each.

### Much data, and still wrong

Take the seals again, but test 10,000 of them at each pressure instead of 10. We tried this with invented
data, for which the line is $-0.3 + 1.5 \cdot (\text{pressure} - 4.5)$. Now write the line without
subtracting 4.5, so as level plus steepness times pressure. The level is then the value at 0 bar, far away
from all tests. A steeper line needs a lower level there, and the correlation between both is $-0.97$.

Formula {eq}`vi-correlation` gives the factor $\sqrt{1 - 0.97^2} = 0.24$. So the standard deviations must be
about four times too small, although there are 60,000 tests. And this is what happens:

| | Sampling | Approximation |
| --- | --- | --- |
| Standard deviation of the level | 0.054 | 0.012 |
| Standard deviation of the steepness | 0.0113 | 0.0025 |

The function gives a warning, and it advises to subtract the mean from the predictors. This is right: with
$\text{pressure} - 4.5$, the correlation is only $-0.16$, and both methods agree within about 4%.

### A checklist

Before you use an approximation, answer these questions:

- Are the data part of the model? If you forget the argument `observed`, the result is only what you assumed
  before, and no warning has to appear.
- Did I subtract the mean from the predictors of a regression?
- Is there a `ConvergenceWarning`? Then follow its advice, and use the sampler if the warning stays.
- Did the sampler have divergent steps with this model? Then solve this first, with a larger
  `target_accept` or another form of the model.
- Are all quantities that I report part of the model?
- Is one of my questions about rare, extreme values? Then the shape of the tail matters, and a bell curve
  is a bad witness.
- Could there be two separate explanations for the data, so two peaks?
- Did I compare with a sampler at least once, maybe on a smaller part of the data?

### Exercises

1. You want to know the probability that a dike is too low in the next 100 years. This is a question about
   extreme values. Do you use variational inference?
2. A model has 50,000 unknown numbers, and a sampler would take a week. You need the means for a first
   ranking. What do you do?
3. A colleague runs the approximation with 200,000 iterations instead of 20,000, "to make the standard
   deviations right". Does this help?

### Solutions

1. No. The answer depends on the tail, which is the weakest part of the approximation.
2. Use the approximation. The means are often good. Do not report the standard deviations without a check, for
   example with a sampler on a smaller model.
3. No, if the search has already arrived. Then it only finds the same best bell curves more precisely. The
   error comes from the family.

## What you can do now

You can explain what a variational method optimizes, and you can read its warnings. The
[theory page of `gaussian_variational_inference`](../probability/gaussian_variational_inference.md) contains
the exact definition, all limits, and more examples.

If you want to go further:

- [Learning from few data](../../tutorials/tutorial-21-learning-from-few-data.md) is a tutorial with
  two notebooks. The advanced one compares the approximation with exact numbers.
- Blei and others {footcite:p}`blei-2017` give a readable overview of the whole field.
- Kucukelbir and others {footcite:p}`kucukelbir-2017` describe the method of chapter 6, with a comparison of
  normal families with and without correlations.
- Yao and others {footcite:p}`yao-2018` explain the check with the Pareto shape.
- Kingma and Ba {footcite:p}`kingma-2015` introduce Adam, and Bottou and others {footcite:p}`bottou-2018`
  explain searches with noisy slopes in general.

## References and Further Reading

```{footbibliography}
```
