# Bayesian sampling, step by step

A small workshop makes rubber seals for water pipes. It tests four seals at a high pressure, and three of
them hold. Do 75% of all its seals hold? After four tests, nobody would bet on it. Maybe it is 60%, maybe
90%. The *Bayesian* way of thinking gives every possible answer a number that says how plausible it is.
It tells you not only the best answer, but also how sure you can be.

For a question with one unknown number, you can calculate this with a pencil. For ten unknown numbers,
even the largest computer cannot try all combinations. Then a computer uses a trick: it walks through the
possible answers at random, and visits plausible answers more often. This guide leads you from the pencil
to such a walk, and to the method that most programs use for it today, the *no-U-turn sampler*. At the
end, you can write a model of your own, let Axilentra draw from it, and judge whether you can trust the
result.

**Who it is for.** You need school mathematics: fractions, powers, logarithms, averages, and graphs. You
should have seen the bell curve of the normal distribution. Everything else is explained before it is
used. Basic Python with NumPy helps with the code, but you can follow the ideas without it.

**How to read it.** Each chapter needs the earlier ones, so start at the beginning. Calculate the
examples on paper. Solve the exercises before you look at the solutions, which follow directly after
them. Chapters 7 to 10 are the heart of the guide and the hardest part. Take your time there.

| Chapter | You learn |
| --- | --- |
| [1](#probability-as-a-degree-of-certainty) | to write down how sure you are, and to change it |
| [2](#bayes-rule) | the rule behind this, and its most common mistake |
| [3](#prior-likelihood-and-posterior) | to compare many possible answers |
| [4](#continuous-quantities) | to do the same for a quantity with any value |
| [5](#why-a-grid-is-not-enough) | why this is too slow for many unknown numbers |
| [6](#averages-of-random-draws) | to replace a calculation by random draws |
| [7](#markov-chains) | what draws are worth that depend on each other |
| [8](#the-metropolis-algorithm) | to write your first sampler |
| [9](#moving-with-the-slope) | to take long steps in a good direction |
| [10](#when-to-turn-back) | how the no-U-turn sampler knows when to stop |
| [11](#do-the-chains-agree) | to read the numbers that judge a sampler |
| [12](#divergent-steps-and-the-funnel) | to recognize a model that is hard to sample |
| [13](#a-first-model-in-pymc) | to write a model and use `no_u_turn_sampling` |
| [14](#when-does-a-seal-fail) | to do a complete study, from question to answer |
| [15](#mistakes-limits-and-questions) | which mistakes to avoid |

## Before you start

### Four reminders

**Average.** Add the values and divide by their number. The average of 1, 2, and 6 is $9/3 = 3$. Another
word for it is *mean*.

**Variance and standard deviation.** They say how far values lie from their average. Take the distances
from the average, here $-2$, $-1$, and 3. Square them, which gives 4, 1, and 9, and take the average of
the squares: $14/3 \approx 4.67$. This is the *variance*. Its square root, here 2.16, is the *standard
deviation*. It has the same unit as the values. (Sometimes, one divides by the number of values minus
one. We say so when it happens.)

**The bell curve.** Many quantities follow the *normal distribution*. It has a center and a standard
deviation. About 68% of the values are at most one standard deviation away from the center, and 95% at
most 1.96.

**The number $e$ and the logarithm.** The number $e$ is about 2.718. The natural logarithm $\ln$ turns
$e^x$ around: if $e^x = y$, then $x = \ln y$. Two rules are enough for us: $\ln(ab) = \ln a + \ln b$ and
$\ln(a^b) = b \ln a$.

### Notation and code

- $\approx$ means "about equal".
- $P(\dots)$ is the probability of what is written in the parentheses. It is a number from 0 (impossible)
  to 1 (certain).

All code blocks belong together: a later block uses what an earlier one has defined. Chapters 1 to 12
need only NumPy. Chapters 13 and 14 need Axilentra with the optional package PyMC:

```bash
pip install "axilentra[pymc]"
```

```python
import math
import warnings

import numpy as np
```

All data in this guide are invented.

(probability-as-a-degree-of-certainty)=

## 1. Probability as a degree of certainty

**Goal.** You can express with a number how sure you are, and change this number after an observation.
This chapter needs no earlier one.

### Two boxes without a label

In the storeroom of the workshop, there are two boxes of seals. In box A, 3 of 4 seals are blue, and the
others are black. In box B, only 1 of 4 is blue. The labels have fallen off. You take one of the boxes.
Which one is it?

You do not know, and nothing speaks for one of them. So you say: A and B are equally plausible, 1/2 each.
Here, the probability does not describe the box. The box is already on the table, and it *is* A or B. The
probability describes *your knowledge*. Somebody who packed the box would give another number.

Now take a seal out of the box without looking first. It is blue. This speaks for box A, where blue is
common. But how much?

### Count the cases

Imagine that you do all of this 8 times: take a box, then a seal. On average,

- you take box A 4 times, and then get blue 3 times and black once;
- you take box B 4 times, and then get blue once and black 3 times.

You have seen a blue seal. So only the 4 cases with a blue seal remain. Box A is behind 3 of them. After
the blue seal, your certainty for box A is $3/4$.

### The recipe

You can do the same without counting. For each possible answer, multiply two numbers: how sure you were
before, and how well this answer predicts what you saw. Then divide by the sum, so that all certainties
together are 1 again:

$$
\text{new certainty of A} = \frac{\text{old certainty of A} \cdot \text{chance of blue in A}}{\text{the same product for A} + \text{the same product for B}} .
$$ (bs-update)

With our numbers:

$$
\frac{\frac12 \cdot \frac34}{\frac12 \cdot \frac34 + \frac12 \cdot \frac14} = \frac{3/8}{3/8 + 1/8} = \frac34 .
$$

**A second seal.** Put the seal back, mix, and take one again. It is blue as well. Now the *old*
certainty is no longer 1/2. It is what you know after the first seal, $3/4$ and $1/4$:

$$
\frac{\frac34 \cdot \frac34}{\frac34 \cdot \frac34 + \frac14 \cdot \frac14} = \frac{9/16}{10/16} = \frac{9}{10} .
$$

This is an important idea: *today's result is tomorrow's starting point*.

```{figure} assets/bayesian_sampling_boxes.svg
:alt: Three groups of two bars for the boxes A and B. Before the first seal, both bars are at 0.5. After one blue seal, they are at 0.75 and 0.25. After two blue seals, they are at 0.9 and 0.1.

How sure you are after each blue seal. The two bars together always give 1.
```

### A shortcut with ratios

Compare the two certainties by a ratio. Before the first seal, it is $1 : 1$. Blue is three times as
likely in A as in B. So each blue seal multiplies the ratio by 3: it becomes $3 : 1$, then $9 : 1$. A
ratio of $9 : 1$ means 9 parts of 10, so $9/10$. Such a ratio is called the *odds*.

### In code

The recipe is one multiplication and one division. NumPy does it for all answers at once:

```python
def update(certainty, chance):
    product = certainty * chance
    return product / product.sum()


blue = np.array([3 / 4, 1 / 4])  # the chance of a blue seal in box A and in box B
start = np.array([1 / 2, 1 / 2])
after_one = update(start, blue)
after_two = update(after_one, blue)
print("after one blue seal:", after_one)
print("after two blue seals:", after_two)
```

```text
after one blue seal: [0.75 0.25]
after two blue seals: [0.9 0.1]
```

### Exercises

1. You take one seal, and it is black. How sure are you now that the box is A?
2. You take a blue seal, put it back, and then take a black one. What do you know now? Does the order of
   the two seals matter?
3. How many blue seals in a row do you need to be more than 99% sure of box A? Use the ratios.

### Solutions

1. Black has the chance $1/4$ in A and $3/4$ in B. The result is
   $\frac{1/2 \cdot 1/4}{1/2 \cdot 1/4 + 1/2 \cdot 3/4} = \frac{1/8}{4/8} = \frac14$.
2. Blue multiplies the ratio by 3, and black divides it by 3. So you are back at $1 : 1$, which is $1/2$
   for each box. The order does not matter, because it does not matter in a multiplication.
3. After $n$ blue seals, the ratio is $3^n : 1$. For 99%, you need at least $99 : 1$. Four blue seals
   give only $3^4 = 81$, and five give $3^5 = 243$. So you need five, and your certainty is then
   $243/244 \approx 0.996$.

(bayes-rule)=

## 2. Bayes' rule

**Goal.** You can write the recipe of chapter 1 as a formula, and you do not confuse "the chance of an
alarm if the seal is faulty" with "the chance that the seal is faulty if there is an alarm". You need
chapter 1.

### Probability under a condition

Write $P(D \mid H)$ for the probability of $D$ *if* $H$ is true. Read the bar as "if" or "given". In
chapter 1, $P(\text{blue} \mid A) = 3/4$ is the chance of a blue seal if the box is A. And
$P(A \mid \text{blue})$ is the certainty for box A after a blue seal. The two are different questions. It
is a coincidence that both answers were $3/4$.

The chance that both $H$ and $D$ happen is the chance of $H$, times the chance of $D$ if $H$ is true:
$P(H) \, P(D \mid H)$. You can also start with $D$: $P(D) \, P(H \mid D)$. Both describe the same event,
so they are equal:

$$
P(D) \, P(H \mid D) = P(H) \, P(D \mid H) .
$$

Divide by $P(D)$:

$$
P(H \mid D) = \frac{P(H) \, P(D \mid H)}{P(D)} .
$$ (bs-bayes)

This is *Bayes' rule*. $H$ stands for a possible answer (a *hypothesis*), and $D$ for what you observed
(the *data*). It is exactly the recipe {eq}`bs-update`: old certainty times prediction, divided by a sum.
The sum is $P(D)$, the chance of the data over all possible answers.

### An alarm that is usually wrong

The workshop has a fast test for its seals. 1% of all seals are faulty. The test finds 90% of the faulty
seals. But for 5% of the good seals, it also gives an alarm.

The test gives an alarm. Is the seal faulty? Many people say: yes, probably, since the test is good.
Count 1000 seals:

- 10 are faulty. The test gives an alarm for 9 of them.
- 990 are good. The test gives an alarm for 5% of them, which is 49.5 on average.

So there are 58.5 alarms, and only 9 of them are right. Therefore

$$
P(\text{faulty} \mid \text{alarm}) = \frac{0.01 \cdot 0.9}{0.01 \cdot 0.9 + 0.99 \cdot 0.05} = \frac{0.009}{0.0585} = \frac{2}{13} \approx 0.154 .
$$

Most alarms are false, because there are so many more good seals. The chance of an alarm if the seal is
faulty is 90%. The chance that the seal is faulty if there is an alarm is only 15%. Confusing the two is
one of the most common mistakes in statistics.

```{figure} assets/bayesian_sampling_alarms.svg
:alt: A grid of 1000 small squares for 1000 seals. Ten squares at the left edge are faulty seals, nine of them dark orange for a correct alarm and one dark gray without an alarm. Next to them, 50 squares are light orange for false alarms. All other squares are pale for good seals without an alarm.

1000 seals. The false alarms (light orange, rounded from 49.5 to 50) are far more numerous than the
correct ones (dark orange).
```

Is the test useless? No. Before the test, the certainty of a fault was 1%. Now it is 15%. Test the same
seal with a second method that makes its mistakes independently of the first one, with the same two error
rates. If it also gives an alarm, start with 2/13:

$$
\frac{\frac{2}{13} \cdot 0.9}{\frac{2}{13} \cdot 0.9 + \frac{11}{13} \cdot 0.05} = \frac{1.8}{1.8 + 0.55} = \frac{36}{47} \approx 0.766 .
$$

```python
alarm = np.array([0.90, 0.05])  # the chance of an alarm for a faulty and for a good seal
faulty_or_good = np.array([0.01, 0.99])
for _ in range(2):
    faulty_or_good = update(faulty_or_good, alarm)
    print("faulty after an alarm:", faulty_or_good[0].round(3))
```

```text
faulty after an alarm: 0.154
faulty after an alarm: 0.766
```

### Exercises

1. In another workshop, 10% of the seals are faulty. The test is the same. How sure are you of a fault
   after one alarm?
2. Back to 1% faulty seals. The test gives *no* alarm. How likely is a fault now?
3. You repeat the *same* test on the same seal. Its false alarms come from dirt that stays on the seal,
   so it always gives the same answer twice. What does the second alarm tell you?

### Solutions

1. $\frac{0.1 \cdot 0.9}{0.1 \cdot 0.9 + 0.9 \cdot 0.05} = \frac{0.09}{0.135} = \frac23$. The same alarm
   means much more, because faults are more common.
2. The chance of no alarm is 0.1 for a faulty seal and 0.95 for a good one. The result is
   $\frac{0.01 \cdot 0.1}{0.01 \cdot 0.1 + 0.99 \cdot 0.95} = \frac{0.001}{0.9415} \approx 0.0011$, about
   1 in 940.
3. Nothing. After the first alarm, a second one is certain, whether the seal is faulty or not. Both
   chances are 1, so the multiplication changes nothing, and you stay at 15%. Multiply the chances of
   several observations only if they are independent.

(prior-likelihood-and-posterior)=

## 3. Prior, likelihood, and posterior

**Goal.** You can apply Bayes' rule to an unknown *number*, and you know the three words that appear in
every Bayesian text. You need chapters 1 and 2.

### From two boxes to five

Back to the question from the beginning. Let $p$ be the share of all seals that hold the pressure. You
tested four seals, and three held. What do you know about $p$?

Treat the possible values of $p$ like boxes without a label. To keep it small, allow only five values:
0.1, 0.3, 0.5, 0.7, and 0.9. In the "box" 0.7, 70% of the seals hold. Before the test, all five are
equally plausible, so each has the certainty 1/5.

How well does each value predict the test? Suppose that the seals hold or fail independently. The results
"holds, holds, fails, holds" have the chance $p \cdot p \cdot (1 - p) \cdot p = p^3 (1 - p)$. The failure
could also have come first, second, or last. So there are four orders with the same chance, and three of
four seals hold with the chance $4 p^3 (1 - p)$.

Now use the recipe. The factor 4 is the same for every $p$, so it cancels when you divide by the sum.
Leave it out:

| $p$ | before | $p^3 (1 - p)$ | divided by the sum |
| --- | --- | --- | --- |
| 0.1 | 0.2 | 0.0009 | 0.0035 |
| 0.3 | 0.2 | 0.0189 | 0.0732 |
| 0.5 | 0.2 | 0.0625 | 0.2422 |
| 0.7 | 0.2 | 0.1029 | 0.3987 |
| 0.9 | 0.2 | 0.0729 | 0.2824 |
| sum | 1 | 0.2581 | 1 |

(The equal numbers 0.2 also cancel. So we can divide the third column directly by its sum.)

The value 0.7 is the most plausible one, but 0.5 and 0.9 are not far behind. Even 0.3 is possible. Four
tests are not much.

### Three words

- The *prior* is what you know before the data: the second column.
- The *likelihood* says how well each value predicts the data: the third column. It is not a
  distribution: its sum is not 1, and it does not have to be.
- The *posterior* is what you know after the data: the last column.

With these words, and with $\theta$ (the Greek letter "theta") for any unknown number, Bayes' rule is

$$
\text{posterior}(\theta) = \frac{\text{prior}(\theta) \cdot \text{likelihood}(\theta)}{\text{sum of prior} \cdot \text{likelihood over all values of } \theta} .
$$ (bs-posterior)

A list of values with this calculation is called a *grid*.

```{figure} assets/bayesian_sampling_grid.svg
:alt: Three bar charts for the five shares 0.1 to 0.9. The prior has five equal bars of 0.2. The likelihood rises from almost 0 to its highest bar at 0.7 and falls a little at 0.9. The posterior has the same shape as the likelihood, with the bars 0.00, 0.07, 0.24, 0.40, and 0.28.

Prior times likelihood, divided by the sum, gives the posterior. Here, the prior is flat, so the
posterior has the shape of the likelihood.
```

### What to do with a posterior

The posterior is the complete answer. You can shorten it in several ways. Its *mean* is the average of
the values, weighted by their certainty:

$$
0.1 \cdot 0.0035 + 0.3 \cdot 0.0732 + 0.5 \cdot 0.2422 + 0.7 \cdot 0.3987 + 0.9 \cdot 0.2824 \approx 0.677 .
$$

This is also the chance that the *next* seal holds. To see why, think of the boxes again: with the
certainty 0.3987 you are in the box where 70% hold, and so on.

Another short answer is a probability: $p$ is above 0.6 with the certainty
$0.3987 + 0.2824 \approx 0.68$.

```python
shares = np.array([0.1, 0.3, 0.5, 0.7, 0.9])
flat = np.ones(5) / 5
posterior = update(flat, shares**3 * (1 - shares))
print("posterior:", posterior.round(4))
print("mean:", np.sum(shares * posterior).round(3))
```

```text
posterior: [0.0035 0.0732 0.2422 0.3987 0.2824]
mean: 0.677
```

### Where does the prior come from?

It is a part of your model, like the assumption that the seals are independent. Say what you assume, and
why. Sometimes you have experience: most workshops have a share between 0.5 and 0.9. Sometimes you want a
prior that says little. With much data, different sensible priors lead to almost the same posterior. With
little data, they do not, and then it is honest to show this. Exercise 1 is a first example.

### Exercises

1. The master of the workshop believes that values in the middle are more plausible. Her prior has the
   ratio $1 : 2 : 3 : 2 : 1$. Calculate the posterior.
2. Another workshop tests two seals, and both hold. Use the flat prior. What is the posterior? How likely
   is it that the next seal holds?
3. Start again with the flat prior. Use first the three seals that held, and then the one that failed. Do
   you get the same posterior as in the table?

### Solutions

1. Multiply $p^3(1-p)$ by 1, 2, 3, 2, 1. This gives 0.0009, 0.0378, 0.1875, 0.2058, and 0.0729, with the
   sum 0.5049. The posterior is 0.0018, 0.0749, 0.3714, 0.4076, and 0.1444. The middle value has gained,
   but 0.7 is still the most plausible one.
2. The likelihood is $p^2$: 0.01, 0.09, 0.25, 0.49, 0.81, with the sum 1.65. The posterior is 0.006,
   0.055, 0.152, 0.297, and 0.491. Its mean is
   $0.1 \cdot 0.006 + 0.3 \cdot 0.055 + 0.5 \cdot 0.152 + 0.7 \cdot 0.297 + 0.9 \cdot 0.491 \approx 0.74$.
3. Yes. The first step multiplies by $p^3$, the second one by $1 - p$. Together, this is $p^3(1-p)$. Only
   the product matters, and dividing by a sum in between changes nothing.

(continuous-quantities)=

## 4. Continuous quantities

**Goal.** You can work with an unknown number that can have *any* value, report an interval for it, and
combine a guess with a measurement. You need chapter 3.

### From bars to a curve

The share of seals that hold does not have to be 0.1, 0.3, and so on. It can be 0.64 or 0.6412. So use
more and narrower bars: ten, a hundred, a thousand. But then each bar gets a smaller and smaller
certainty. With 1000 bars, each one has about a thousandth.

The remedy is to look at the certainty *per width*. Divide the certainty of each bar by its width. This
number does not shrink when the bars become narrower. The heights approach a smooth curve, the *density*.
You read a density like this:

- It is high where values are plausible.
- The *area* below it, between two values, is the probability of this range.
- The whole area is 1.
- A density is not a probability. It can be larger than 1.

With a flat prior between 0 and 1, the posterior of the share has the shape $p^3(1 - p)$. The area below
this curve is $1/20$ (you can check this with many narrow bars, as the code below does). Divide by it,
and the area becomes 1. So the density of the posterior is $20 p^3 (1 - p)$.

### In the middle: median and quantiles

To describe a distribution in a few numbers, we need one more idea. Take the five values 1, 2, 4, 7,
and 9. The value 4 is in the middle: as many values lie below it as above it, two on each side. It is the
*median*. It is a special *quantile*: the quantile for 0.5. The quantile for 0.1 has 10% of the values
below it and 90% above, and so on. For a density, replace "share of the values" by "area on the left".

Two quantiles give an interval. Between the quantile for 2.5% and the one for 97.5% lie 95% of the
certainty. We call it the *95% interval*. It means what you would like it to mean: if the model is right,
the unknown number lies there with the probability 95%.

```python
width = 1 / 1000
fine = np.arange(1000) * width + width / 2  # the centers of 1000 narrow bars
shape = fine**3 * (1 - fine)
print("area below the shape:", np.sum(shape * width).round(4))

certainty = update(np.ones(1000) / 1000, shape)
mean = np.sum(fine * certainty)
deviation = np.sqrt(np.sum((fine - mean) ** 2 * certainty))
print("mean:", mean.round(3), " standard deviation:", deviation.round(3))
print("chance that p is above 0.5:", certainty[fine > 0.5].sum().round(4))
area_on_the_left = np.cumsum(certainty)
print("quantiles:", np.interp([0.025, 0.5, 0.975], area_on_the_left, fine).round(2))
```

```text
area below the shape: 0.05
mean: 0.667  standard deviation: 0.178
chance that p is above 0.5: 0.8125
quantiles: [0.28 0.69 0.95]
```

So after four tests, the share is most likely somewhere between 0.28 and 0.95. This is the honest answer
to the question at the beginning of the guide.

### A guess and a measurement

The next example returns in almost every later chapter. An old pipe is buried in the garden. From old
plans, you guess that it is 10 m long, and your guess has the standard deviation 4 m. Then you measure
with a simple device. It shows 12 m, and its error has the standard deviation 2 m. How long is the pipe?

We describe the guess by a normal distribution with the mean $m$ and the standard deviation $s$. Its
density is

$$
\frac{1}{s \sqrt{2 \pi}} \, e^{-(x - m)^2 / (2 s^2)} ,
$$ (bs-normal)

and we write it as $N(m, s^2)$. Note the square: the second number is the *variance*. So the prior is
$N(10, 4^2)$. The measurement 12 comes from $N(x, 2^2)$, where $x$ is the true length. (A normal
distribution also allows a negative length, here with the chance 0.6%. We accept this small error.)

You could use a grid again. But for two bell curves, there is a formula. Ignore all factors that do not
contain $x$. They cancel at the end. The product of prior and likelihood is $e$ to the power

$$
-\frac12 \left[ \frac{(x - 10)^2}{16} + \frac{(12 - x)^2}{4} \right] .
$$

Multiply out the squares and sort them by $x^2$ and $x$. The bracket contains
$x^2 \left( \frac{1}{16} + \frac14 \right) = \frac{5}{16} x^2$ and
$-2x \left( \frac{10}{16} + \frac{12}{4} \right) = -2x \cdot \frac{58}{16}$. A bell curve with the mean
$m$ and the variance $s^2$ has $x^2 \cdot \frac{1}{s^2}$ and $-2x \cdot \frac{m}{s^2}$ there. So compare:

$$
\frac{1}{s^2} = \frac{5}{16} , \qquad \frac{m}{s^2} = \frac{58}{16} , \qquad \text{so} \quad s^2 = \frac{16}{5} = 3.2 , \quad m = \frac{58}{5} = 11.6 .
$$

The posterior is again a bell curve, $N(11.6, 3.2)$, with the standard deviation
$\sqrt{3.2} \approx 1.79$. The general rule is {footcite:p}`gelman-2013`:

- The *weight* of each piece of information is 1 divided by its variance. Here, the weights are $1/16$
  and $1/4$.
- The new mean is the average of both values with these weights:
  $\frac{10 \cdot 1/16 + 12 \cdot 1/4}{1/16 + 1/4} = 11.6$.
- The weights add up. The new variance is 1 divided by their sum.

The measurement is four times as strong as the guess, so the result is close to it. And the result is
more certain than each of the two alone.

```python
def combine(mean, variance, value, error_variance):
    weights = np.array([1 / variance, 1 / error_variance])
    return np.array([mean, value]) @ weights / weights.sum(), 1 / weights.sum()


print("mean and variance:", np.round(combine(10, 4**2, 12, 2**2), 4))
```

```text
mean and variance: [11.6  3.2]
```

```{figure} assets/bayesian_sampling_density.svg
:alt: Two plots. Left, the density of the share of seals that hold rises from 0 to its highest point 2.1 at 0.75 and falls to 0 at 1. Twenty pale bars follow the curve, and the 95% interval from 0.28 to 0.95 is shaded. Right, three bell curves over the length in meters: a low wide one around 10 for the guess, a higher one around 12 for the measurement, and the highest one around 11.6 for the result.

Left: the density of the share after three of four seals held, with 20 bars and the 95% interval. Right:
the guess, the measurement, and the result for the length of the pipe.
```

### Exercises

1. The plans are more reliable than you thought: the guess has the standard deviation 2 m. What is the
   result now?
2. You have no idea how long the pipe is, and choose $N(10, 100^2)$. What is the result? What does it say
   about such a prior?
3. After the first measurement, you measure again with the same device. It shows 14 m. What do you know
   now? Hint: use the result of the example as the new prior.
4. Find the 95% interval for the length from the result $N(11.6, 3.2)$.

### Solutions

1. Both weights are $1/4$. The mean is $(10 + 12)/2 = 11$, and the variance is $1/(1/2) = 2$.
2. The weights are $1/10000$ and $1/4$. The mean is 11.9992, and the variance is 3.9984. This is almost
   the measurement alone. A very wide prior hardly changes the result.
3. The prior is now $N(11.6, 3.2)$ with the weight $1/3.2 = 5/16$, and the measurement has the weight
   $1/4$. The mean is $\frac{11.6 \cdot 5/16 + 14 \cdot 4/16}{9/16} = \frac{58 + 56}{9} = 12.67$, and the
   variance is $16/9 \approx 1.78$.
4. For a normal distribution, 95% of the values are at most 1.96 standard deviations away:
   $11.6 \pm 1.96 \cdot 1.789$, so from 8.1 m to 15.1 m.

(why-a-grid-is-not-enough)=

## 5. Why a grid is not enough

**Goal.** You understand why we need random draws at all. You need chapters 3 and 4.

### The number of combinations explodes

A grid with 100 values per unknown number is a good start. For one unknown number, you calculate 100
products. A bell curve has two unknown numbers, its center and its width. Then you need every
combination: $100 \cdot 100 = 10\,000$. Each further number multiplies the work by 100. With $k$ values
for each of $d$ unknown numbers, the grid has

$$
\text{number of points} = k^d .
$$ (bs-grid-cost)

Suppose that your computer calculates a million points per second. Then a grid with 100 values for each
unknown number takes:

| Unknown numbers | Points | Time |
| --- | --- | --- |
| 1 | $10^2$ | 0.0001 seconds |
| 3 | $10^6$ | 1 second |
| 4 | $10^8$ | 100 seconds |
| 6 | $10^{12}$ | 12 days |
| 10 | $10^{20}$ | 3.2 million years |

A computer that is a thousand times faster does not help: it only adds one or two unknown numbers. And
ten is not many. A model that compares the seals of eight machines already has about ten.

```{figure} assets/bayesian_sampling_cost.svg
:alt: The time for a grid against the number of unknown numbers from 1 to 10 on a logarithmic scale. The points lie on a straight line from a tenth of a millisecond to 100 million million seconds. Dashed lines mark one second, one day, and 1000 years.

The time for a grid of 100 values per unknown number. Each step upward on this scale is a factor of 1000.
```

### Most of the work is wasted

There is a second observation, and it shows the way out. Most points of a large grid are useless. Suppose
that the plausible values fill one fifth of the range of each unknown number. With one unknown number,
1/5 of the grid matters. With ten, it is only $(1/5)^{10}$, which is about 1 point in 10 million. All
others have practically the certainty 0.

So do not go everywhere. Go where the posterior is. If we had a few thousand *random draws from the
posterior*, most of them would be at plausible places, whatever the number of unknowns. What such draws
are good for is the topic of the next chapter. How to get them is the topic of chapters 7 to 10.

```python
for unknown in (3, 4, 10):
    seconds = 100**unknown / 1e6
    print(f"{unknown} unknown numbers: {seconds:.0f} seconds")
print("years for 10:", round(100**10 / 1e6 / (365.25 * 24 * 3600) / 1e6, 1), "million")
```

```text
3 unknown numbers: 1 seconds
4 unknown numbers: 100 seconds
10 unknown numbers: 100000000000000 seconds
years for 10: 3.2 million
```

### Exercises

1. How long does a grid with 50 values for each of 6 unknown numbers take, at a million points per
   second?
2. Somebody suggests only 3 values for each of 10 unknown numbers. How many points are these? Why is it
   still a bad idea?
3. The plausible values fill one tenth of the range of each unknown number. Which share of a grid is
   useful for 3 unknown numbers?

### Solutions

1. $50^6 = 15\,625\,000\,000$ points take 15 625 seconds, which is about 4.3 hours.
2. $3^{10} = 59\,049$ points, so less than a tenth of a second. But three values are too far apart. The
   plausible range could lie completely between two of them, and you would not notice it.
3. $(1/10)^3$, so 1 point in 1000.

(averages-of-random-draws)=

## 6. Averages of random draws

**Goal.** You can replace a calculation by random draws, and say how large the error is. You need
chapter 4.

### Draws instead of areas

Suppose that somebody gives you many random values of the unknown number, and plausible values come more
often. They are *draws from the posterior*. Then you need no density and no area:

- The average of the draws is close to the mean of the posterior.
- The share of draws above 0.5 is close to the chance that the number is above 0.5.
- Sort the draws. The values that cut off 2.5% at each end give the 95% interval.

This way of calculating is called the *Monte Carlo* method, after the casino. For the share of seals from
chapter 4, NumPy can draw directly. The density $20p^3(1 - p)$ belongs to a known distribution, called
"beta" with the numbers 4 and 2:

```python
rng = np.random.default_rng(1)
draws = rng.beta(4, 2, size=10_000)
print("mean:", draws.mean().round(3))
print("chance that p is above 0.5:", np.mean(draws > 0.5).round(3))
print("quantiles:", np.quantile(draws, [0.025, 0.5, 0.975]).round(2))
```

```text
mean: 0.667
chance that p is above 0.5: 0.817
quantiles: [0.28 0.69 0.95]
```

Compare this with chapter 4: the exact values are 0.667, 0.8125, and the quantiles 0.28, 0.69, and 0.95.

### How large is the error?

The average of a few random draws is itself random. With other draws, it would be a little different. By
how much? We need one rule about independent random numbers: *when you add them, their variances add up*.

Let each draw have the variance $s^2$. The sum of $n$ independent draws has the variance $n s^2$. The
average is the sum divided by $n$. Dividing by $n$ divides the standard deviation by $n$, and so the
variance by $n^2$. What remains is $n s^2 / n^2 = s^2 / n$. Take the square root:

$$
\text{standard error of the average} = \frac{s}{\sqrt{n}} ,
$$ (bs-monte-carlo-error)

where $s$ is the standard deviation of the draws and $n$ their number. This is the *Monte Carlo error*
{footcite:p}`geyer-2011`. As a rough rule, the average is less than two standard errors away from the
true value in 95% of all cases.

*Example.* The posterior of the share has the standard deviation $s = 0.178$. You want the mean with the
standard error 0.01. Then $\sqrt{n} = 0.178 / 0.01 = 17.8$, so you need $n = 17.8^2 \approx 317$ draws.

That is surprisingly few. And look at what is *not* in the formula: the number of unknown numbers. With
317 draws, the standard error is $1/17.8$ of the standard deviation, for one unknown number and for each
of ten. No grid of $10^{20}$ points is needed. This is why random draws win.

```{figure} assets/bayesian_sampling_averages.svg
:alt: The average of the first n draws against n from 1 to 3000. It jumps at the beginning, and then settles close to the exact mean 0.667. A shaded band around the exact mean, two standard errors wide to each side, becomes narrower with n and contains the average.

The average of the first $n$ draws. The band shows two standard errors around the exact mean.
```

### Two kinds of uncertainty

Do not mix up these two numbers:

- The *standard deviation of the posterior*, 0.178, says how little you know about the seals. Only more
  tests of seals make it smaller.
- The *Monte Carlo error*, 0.01, says how accurately you have calculated. More draws make it smaller.

More draws give you a more accurate picture of your knowledge. They never give you more knowledge.

```python
averages = rng.beta(4, 2, size=(1000, 317)).mean(axis=1)  # 1000 times the average of 317 draws
print("standard deviation of 1000 averages:", averages.std().round(3))
```

```text
standard deviation of 1000 averages: 0.01
```

### Exercises

1. How many draws do you need for the standard error 0.005? Compare with the example.
2. You have 100 independent draws of the share. What is the standard error of their average?
3. A colleague takes 100 times more draws, "so that the 95% interval of the share becomes narrower". Is
   this right?

### Solutions

1. $(0.178 / 0.005)^2 \approx 1270$. Half the error needs four times as many draws.
2. $0.178 / \sqrt{100} = 0.018$.
3. No. The interval describes the knowledge after four tests. With more draws, its ends become more
   *accurate*, but they stay near 0.28 and 0.95. Only more tested seals can make it narrower.

(markov-chains)=

## 7. Markov chains

**Goal.** You understand draws that depend on each other, and you can say how many independent draws they
are worth. You need chapter 6.

### Why not simply draw?

For the beta distribution, NumPy has a ready function. For the posterior of your own model, nobody has
written one. You only know its shape, prior times likelihood, for each place that you ask about. But
there is a way to draw with this knowledge: *walk* from place to place, one small random step after the
other. Each new draw then starts at the previous one. So first, we have to understand such walks.

### The weather as a walk

Tomorrow's weather depends on today's. Suppose that after a sunny day, the next day is sunny with the
chance 0.9. After a rainy day, it is sunny with the chance 0.5. Yesterday and the days before play no
role. A sequence in which the next value depends only on the present one is called a *Markov chain*.

Today it rains. Let $a_k$ be the chance of sun in $k$ days. It is sunny tomorrow in two ways: sun today
and it stays, or rain today and it changes:

$$
a_{k+1} = 0.9 \, a_k + 0.5 \, (1 - a_k) .
$$ (bs-weather)

Start with $a_0 = 0$ and calculate:

- $a_1 = 0.9 \cdot 0 + 0.5 \cdot 1 = 0.5$
- $a_2 = 0.9 \cdot 0.5 + 0.5 \cdot 0.5 = 0.7$
- $a_3 = 0.9 \cdot 0.7 + 0.5 \cdot 0.3 = 0.78$
- then 0.812, 0.8248, and so on.

The steps become smaller, and the numbers approach a limit. At the limit, nothing changes any more:
$a = 0.9a + 0.5(1 - a)$. So $0.6a = 0.5$, and $a = 5/6 \approx 0.833$.

Now start with a sunny day: 1, 0.9, 0.86, 0.844, and so on. The limit is the same. *The chain forgets
where it started.* The distance to the limit is multiplied by $0.9 - 0.5 = 0.4$ each day. After a rainy
day, for example, it goes from $0.833$ to $0.833 - 0.5 = 0.333$, and then to $0.833 - 0.7 = 0.133$. After
ten days, only $0.4^{10} \approx 0.0001$ of it is left.

This limit is called the *stationary distribution*: 5/6 sun and 1/6 rain. In a long time, 5/6 of all days
are sunny.

```{figure} assets/bayesian_sampling_weather.svg
:alt: Two plots. Left, the chance of sun against the number of days from 0 to 8. One line starts at 0 after a rainy day and rises, the other one starts at 1 after a sunny day and falls. Both are at the dashed line 5/6 after about five days. Right, 60 days of a simulated chain as colored bars. Sunny days come in long groups. The ten rainy days come in five groups.

Left: both starts lead to 5/6. Right: 60 simulated days. Neighboring days are often equal.
```

Here is the plan for the next chapter. *Invent a chain whose stationary distribution is the posterior.*
Walk for a long time, and write down all places. As soon as the chain has forgotten its start, they are
draws from the posterior, but dependent ones.

### What are dependent draws worth?

If you see 1000 days of this weather, do you know the share of sunny days as well as from 1000
independent days? No. A sunny day mostly repeats what the day before said. So 1000 days contain less
information.

Measure how similar a day is to the day before. Write 1 for sun and 0 for rain. Take the distance of each
day from the average. Multiply the distances of neighbors, take the average of these products, and divide
it by the variance. The result is the *autocorrelation* for the distance 1, and we write it as $r_1$. It
is 1 if neighbors are always equal, and 0 if they have nothing to do with each other. In the same way,
$r_2$ compares days that are two days apart, and so on.

Calculate it for our weather. The average is $a = 5/6$.

- *The variance.* A sunny day has the distance $1 - a$ from the average, and a rainy day has the distance
  $a$. So the average of the squares is $a (1 - a)^2 + (1 - a) a^2 = a (1 - a)$. This is
  $\frac56 \cdot \frac16 = \frac{5}{36} \approx 0.139$.
- *The products of neighbors.* There is a shortcut, given here without a proof: the average of the products of two distances is the
  average of the products of the values themselves, minus the square of the average. The product of two
  neighbors is 1 only if both days are sunny. This has the chance $\frac56 \cdot 0.9 = 0.75$. So we get
  $0.75 - \left( \frac56 \right)^2 = 0.0556$.
- *Divide.* $r_1 = 0.0556 / 0.139 = 0.4$.

This is $0.9 - 0.5$ again, the number that tells how fast the chain forgets. For a chain with only two
states, this is always so. Each further day multiplies what is left by 0.4. So $r_2 = 0.4^2 = 0.16$,
$r_3 = 0.4^3 = 0.064$, and so on.

Each day shares information with the days before *and* after it. The more it shares, the less it is
worth. The sum of all $r$ measures how much a day shares with the days after it. It shares the same
amount with the days before it. This is why the sum appears twice in the next formula. We use the formula
without a proof. The *effective sample size*, or *ESS*, is the number of independent draws that give the
same error:

$$
\text{ESS} = \frac{n}{1 + 2 \, (r_1 + r_2 + r_3 + \dots)} .
$$ (bs-effective-size)

*Example.* Call the sum $S = 0.4 + 0.16 + 0.064 + \dots$. Without its first number, it is 0.4 times the
whole sum. So $S = 0.4 + 0.4 \, S$. This gives $0.6 \, S = 0.4$, and $S = \frac23$. In the same way,
$r + r^2 + r^3 + \dots = \frac{r}{1 - r}$ for every $r$ between 0 and 1. So the ESS of 1000 days is
$\frac{1000}{1 + 4/3} = 1000 \cdot \frac37 \approx 429$.

In the formula for the error, use the ESS instead of $n$. One day has the variance 0.139 and the standard
deviation 0.373. So the share of sunny days in 1000 days has the standard error
$0.373 / \sqrt{429} = 0.018$. With 1000 independent days, it would be 0.012.

Let the computer check this. It simulates 4000 chains with 1000 days each:

```python
def simulate_weather(chains, days, rng):
    sunny = rng.random(chains) < 5 / 6
    history = np.empty((days, chains))
    for day in range(days):
        history[day] = sunny
        sunny = rng.random(chains) < np.where(sunny, 0.9, 0.5)
    return history


def similarity(values, distance):
    centered = values - values.mean(axis=0)
    return np.mean(centered[:-distance] * centered[distance:]) / np.mean(centered**2)


weather = simulate_weather(4000, 1000, np.random.default_rng(2))
print("share of sunny days:", weather.mean().round(3))
print("autocorrelations:", [float(similarity(weather, k).round(2)) for k in (1, 2, 3)])
print("standard error:", weather.mean(axis=0).std().round(3))
```

```text
share of sunny days: 0.833
autocorrelations: [0.4, 0.16, 0.06]
standard error: 0.018
```

### Exercises

1. In another place, the chance of sun is 0.8 after a sunny day and 0.3 after a rainy day. What is the
   long-run share of sunny days?
2. For this place, $r_1 = 0.8 - 0.3 = 0.5$, $r_2 = 0.5^2$, and so on. What is the ESS of 1000 days?
3. In a third place, the chance of sun is 0.6 after a sunny day and also 0.6 after a rainy day. What is
   the ESS of 1000 days? Explain it without the formula.
4. A chain starts far away from all plausible values. Why should you throw away its first draws?

### Solutions

1. At the limit, $a = 0.8a + 0.3(1 - a)$. So $0.5a = 0.3$, and $a = 3/5$.
2. The sum of all $r$ is $\frac{0.5}{1 - 0.5} = 1$. So the ESS is $1000 / 3 \approx 333$.
3. $r_1 = 0$, so the ESS is 1000. Yesterday says nothing about today, so the days are independent.
4. The chain needs some time to forget its start. Before that, its places do not follow the stationary
   distribution. These early draws would pull the average to the start. This first part is called the
   *warmup*.

(the-metropolis-algorithm)=

## 8. The Metropolis algorithm

**Goal.** You can write a chain that draws from a posterior, and you know why a good step size matters.
You need chapters 4 and 7.

### The walk

Imagine the posterior as a landscape. The height at each place is prior times likelihood. You walk in
thick fog. You can only ask for the height at the place where you stand, and at one other place. How do
you visit high places often and low places rarely, and each one exactly as often as it deserves?

The answer is from 1953 {footcite:p}`geyer-2011`:

1. Choose a place near you at random. This is the *proposal*. The step from here to there must be exactly
   as likely as the step back from there to here. This is easy to reach: use the same rule at every place,
   with steps to both sides equally likely.
2. Calculate the ratio of the heights,
   $r = \frac{\text{height of the proposal}}{\text{height of your place}}$.
3. If $r$ is 1 or more, go there. Otherwise, go there only with the probability $r$: take a random number
   between 0 and 1, and go if it is below $r$.
4. Write down where you are now, *also if you have not moved*. Start again.

In one formula, the chance to accept the proposal $q'$ from the place $q$ is

$$
\min\left( 1, \frac{h(q')}{h(q)} \right) ,
$$ (bs-metropolis)

where $h$ is the height. The symbol min means "the smaller one of the two".

*Example.* The height for the share of seals is $h(p) = p^3(1 - p)$. Chapter 3 has the numbers.

- You stand at 0.5, and the proposal is 0.7. The ratio is $0.1029 / 0.0625 = 1.646$. Go. Write down 0.7.
- The next proposal is 0.9. The ratio is $0.0729 / 0.1029 = 0.708$. The random number is 0.35. It is
  below 0.708, so go. Write down 0.9.
- The next proposal is 1.1. No share can be above 1, so the height there is 0 and the ratio is 0. Stay.
  Write down 0.9 again.

Note what you did *not* need: the factor 20 that makes the area 1. It cancels in the ratio. This is the
decisive advantage. In a model with many unknown numbers, nobody can calculate this factor.

### Why it works

Look only at the places 0.5 and 0.7, with the heights 0.0625 and 0.1029. Let many people walk at the same
time, and let them stand as the heights demand: 625 people at 0.5 and 1029 at 0.7. Suppose that in each
step, 10% of the people at one place get the other place as their proposal.

- From 0.5 to 0.7: 62.5 people want to go, on average. The ratio is above 1, so all of them go.
- From 0.7 to 0.5: 102.9 people want to go. They go with the probability $0.0625 / 0.1029 = 0.607$. That
  is $102.9 \cdot 0.607 = 62.5$ people.

The same number goes in both directions. This is true for each pair of places. So *once* the people stand
as the heights demand, their distribution does not change any more. This is the stationary distribution,
and it is proportional to the height, which is what we wanted.

But you start at one single place. Does the walk also *get* to this distribution? The weather of chapter 7
did, from both starts. For this, two more things are needed:

- *You can come from every place to every other one*, perhaps in many steps. Otherwise, a part of the
  landscape stays unknown.
- *The walk does not go around in a fixed cycle.* Imagine weather that changes every day: sun, rain, sun,
  rain. Half of all days are sunny, but the chance of sun for one day jumps between 0 and 1 forever. It
  never comes closer to 1/2.

Our walk meets both conditions. Its random steps can have any length, and sometimes it stays where it is,
which breaks every cycle. So from every start, it comes closer and closer to the posterior. But nobody
says how fast. If two hills are separated by a wide deep valley, it can take longer than you will ever
wait. Chapter 11 shows such a case.

All methods that draw with an invented Markov chain have a common name: *Markov chain Monte Carlo*, or
*MCMC*.

### In code

```python
def height(share):
    return share**3 * (1 - share) if 0 < share < 1 else 0.0


def metropolis(height, start, step, count, rng):
    place, accepted = start, 0
    places = np.empty(count)
    for i in range(count):
        proposal = place + step * rng.normal()
        if rng.random() < height(proposal) / height(place):
            place = proposal
            accepted += 1
        places[i] = place
    return places, accepted / count
```

To judge the chain, estimate its effective sample size with {eq}`bs-effective-size`. Autocorrelations at
large distances are only noise, so we stop at the first one below 0.05. This rule is simple and a little
rough. Chapter 11 has a better tool.

```python
def effective_size(places):
    total, distance = 1.0, 1
    while (similar := similarity(places, distance)) > 0.05:
        total += 2 * similar
        distance += 1
    return len(places) / total


walks = {}
for step in (0.02, 0.3, 5):
    walks[step], rate = metropolis(height, 0.5, step, 20_000, np.random.default_rng(3))
    size = effective_size(walks[step])
    print(f"step {step}: accepted {rate:.0%}, effective size {size:.0f}")
good = walks[0.3]
print("mean:", good.mean().round(2), " above 0.5:", np.mean(good > 0.5).round(2))
```

```text
step 0.02: accepted 97%, effective size 68
step 0.3: accepted 56%, effective size 4004
step 5: accepted 4%, effective size 457
mean: 0.67  above 0.5: 0.81
```

All three walks draw from the same posterior. But of 20 000 draws, the first one is worth fewer than a
hundred:

- *Steps too small.* Almost every proposal is accepted, because the height hardly changes. But you crawl.
- *Steps too large.* Most proposals are far outside. You stay at the same place for a long time.
- *Steps in between.* You move well. About every second proposal is accepted.

So a high share of accepted proposals is not a good sign by itself.

```{figure} assets/bayesian_sampling_steps.svg
:alt: Three line plots of the first 600 places of a walk between 0 and 1. With the step 0.02, the line wanders slowly up and down in long waves. With the step 0.3, it jumps quickly over the whole range from about 0.2 to 0.98. With the step 5, it consists of flat pieces with a few jumps between them.

The same posterior, three step sizes. Only the middle walk covers the whole range quickly.
```

For one unknown number, this is good enough. For many, it is not. Take a bell curve with the standard
deviation 1 in each direction. Stand at a typical place, and make a step in a random direction. How often
does it lead uphill?

| Length of the step | 0.05 | 1 | 2.4 | 5 |
| --- | --- | --- | --- | --- |
| Share of steps that lead uphill | 49% | 31% | 12% | 0.6% |

Very short steps lead uphill almost every second time. But almost every *long* step leads downhill, and
mostly so far down that it is refused. This table is the same for one direction and for fifty. What
changes is how far you have to go. With one direction, two typical places are about 1.4 apart, and a step
of the length 2.4 crosses most of the landscape. With fifty directions, they are about 10 apart. (The
difference has the variance $1 + 1 = 2$ in each direction. The squares of all directions add up, as in the
theorem of Pythagoras. So the square of the distance is about $50 \cdot 2 = 100$.)

But steps of the length 10 are practically never accepted. The steps that are accepted are short compared
with the landscape, and so the walk crawls. The next chapter uses more knowledge about the landscape than
its height.

### Exercises

1. You stand at 0.7, and the proposal is 0.5. What do you do if the random number is 0.4? What if it is
   0.8? What do you write down?
2. A beginner writes down only the *accepted* places. What goes wrong? Think of a place with a large
   height.
3. Somebody uses proposals that go to the right twice as often as to the left, and changes nothing else.
   Use the 625 and 1029 people to show what goes wrong.

### Solutions

1. The ratio is $0.0625 / 0.1029 = 0.607$. With 0.4, go to 0.5 and write down 0.5. With 0.8, stay and
   write down 0.7 again.
2. High places would be counted too rarely. From a high place, most proposals lead downhill, so you often
   stay. These repeated places are what makes the high places frequent in the list.
3. Let 20% of the people get a proposal to the right and 10% one to the left. From 0.5 to 0.7, 125 people
   go. From 0.7 to 0.5, still only 62.5. So the number of people at 0.7 grows, and the distribution is no
   longer proportional to the height.

(moving-with-the-slope)=

## 9. Moving with the slope

**Goal.** You can make long steps that are almost always accepted. You need chapters 4, 7, and 8. This is
the hardest chapter. It has four small parts: slope, energy, movement, and the complete step.

### Part 1: slope

The *slope* says how steep a curve is: by how much it rises for each unit to the right. To find the slope
of $y = q^2/2$ at $q = 1$, take a tiny step to the right, to 1.01. The curve rises from 0.5 to
$1.01^2/2 = 0.51005$. So the slope is about $0.01005 / 0.01 = 1.005$. With a smaller step, the result
comes closer and closer to 1. This number is the slope.

Do the same at $q = 2$, and you get 2. In general, the slope of $q^2/2$ at $q$ is $q$. In school, you may
have called it the *derivative*. A negative slope means that the curve falls.

### Part 2: turn the landscape around

So far, good places were high. Now turn the landscape upside down, so that good places are *low*. A ball
rolls to them by itself. Use the *energy*

$$
U(q) = -\ln h(q) ,
$$ (bs-energy)

where $h$ is again prior times likelihood. The minus sign turns the landscape around. The logarithm is
there because it changes products into sums, and it makes the bell curve simple. For $N(m, s^2)$,
{eq}`bs-normal` gives

$$
U(q) = \frac{(q - m)^2}{2 s^2} + \text{a constant} , \qquad \text{with the slope} \quad \frac{q - m}{s^2} .
$$

Compare this slope with part 1: the curve $q^2/2$ has the slope $q$. Here, the curve is moved to the
right by $m$, so $q$ becomes $q - m$. And all heights are divided by $s^2$, so the slope is divided by
$s^2$ as well. The constant changes only how high the whole landscape lies. It does not change the slope.
So again, you do not need to know it.

*Example.* For the pipe, $h$ is the product of two bell curves, one for the guess and one for the
measurement. The logarithm of a product is a sum. So the two energies add up, and so do the slopes:

$$
\text{slope}(x) = \frac{x - 10}{16} + \frac{x - 12}{4} .
$$

At $x = 10$, it is $0 - 0.5 = -0.5$: the ground falls to the right, and the ball rolls to larger lengths.
At $x = 11.6$, it is $0.1 - 0.1 = 0$: this is the bottom of the valley, exactly the mean from chapter 4.

### Part 3: let the ball roll

Give the ball a push and let it roll without friction. Call its place $q$ and its speed $p$. (The usual
word for $p$ is *momentum*. For a ball with the mass 1, both are the same number.) Be careful: from here
on, $p$ is no longer the share of seals.

- The slope changes the speed: downhill the ball gets faster, uphill slower.
- The speed changes the place.

While the ball rolls, the sum of two energies stays the same:

$$
H = U(q) + \frac{p^2}{2} .
$$ (bs-total-energy)

The first part depends on the height, the second one on the speed. Downhill, the ball exchanges height
for speed, and uphill the other way round.

A computer cannot move the ball continuously. It moves in short steps of the length $\varepsilon$ (the
Greek letter "epsilon"). A good recipe changes the speed in two halves, with the movement in between. It
is called the *leapfrog* method:

$$
\begin{aligned}
p_\text{half} &= p - \tfrac{\varepsilon}{2} \cdot \text{slope}(q) && \text{half a change of the speed,} \\
q_\text{new} &= q + \varepsilon \cdot p_\text{half} && \text{the whole movement with this speed,} \\
p_\text{new} &= p_\text{half} - \tfrac{\varepsilon}{2} \cdot \text{slope}(q_\text{new}) && \text{the other half, with the slope at the new place.}
\end{aligned}
$$ (bs-leapfrog)

*Example.* Take the simplest landscape, $U = q^2/2$, which belongs to $N(0, 1)$. Its slope is $q$. Start
at $q = 1$ with the speed $p = 0.5$, and use $\varepsilon = 0.5$.

- Half of the speed change: $0.5 - 0.25 \cdot 1 = 0.25$.
- Movement: $1 + 0.5 \cdot 0.25 = 1.125$.
- The other half: $0.25 - 0.25 \cdot 1.125 = -0.03125$.

The ball has climbed a little, and has lost its speed. Check the energy. Before:
$\frac{1^2}{2} + \frac{0.5^2}{2} = 0.625$. After: $\frac{1.125^2}{2} + \frac{0.03125^2}{2} = 0.6333$. It
should be equal. The error is 0.0083, because the steps are not infinitely short.

### How long may a step be?

A short step has a small error but needs many calculations. A step that is too long is a catastrophe.
Start at $q = 1$ without speed, so with the energy 0.5, and make ten steps:

```python
def leapfrog(place, speed, step, slope):
    half = speed - step / 2 * slope(place)
    place = place + step * half
    return place, half - step / 2 * slope(place)


for step in (0.5, 1.9, 2.1):
    place, speed, largest = 1.0, 0.0, 0.0
    for _ in range(10):
        place, speed = leapfrog(place, speed, step, lambda q: q)
        largest = max(largest, abs(place**2 / 2 + speed**2 / 2 - 0.5))
    print(f"step {step}: largest error of the energy {largest:.2f}")
```

```text
step 0.5: largest error of the energy 0.03
step 1.9: largest error of the energy 0.42
step 2.1: largest error of the energy 40746.38
```

With the step 1.9, the error is not small, but it stays limited, however long you go on. With 2.1, it
explodes. Each step throws the ball higher up the other side of the valley. For a normal distribution,
the limit is exactly two standard deviations. We call the standard deviation the *width* of the valley.
Remember this: *the step must be shorter than twice the width of the valley*. Chapter 12 is about what
happens if it is not.

```{figure} assets/bayesian_sampling_leapfrog.svg
:alt: Two plots. Left, a valley in the shape of a parabola with a ball at the place 1. An arrow shows its push to the right, and a dashed line shows its total energy 0.625, which limits how high it can roll. Right, the paths of ten steps with the place on the horizontal axis and the speed on the vertical one. With the step 0.5, the points lie almost on a circle. With the step 1.9, they jump back and forth inside this circle. With the step 2.1, they jump to both sides and run out of the picture.

Left: the ball can roll up to the dashed line, but not higher. Right: ten leapfrog steps from the place 1
without speed. The exact path is a circle. The step 1.9 is inaccurate, but its error stays limited. The
step 2.1 flies away.
```

### Part 4: the complete step

Now build a chain from it. In each step:

1. Stand at $q$. Choose a *new random speed* $p$ from $N(0, 1)$. Forget the old one.
2. Calculate the energy $H$. Make $L$ leapfrog steps. Calculate the energy $H'$ at the end.
3. Accept the end of the path with the chance

$$
\min\left( 1, e^{H - H'} \right) .
$$ (bs-hmc-acceptance)

4. Write down where you are, also if you have stayed.

This is *Hamiltonian Monte Carlo*, or *HMC* {footcite:p}`betancourt-2017`. In the example above, the
chance is $e^{0.625 - 0.6333} = e^{-0.0083} = 0.992$. So the long move is almost certain to be accepted.

*Why this rule?* It is the rule of chapter 8 again. The "height" of a place together with a speed is
$e^{-H} = h(q) \cdot e^{-p^2/2}$. So the ratio of the heights is $e^{-H'} / e^{-H} = e^{H - H'}$. The
chain draws the place and the speed together. The speeds follow their bell curve, the places follow the
posterior, and we simply ignore the speeds. The rule of chapter 8 also needs proposals that are equally
likely in both directions. This holds here because a rolling ball can go back on the same path: turn the
speed around, and it returns to its start. And the speeds $p$ and $-p$ are equally likely, because their
bell curve has its center at 0. (A complete proof needs one more property of the leapfrog method: if many
balls start close together, it neither squeezes them into a smaller area of places and speeds nor spreads
them over a larger one.)

*Why a new speed each time?* Without new pushes, the ball would keep the same total energy forever, and
it could never climb higher than the dashed line in the figure. The random pushes bring it to all
heights.

```python
def pipe_energy(x):
    return (x - 10) ** 2 / 32 + (x - 12) ** 2 / 8


def pipe_slope(x):
    return (x - 10) / 16 + (x - 12) / 4


def hamiltonian(energy, slope, start, step, steps, count, rng):
    place, accepted = start, 0
    places = np.empty(count)
    for i in range(count):
        end, speed = place, rng.normal()
        before = energy(end) + speed**2 / 2
        for _ in range(steps):
            end, speed = leapfrog(end, speed, step, slope)
        after = energy(end) + speed**2 / 2
        if rng.random() < math.exp(min(0, before - after)):
            place = end
            accepted += 1
        places[i] = place
    return places, accepted / count


lengths, rate = hamiltonian(pipe_energy, pipe_slope, 10, 0.5, 6, 4000, np.random.default_rng(4))
print(f"accepted {rate:.0%}, effective size {effective_size(lengths):.0f} of 4000")
print("mean:", lengths.mean().round(1), " standard deviation:", lengths.std().round(1))

walk, rate = metropolis(lambda x: math.exp(-pipe_energy(x)), 10, 3, 4000, np.random.default_rng(4))
print(f"Metropolis: accepted {rate:.0%}, effective size {effective_size(walk):.0f} of 4000")
```

```text
accepted 99%, effective size 4000 of 4000
mean: 11.6  standard deviation: 1.8
Metropolis: accepted 56%, effective size 839 of 4000
```

The exact values are 11.6 and 1.8. With HMC, neighboring draws are practically independent. Each draw
costs six calculations of the slope, so for one unknown number, the advantage is not large. It grows with
the number of unknowns, because the slope shows a good direction among all of them.

### Exercises

1. Take $U = q^2/2$ again. Start at $q = 1$ with $p = 0$ and make one leapfrog step with
   $\varepsilon = 1$. What is the energy before and after? What is the chance to accept?
2. In which direction does the ground fall at $x = 14$ for the pipe? How steep is it?
3. A posterior is a bell curve with the standard deviation 0.01. Can you use the step 0.05?
4. HMC needs the slope of the energy. Can you use it for an unknown *whole* number, such as the number of
   leaks in a pipe?

### Solutions

1. Half of the speed change: $0 - 0.5 \cdot 1 = -0.5$. Movement: $1 - 0.5 = 0.5$. The other half:
   $-0.5 - 0.5 \cdot 0.5 = -0.75$. The energy is 0.5 before, and
   $\frac{0.25}{2} + \frac{0.5625}{2} = 0.40625$ after. It has become smaller, so
   $e^{0.5 - 0.40625} > 1$, and you accept with certainty.
2. The slope is $\frac{4}{16} + \frac{2}{4} = 0.75$. It is positive, so the ground rises to the right and
   falls to the left, toward the mean.
3. No. The limit is twice the standard deviation, which is 0.02. With 0.05, the error explodes, and
   almost nothing is accepted.
4. No. Between 2 and 3 leaks, there is nothing, so there is no slope, and a ball cannot roll.
   `no_u_turn_sampling` therefore refuses such models.

(when-to-turn-back)=

## 10. When to turn back: the no-U-turn sampler

**Goal.** You know how the sampler chooses the length of its path by itself. You need chapter 9.

### How many steps?

HMC has two settings, the step $\varepsilon$ and the number of steps $L$. The step should be short enough
to be accepted. But how long should the path be?

- *Too short*, and the ball stays near its start. The chain crawls, as with small steps in chapter 8.
- *Too long*, and the ball turns around on the other side of the valley and comes back. The work was
  wasted.

See it for the pipe. Only $L$ changes:

```python
for steps in (1, 6, 22):
    places, rate = hamiltonian(
        pipe_energy, pipe_slope, 10, 0.5, steps, 4000, np.random.default_rng(5)
    )
    print(f"L = {steps}: accepted {rate:.0%}, effective size {effective_size(places):.0f} of 4000")
```

```text
L = 1: accepted 100%, effective size 103 of 4000
L = 6: accepted 99%, effective size 4000 of 4000
L = 22: accepted 100%, effective size 6 of 4000
```

With 22 steps, the ball returns almost exactly to its start each time. Nearly everything is accepted, and
still the chain hardly moves. The best number depends on the posterior, which you do not know. It can
even be different at different places. So the sampler should decide itself, for each path.

### A question to the ball: are you still moving away?

Look from above at a ball in a landscape with *two* unknown numbers. Its start is $q_0$, its present
place is $q$, and its speed is $p$. Now each of them is a pair of numbers. The arrow from the start to
the ball is $q - q_0$. Is the ball still moving away from its start? It is, if its speed points roughly
in the direction of this arrow.

To compare the directions of two arrows, use the *dot product*. Multiply the first numbers, multiply the
second numbers, and add:

$$
(a, b) \cdot (c, d) = ac + bd .
$$ (bs-dot-product)

It is positive if the arrows are less than a right angle apart, 0 if they form a right angle, and
negative if they are more than a right angle apart. *Example:* $(1, 0) \cdot (0.5, 2) = 0.5$, so these
two are less than a right angle apart. And $(1, 0) \cdot (-1, 1) = -1$: more than a right angle.

So the rule is: *stop as soon as*

$$
(q - q_0) \cdot p < 0 .
$$ (bs-u-turn)

From this moment on, the ball comes closer to its start again. It has made a *U-turn*.

*Example.* Take a round valley, $U = \frac{q_1^2 + q_2^2}{2}$. The slope in each direction is the number
itself. Start at $(1, 0)$ with the speed $(0, 1)$ and the step 0.5. The first leapfrog step, for both
numbers:

- half speed: $(0 - 0.25 \cdot 1, \; 1 - 0.25 \cdot 0) = (-0.25, 1)$;
- place: $(1 - 0.5 \cdot 0.25, \; 0 + 0.5 \cdot 1) = (0.875, 0.5)$;
- speed: $(-0.25 - 0.25 \cdot 0.875, \; 1 - 0.25 \cdot 0.5) = (-0.469, 0.875)$.

The arrow from the start is $(-0.125, 0.5)$. The dot product with the speed is
$0.125 \cdot 0.469 + 0.5 \cdot 0.875 = 0.496$. It is positive, so go on. The computer does the rest:

```python
def steps_until_turn(step, report=False):
    start = np.array([1.0, 0.0])
    place, speed, count = start, np.array([0.0, 1.0]), 0
    direction = 1.0
    while direction >= 0:
        place, speed = leapfrog(place, speed, step, lambda q: q)
        direction = (place - start) @ speed
        count += 1
        if report:
            x, y = place
            print(f"step {count}: place ({x:.2f}, {y:.2f}), dot product {direction:.3f}")
    return count


count = steps_until_turn(0.5, report=True)
```

```text
step 1: place (0.88, 0.50), dot product 0.496
step 2: place (0.53, 0.88), dot product 0.849
step 3: place (0.05, 1.03), dot product 0.970
step 4: place (-0.44, 0.93), dot product 0.846
step 5: place (-0.82, 0.60), dot product 0.528
step 6: place (-0.99, 0.11), dot product 0.099
step 7: place (-0.92, -0.40), dot product -0.350
```

The path goes around the valley. After 7 steps, the ball has passed the point opposite to its start, and
the dot product becomes negative: the two arrows are now about 100 degrees apart.

```{figure} assets/bayesian_sampling_turn.svg
:alt: A path of seven steps on a circle around the center of a round valley, seen from above. It starts at the right at (1, 0) and runs counterclockwise over the top to the left side and a little below it. At the third point, a dashed arrow from the start and a solid arrow for the speed are about half a right angle apart. At the seventh point, they are a little more than a right angle apart.

The path in the round valley. At point 3, the ball still moves away from its start. At point 7, it comes
back.
```

### What the real sampler does

The example shows the idea, but there is a catch. If you simply stop at the turn and take the last point,
the way back is no longer equally likely: from there, you would perhaps stop at another place. Chapter 8
showed that this leads to a wrong distribution. The *no-U-turn sampler*, or *NUTS*, avoids it
{footcite:p}`hoffman-2014`:

- It extends the path in *both* directions, forward and backward in time, chosen at random. Each
  extension doubles the length: 1, 2, 4, 8 steps, and so on.
- It checks the dot product at *both* ends, and also inside the parts of the path. It stops at the first
  U-turn.
- It does not take the end, but draws one of the points of the path. Points with a lower energy $H$ are
  more likely. If the path turns back *inside* the last extension, no point of this extension is used,
  only the points before it.

With this, the chain has exactly the posterior as its stationary distribution. PyMC, the program behind
`no_u_turn_sampling`, uses a variant of these rules that has the same property.

During the warmup, the sampler also adapts two things, which it then keeps fixed:

- *The step.* If too few moves would be accepted, it becomes shorter, otherwise longer. The aim is a
  number that you can set, `target_accept`, by default 0.9.
- *The scale of each unknown number.* A length in meters may vary by 2, and a share by 0.1. The sampler
  learns these widths and measures each unknown number in its own unit. In the formulas of the theory
  page, this is the matrix $M$.

So you have to choose neither $\varepsilon$ nor $L$.

### Exercises

1. Calculate $(2, 1) \cdot (1, -3)$. Are the two arrows less than a right angle
   apart?
2. Use `steps_until_turn` with the steps 0.25 and 1. Multiply the number of steps by the step. What do
   you notice?
3. A ball starts at $q_0 = (0, 0)$. It is now at $(3, 1)$ with the speed $(-1, 2)$. Would the rule stop
   here?
4. Why does a high share of accepted moves not show that the path has a good length?

### Solutions

**Solution 1.** $2 \cdot 1 + 1 \cdot (-3) = -1$. It is negative, so they are more than a right angle
apart.

**Solution 2.** The path has about the same length each time, a little more than half of a circle with
the radius 1, which is $\pi \approx 3.14$ long:

```python
for step in (0.25, 0.5, 1):
    count = steps_until_turn(step)
    print(f"step {step}: {count} steps, length {count * step}")
```

```text
step 0.25: 13 steps, length 3.25
step 0.5: 7 steps, length 3.5
step 1: 4 steps, length 4
```

With longer steps, it only overshoots the U-turn a little more. Short steps do not make the path longer.
You only pay more calculations for the same path.

**Solution 3.** The arrow from the start is $(3, 1)$. The dot product is $3 \cdot (-1) + 1 \cdot 2 = -1$.
It is negative, so stop.

**Solution 4.** Because a path that returns to its start is always accepted. With 22 steps, more than 99%
were accepted, and the draws were almost worthless.

(do-the-chains-agree)=

## 11. Do the chains agree?

**Goal.** You can read the two numbers that judge a sampler: R-hat and the effective sample size. You
need chapters 6 to 8.

### Start several walks

A chain that is stuck in one corner does not know it. It looks calm and healthy. So start several chains
at different places, and compare them. If they all describe the same distribution, this is a good sign.
If one says 2 and another one says 5, at least one of them is wrong.

"The same" must allow for chance. So compare two things: how far apart are the *averages* of the chains,
and how much do the values vary *within* each chain?

### R-hat

Take $m$ chains with $n$ draws each. In this section, all variances are divided by the number of values
minus one.

- $W$ (*within*) is the average of the variances of the single chains.
- $B$ (*between*) is $n$ times the variance of the averages of the chains.
- $V = \frac{n - 1}{n} W + \frac{1}{n} B$ estimates the variance of the posterior from both.

Then

$$
\hat R = \sqrt{\frac{V}{W}} .
$$ (bs-r-hat)

This number is called *R-hat* {footcite:p}`vehtari-2021,gelman-2013`. If the chains are far apart, $B$ is
large, and so is R-hat.

*Why is R-hat close to 1 if the chains agree?* Let every chain draw independently from the same
distribution with the variance $s^2$. Then $W$ is about $s^2$. By chapter 6, the average of $n$ draws has
the variance $s^2 / n$. So the averages of the chains differ a little, just by chance. This is why $B$
contains the factor $n$: it turns $s^2 / n$ back into $s^2$. So $B$ is also about $s^2$, and

$$
V \approx \frac{n - 1}{n} s^2 + \frac{1}{n} s^2 = s^2 \approx W .
$$

Dependent draws make $B$ larger, but $V$ contains only $B / n$. If the chains are long enough, this
hardly matters. In the code below, $B$ is about four times $W$ for the chains that agree, and R-hat is
still 1.00.

*Example.* Two tiny chains: 1, 2, 3 and 4, 5, 6.

- The distances from the average 2 are $-1$, 0, and 1. So the variance of the first chain is
  $2 / (3 - 1) = 1$. The second one has the same. So $W = 1$.
- The averages are 2 and 5. Their own average is 3.5, and their variance is
  $(1.5^2 + 1.5^2)/(2 - 1) = 4.5$. So $B = 3 \cdot 4.5 = 13.5$.
- $V = \frac23 \cdot 1 + \frac13 \cdot 13.5 = 5.167$.
- $\hat R = \sqrt{5.167 / 1} = 2.27$.

This is far above 1. The chains do not agree at all.

```python
def chain_ratio(chains):
    count = chains.shape[1]
    within = chains.var(axis=1, ddof=1).mean()
    between = count * chains.mean(axis=1).var(ddof=1)
    return math.sqrt(((count - 1) / count * within + between / count) / within)


print("example:", round(chain_ratio(np.array([[1, 2, 3], [4, 5, 6]])), 2))

starts = (0.2, 0.4, 0.6, 0.8)
rng = np.random.default_rng(6)
agreeing = np.array([metropolis(height, start, 0.3, 1000, rng)[0] for start in starts])
crawling = np.array([metropolis(height, start, 0.005, 1000, rng)[0] for start in starts])
print(f"step 0.3: {chain_ratio(agreeing):.2f}")
print("step 0.005: above 1.1 is", chain_ratio(crawling) > 1.1)
```

```text
example: 2.27
step 0.3: 1.00
step 0.005: above 1.1 is True
```

### Three improvements

The simple formula can be fooled. So programs, and also `no_u_turn_sampling`, use an improved version
{footcite:p}`vehtari-2021`:

- *Cut each chain into two halves*, and treat them as separate chains. This finds a chain that slowly
  drifts. Exercise 2 shows how.
- *Replace the values by their ranks*, their places in the sorted list of all draws. Then a few extreme
  values cannot hide a problem.
- *Compare also the distances from the median.* This finds chains with the same center but different
  widths.

The result is the worst of these comparisons. The limit that the authors recommend is strict: **R-hat
should be at most 1.01**.

### Effective sample size

Agreement is not enough. The draws must also be worth something. Chapter 7 introduced the effective
sample size. For a report, we use two versions: one for the center of the distribution, and one for its
ends, which are harder to visit. `no_u_turn_sampling` returns the smaller one. The recommendation is **at
least 400**, for all chains together {footcite:p}`vehtari-2021`. The standard error is then about
$1/\sqrt{400} = 1/20$ of the standard deviation. This is accurate enough for most purposes, and the
estimates of R-hat and of the ESS itself are also reliable then.

### What these numbers cannot see

Good numbers do not prove that the result is right. Here is a posterior with two separate peaks, at $-5$
and at 5. Both are equally high, so the mean is 0. Start all four chains near the left peak:

```python
def two_peaks(x):
    return math.exp(-((x + 5) ** 2) / 2) + math.exp(-((x - 5) ** 2) / 2)


rng = np.random.default_rng(9)
starts = (-6, -5.5, -4.5, -4)
fooled = np.array([metropolis(two_peaks, start, 1, 1000, rng)[0] for start in starts])
print(f"mean: {fooled.mean():.1f}, R-hat: {chain_ratio(fooled):.2f}")
```

```text
mean: -5.0, R-hat: 1.00
```

All chains agree, and all are wrong. Between the peaks lies a wide region with almost no height, and no
chain has crossed it. In a much longer run, one of them would cross it at some time, but nobody can tell
you how long to wait. Nothing in these draws says that the right peak exists. This is called
*pseudo-convergence* {footcite:p}`geyer-2011`. What helps is knowledge about your model. Ask whether two
very different answers could both explain the data, and start chains at different places.

```{figure} assets/bayesian_sampling_chains.svg
:alt: Three plots with four colored chains each. Left, all four chains jump over the same range between 0.2 and 1. In the middle, four chains crawl. One stays near 0.2, two near 0.4, and one rises from 0.8 to 0.95. Right, four chains jump around -5 and overlap perfectly, while a dashed line at 5 marks a second peak that no chain visits.

Left: the chains agree. Middle: they do not, and R-hat shows it. Right: they agree, but all of them miss
the second peak at 5.
```

### Exercises

1. Calculate R-hat for the chains 1, 2, 3, 4 and 2, 3, 4, 5.
2. Two chains are both 1, 2, 3, 4. Calculate R-hat. Then cut each chain into halves, and calculate it for
   the four chains 1, 2 and 3, 4 and 1, 2 and 3, 4. What does this show?
3. A report says: R-hat 1.002, ESS 90. Would you use the mean of these draws?

### Solutions

1. The averages are 2.5 and 3.5. Each chain has the variance $(1.5^2 + 0.5^2 + 0.5^2 + 1.5^2)/3 = 5/3$,
   so $W = 5/3$. The variance of the averages is $0.5^2 + 0.5^2 = 0.5$, so $B = 4 \cdot 0.5 = 2$. Then
   $V = \frac34 \cdot \frac53 + \frac24 = 1.75$, and $\hat R = \sqrt{1.75 / 1.667} = 1.025$. This is
   above 1.01, but with four draws, it could easily be chance.
2. The averages are equal, so $B = 0$. Then $V = \frac34 W$, and $\hat R = \sqrt{3/4} = 0.87$. Nothing
   looks wrong, although both chains rise all the time. (With few draws, R-hat can be below 1.) Now the
   halves: each has the variance 0.5, so $W = 0.5$. The averages are 1.5, 3.5, 1.5, and 3.5. Their own
   average is 2.5, and their variance is $4 \cdot 1^2 / 3 = 1.333$, so $B = 2 \cdot 1.333 = 2.667$. Then
   $V = \frac12 \cdot 0.5 + \frac12 \cdot 2.667 = 1.583$, and $\hat R = \sqrt{1.583 / 0.5} = 1.78$. The
   halves reveal the drift.
3. With care. The chains agree, but the draws are worth only 90 independent ones. The standard error is
   about $1/\sqrt{90}$, or 11%, of the standard deviation. The ends of an interval are even less
   accurate. Better: take more draws.

(divergent-steps-and-the-funnel)=

## 12. Divergent steps and the funnel

**Goal.** You know what a divergent step is, and why even a few of them are a warning. You need chapters
9 to 11.

### One landscape, two widths

Chapter 9 gave a rule: the step must be shorter than twice the width of the valley, and the width is the
standard deviation. But what if the valley is wide at one place and narrow at another one?

This happens often. Suppose that the workshop has several machines, and you want to know how much they
differ. Two numbers are unknown:

- $v$ says how different the machines are. The differences have the standard deviation $e^{v/2}$. Why not
  simply $v$? A standard deviation must be positive, and $v$ can be any number. But $e^{v/2}$ is always
  positive.
- $x$ is the difference between one machine and the average. So it comes from $N(0, e^v)$, because the
  variance is the square of the standard deviation: $(e^{v/2})^2 = e^v$.

Before any data, we take $N(0, 3^2)$ as the prior of $v$. If $v$ is small, all machines are almost equal,
and $x$ must be very close to 0. If $v$ is large, $x$ can be anywhere. So the width of the landscape in
the direction of $x$ is $e^{v/2}$:

| $v$ | Width $e^{v/2}$ | Longest possible step |
| --- | --- | --- |
| $-6$ | 0.050 | 0.0996 |
| 0 | 1 | 2 |
| 6 | 20.1 | 40.2 |

Seen from above, this landscape is a *funnel*: a wide mouth and a narrow neck. The sampler has only one
step for all of it. A step that works in the neck, 0.0996, needs about $20.1 / 0.0996 \approx 202$ steps
to cross one width of the mouth. A step that is right for the mouth is far too long for the neck.

```{figure} assets/bayesian_sampling_funnel.svg
:alt: Two scatter plots of draws. Left, the difference x is on the horizontal axis and v on the vertical one. The draws form a funnel that is wide at the top and narrow at the bottom. Orange crosses mark the starts of divergent paths. They are densest in the lower part of the funnel, and about four of ten lie above v = 0. Below v = -4, there are no draws. Right, the same model with the new variable z. The draws form an oval cloud from about v = -9 to 9 without any cross.

Left: the funnel with the step 0.5. A cross marks the place where a path *started* that later became
divergent, not the place where it failed. The neck below the dashed line is empty, although 9% of all
draws should be there. Right: the same model in the new form.
```

### What the sampler does in the neck

If a step is too long for the place where the ball is, the energy explodes, as in chapter 9 with the step
2.1. The total energy $H$ should stay the same. If it grows by more than 1000, the sampler stops this
path. This is a *divergent step*, or a *divergence*.

The failed step itself never becomes a draw. The small sampler below then stays where it is. The
no-U-turn sampler drops only the last extension of the path, the one that failed, and can still use an
earlier point. So every single draw is a sensible place. Why is a divergence still a problem? Because of
*where* it happens. The paths can start anywhere, but they fail when they roll into the neck. So the
sampler does not get in, and the neck is missing in the result. Divergences are like smoke: the smoke
itself is not the problem, but it tells you where the fire is. They are a very sensitive sign of such
narrow regions {footcite:p}`betancourt-2017`.

### Try it

Here, we know the right answer. There are no data, so the posterior is the prior: $v$ has the mean 0 and
the standard deviation 3, and it is below $-4$ with the probability 0.091.

The energy is $U = \frac{v^2}{18} + \frac{x^2 e^{-v}}{2} + \frac{v}{2}$. The first part is the bell curve
of $v$, the second one that of $x$. The third part comes from the factor $1/s$ in front of the bell curve
{eq}`bs-normal`. The energy is minus the logarithm, and
$-\ln \frac1s = \ln s = \ln e^{v/2} = \frac{v}{2}$. In chapter 9, this part was a constant, and we left
it out. This time, $s$ changes with $v$, so it has to stay. You do not have to find the slopes yourself.
PyMC does this for every model. The function below is the sampler of chapter 9 for several unknown
numbers. Each of them has its own speed, and $H$ contains $p^2/2$ for each of these speeds. New is the
check for divergences:

```python
def sample_landscape(energy, slope, start, step, steps, count, rng):
    place = np.array(start, dtype=float)
    places, divergent = np.empty((count, place.size)), np.zeros(count, dtype=bool)
    for i in range(count):
        end, speed = place, rng.normal(size=place.size)
        before = energy(end) + speed @ speed / 2
        for _ in range(steps):
            end, speed = leapfrog(end, speed, step, slope)
            error = energy(end) + speed @ speed / 2 - before
            if error > 1000:
                divergent[i] = True
                break
        if not divergent[i] and rng.random() < math.exp(min(0, -error)):
            place = end
        places[i] = place
    return places, divergent


def funnel_energy(place):
    v, x = place
    return v**2 / 18 + x**2 * math.exp(-v) / 2 + v / 2


def funnel_slope(place):
    v, x = place
    return np.array([v / 9 - x**2 * math.exp(-v) / 2 + 1 / 2, x * math.exp(-v)])


funnel, divergent = sample_landscape(
    funnel_energy, funnel_slope, (0, 1), 0.5, 20, 4000, np.random.default_rng(8)
)
print("more than 100 divergences:", divergent.sum() > 100)
print("v below -4:", np.mean(funnel[:, 0] < -4).round(3), "instead of 0.091")
```

```text
more than 100 divergences: True
v below -4: 0.0 instead of 0.091
```

The draws miss the neck completely. (With other random numbers, the chain sometimes slips into the neck,
and then sits there at the same place for hundreds of draws. This is no better.) Calculate where the step
0.5 stops working: the width must be at least 0.25, so $e^{v/2} = 0.25$ and $v = 2 \ln 0.25 = -2.77$.
Below this value, the sampler has hardly a chance. In fact, every single divergent path of this run had
rolled below $-2.77$ before it failed, also those that started high up in the funnel. And the result does
not look strange. If you did not know the right answer, only the divergences would warn you.

### What helps

*A shorter step* helps a little. In `no_u_turn_sampling`, you get it with a larger `target_accept`, such
as 0.99. But the funnel becomes narrower without an end, so there is always a place that is too narrow.

*Another way to write the model* solves the problem. Do not draw $x$ itself. Draw a number $z$ from
$N(0, 1)$, and then calculate

$$
x = e^{v/2} \cdot z .
$$ (bs-new-form)

*Example.* With $v = -4$ and $z = 0.5$, you get $x = e^{-2} \cdot 0.5 = 0.068$. With $v = 4$ and the same
$z$, you get $x = e^{2} \cdot 0.5 = 3.69$.

The model is the same: if you multiply draws from $N(0, 1)$ by $s$, you get draws from $N(0, s^2)$. But
now the sampler moves in the landscape of $v$ and $z$. They have nothing to do with each other. The width
is 3 in one direction and 1 in the other one, everywhere. The funnel is gone:

```python
def round_energy(place):
    v, z = place
    return v**2 / 18 + z**2 / 2


def round_slope(place):
    v, z = place
    return np.array([v / 9, z])


better, problems = sample_landscape(
    round_energy, round_slope, (0, 1), 0.5, 20, 4000, np.random.default_rng(8)
)
print("divergences:", problems.sum())
print("v below -4:", np.mean(better[:, 0] < -4).round(2), "instead of 0.09")
```

```text
divergences: 0
v below -4: 0.1 instead of 0.09
```

Funnels appear in all models in which groups differ by an unknown amount. The guide to [hierarchical
models](hierarchical_models.md) explains them, and when which form is better.

### Exercises

1. How wide is the funnel at $v = -4$? What is the longest possible step there?
2. A colleague has 5 divergences in 4000 draws. "This is only 0.1%", he says, "so the error is at most
   0.1%." What do you answer?
3. In the new form, which $x$ belongs to $v = 2$ and $z = -1$? Which standard deviation does $x$ have if
   $v = 2$?

### Solutions

1. $e^{-4/2} = e^{-2} = 0.135$. The longest possible step is twice as long: 0.271.
2. The number of divergences does not say how much is missing. They only mark the entrance to a region
   that the sampler could not explore. This region can contain much more than 0.1%. Look at *where* they
   are, and change the model or the step.
3. $x = e^{1} \cdot (-1) = -2.72$. The standard deviation is $e^{2/2} = 2.72$.

(a-first-model-in-pymc)=

## 13. A first model in PyMC

**Goal.** You can write a model in PyMC, draw from it with `no_u_turn_sampling`, and read every part of
the answer. You need chapters 4, 11, and 12.

### Write the model

You now know what happens inside a sampler. From here on, a program does the work. PyMC is a Python
package in which you write down a model almost as on paper. Take the pipe from chapter 4, because we know
the exact answer: the mean 11.6 and the standard deviation 1.79.

```python
import pymc as pm

from axilentra.errors import ConvergenceError
from axilentra.probability import no_u_turn_sampling

with pm.Model() as pipe:
    length = pm.Normal("length", 10, 4)
    measurement = pm.Normal("measurement", length, 2, observed=12)
```

Read it line by line:

- `with pm.Model() as pipe:` starts a model. Everything that is indented below belongs to it.
- `pm.Normal("length", 10, 4)` is the prior: an unknown number with the name "length", from a normal
  distribution with the mean 10 and the *standard deviation* 4. (In this guide, $N(10, 4^2)$ has the
  variance at the second place. PyMC wants the standard deviation.)
- The next line says how the data come about: the measurement is normal around the true length, with the
  standard deviation 2. The word `observed` tells PyMC that this number is known. This is the likelihood.

You do not write Bayes' rule anywhere. PyMC multiplies prior and likelihood, and it finds the slopes by
itself.

### Draw

```python
sample = no_u_turn_sampling(pipe, 1000)
print("names:", list(sample.draws))
print("shape of the draws:", sample.draws["length"].shape)
```

```text
names: ['length']
shape of the draws: (4, 1000)
```

The function ran 4 chains. Each one made 1000 steps of warmup, which are thrown away, and then 1000
draws. So you have 4000 draws of the length. Most of the time went into the preparation: PyMC first
translates the model into fast machine code.

Random numbers on a computer come from a calculation that starts with a number, the *seed*. The same seed
gives the same draws again. This was the number in `default_rng(1)` in chapter 6. `no_u_turn_sampling`
has the argument `seed` for it. Its default is always 0, so you get the same draws each time that you run
the code on the same computer with the same versions of the packages. To see how much a result depends on
chance, run it again with another number, such as `seed=1`.

Now use the draws as in chapter 6:

```python
length_draws = sample.draws["length"].ravel()  # all chains in one row
print("mean:", length_draws.mean().round(1))
print("standard deviation:", length_draws.std().round(1))
print("95% interval:", np.quantile(length_draws, [0.025, 0.975]).round(0))
print("longer than 10 m:", np.mean(length_draws > 10).round(2))
```

```text
mean: 11.6
standard deviation: 1.8
95% interval: [ 8. 15.]
longer than 10 m: 0.81
```

The exact interval is 8.1 to 15.1, and the exact chance of more than 10 m is 0.81.

```{figure} assets/bayesian_sampling_pipe.svg
:alt: A histogram of 4000 draws of the length from 5 to 18 meters, with the exact bell curve around 11.6 on top of it. The bars follow the curve closely.

The draws of the sampler and the exact density from chapter 4.
```

### Before you use the result: read the other fields

```python
print("divergences:", sample.divergences.sum())
print("R-hat at most 1.01:", sample.convergence_ratios["length"] <= 1.01)
print("effective size at least 400:", sample.effective_sizes["length"] >= 400)
print("standard error of the mean:", sample.standard_errors["length"].round(2))
```

```text
divergences: 0
R-hat at most 1.01: True
effective size at least 400: True
standard error of the mean: 0.05
```

- `divergences` marks each draw with a divergent step. The sum should be 0.
- `convergence_ratios` contains R-hat of each unknown number.
- `effective_sizes` contains the effective sample size, the smaller one of center and ends. Here, it is
  about 1300. So 4000 draws are worth 1300 independent ones.
- `standard_errors` contains the Monte Carlo error of the mean. Here, it is 0.05. So the first digit
  after the point is almost certain, and the second one is not. Write 11.6, and not 11.609.

### When the function warns you

You do not have to check these limits yourself. If R-hat is above 1.01, if the effective sample size is
below 400, or if there was a divergence, the function gives a `ConvergenceWarning` with all reasons. It
also warns you if a value that the model calculates, such as a square root, is not a finite number. If
R-hat is above 1.1, it refuses to return the draws and raises a `ConvergenceError`.

Write the funnel of chapter 12 in PyMC, in the bad form. Depending on the seed, you can get a warning or
an error. For such a test, we want to see the draws in both cases. The error carries them in its
attribute `result`:

```python
def look_at(model, **settings):
    """Return the draws even if they are not reliable. Do not draw conclusions from them."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return no_u_turn_sampling(model, **settings)
        except ConvergenceError as error:
            return error.result


with pm.Model() as bad_form:
    v = pm.Normal("v", 0, 3)
    x = pm.Normal("x", 0, pm.math.exp(v / 2))

suspicious = look_at(bad_form, draws=1000)
print("divergences found:", suspicious.divergences.sum() > 0)
print("effective size of v below 400:", suspicious.effective_sizes["v"] < 400)
```

```text
divergences found: True
effective size of v below 400: True
```

Without `look_at`, our run stops with this error:

> ConvergenceError: The draws are not usable: the chains disagree: R-hat is 1.143 for 'v'; the draws are
> worth only 16 independent ones for 'v'; 433 draw(s) diverged, so a part of the distribution may be
> missing. Use a target_accept closer to 1. If that does not help, write the model in another form, see
> https://axilentra.readthedocs.io/en/latest/theory/probability/no_u_turn_sampling.html.
> The model has no data, so check whether the argument 'observed' of a variable is missing. The attribute
> 'result' of this error contains the result, to find out what went wrong

You can now read every word of it. (This model has no data on purpose.) Never hide such a message in real
work. Here, we do it only to look at the draws.

### When the data cannot answer

One mistake leads to an error almost every time. The pipe has two parts, and you want to know the length
of each one. But you have only measured the *total* length, 12 m. And you do not want to influence the
result, so you use flat priors that allow any number:

```python
with pm.Model() as two_parts:
    first = pm.Flat("first")
    second = pm.Flat("second")
    total = pm.Deterministic("total", first + second)
    pm.Normal("measurement", total, 2, observed=12)

lost = look_at(two_parts, draws=100, warmup=100)
print("R-hat of the first part above 1.1:", lost.convergence_ratios["first"] > 1.1)
print("total length:", lost.draws["total"].mean().round(0))
```

```text
R-hat of the first part above 1.1: True
total length: 12.0
```

(`pm.Deterministic` gives a name to a calculated number, so that its draws are also in the result.)

The total is fine. But the parts can be 5 and 7, or 1000 and $-988$. The data say nothing about it, and
neither do the priors. So there is no posterior, and the chains walk away in all directions. More draws
cannot help. What is missing is information: measure one part, or write down what you know, for example
that each part has about 6 m, with a standard deviation of 3 m.

### Exercises

1. Our run gave the mean 11.609 with the standard error 0.050. The exact value is 11.6. Is the sampler
   wrong?
2. Write the model for the case that you measured twice, 12 m and 14 m. Hint: `observed` also accepts a
   list. Compare with exercise 3 of chapter 4.
3. Write the funnel in the good form, with $z$ and `pm.Deterministic`. Look at the divergences.
4. Repair the model of the two parts with the prior knowledge from the text. What do you learn about the
   first part?

### Solutions

**Solution 1.** No. The difference is 0.009, which is only 0.2 standard errors. Differences up to two
standard errors are normal.

**Solution 2.** The exact result is the mean 12.67 and the variance 1.78, so the standard deviation 1.33:

```python
with pm.Model() as measured_twice:
    length = pm.Normal("length", 10, 4)
    pm.Normal("measurements", length, 2, observed=[12, 14])

twice = no_u_turn_sampling(measured_twice, 1000).draws["length"]
print("mean:", twice.mean().round(1), " standard deviation:", twice.std().round(1))
```

```text
mean: 12.7  standard deviation: 1.3
```

**Solution 3.** There are no divergences, and $v$ has the right standard deviation 3:

```python
with pm.Model() as good_form:
    v = pm.Normal("v", 0, 3)
    z = pm.Normal("z", 0, 1)
    x = pm.Deterministic("x", pm.math.exp(v / 2) * z)

healthy = no_u_turn_sampling(good_form, 1000)
print("divergences:", healthy.divergences.sum())
print("standard deviation of v:", healthy.draws["v"].std().round(1))
```

```text
divergences: 0
standard deviation of v: 3.0
```

**Solution 4.** The sampler works now. Before the measurement, the total had the mean 12. The measurement
is also 12, so the means stay at 6:

```python
with pm.Model() as repaired:
    first = pm.Normal("first", 6, 3)
    second = pm.Normal("second", 6, 3)
    pm.Normal("measurement", first + second, 2, observed=12)

parts = no_u_turn_sampling(repaired, 1000).draws
print("first part:", parts["first"].mean().round(1), "+-", parts["first"].std().round(1))
print("total:", (parts["first"] + parts["second"]).std().round(1))
```

```text
first part: 6.0 +- 2.4
total: 1.8
```

The first part is still uncertain by more than 2 m (exactly 2.3 m), but the total only by 1.8 m. If the
first part is longer than expected, the second one must be shorter. The draws show this by themselves,
because each draw contains both parts together.

(when-does-a-seal-fail)=

## 14. A complete study: when does a seal fail?

**Goal.** You can go the whole way from a question to an answer, and check each step. You need all
earlier chapters.

### The question and the data

The workshop has a new type of seal. At which pressure does it fail? For each of six pressures, it tests
10 seals and counts the failures:

| Pressure in bar | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- |
| Failures of 10 | 0 | 1 | 3 | 6 | 8 | 10 |

A customer asks two questions. At which pressure does half of the seals fail? And how large is the chance
that a seal fails at 4 bar?

### Step 1: a curve from 0 to 1

The chance of a failure rises with the pressure. A straight line does not fit: it would leave the range
from 0 to 1. We need a curve that starts near 0, rises, and ends near 1. The usual choice is the
*logistic function*:

$$
p = \frac{1}{1 + e^{-x}} .
$$ (bs-logistic)

For $x = 0$, it is $1/2$. For $x = 2.2$, it is $1/(1 + 0.111) = 0.9$. For $x = -2.2$, it is 0.1. For very
large $x$, it approaches 1.

The other direction is called *logit*: $x = \ln \frac{p}{1 - p}$. The fraction $\frac{p}{1 - p}$ is the
ratio from chapter 1, the odds. For example, $\ln \frac{0.9}{0.1} = \ln 9 = 2.2$.

Now let $x$ depend on the pressure by a straight line:

$$
x = a + b \, (\text{pressure} - 4.5) .
$$ (bs-seals)

- $a$ is the *level*. It sets the chance of a failure at 4.5 bar, the middle of the tests.
- $b$ is the *steepness*. One bar more adds $b$ to $x$, and multiplies the odds by $e^b$.

*Example.* Take $a = -0.3$ and $b = 1.5$. At 4 bar, $x = -0.3 + 1.5 \cdot (-0.5) = -1.05$. The chance of
a failure is $1/(1 + e^{1.05}) = 0.26$. Half of the seals fail where $x = 0$. This is the pressure

$$
4.5 - \frac{a}{b} = 4.5 + \frac{0.3}{1.5} = 4.7 \text{ bar} .
$$

*Why subtract 4.5?* Without it, $a$ would be the logit at a pressure of 0 bar, far away from all tests.
Then a steeper curve would always need a lower $a$, and both numbers would depend strongly on each other.
The sampler can work with this, but it needs longer paths.

### Step 2: the prior, and a look at what it says

We know little about $a$ and $b$. Take $N(0, 5^2)$ for both. Is this a good choice? Nobody has a feeling
for a logit. So translate the prior into something that you can judge: draw from the prior, and look at
the curves.

```python
pressure = np.array([2, 3, 4, 5, 6, 7])
failures = np.array([0, 1, 3, 6, 8, 10])


def failure_chance(level, steepness, pressure):
    return 1 / (1 + np.exp(-(level + steepness * (pressure - 4.5))))


rng = np.random.default_rng(9)
prior_level, prior_steepness = rng.normal(0, 5, size=(2, 10_000))
middle = failure_chance(prior_level, prior_steepness, 4.5)
print("falling curves:", np.mean(prior_steepness < 0).round(2))
print("chance at 4.5 bar below 0.01 or above 0.99:", np.mean(abs(middle - 0.5) > 0.49).round(2))
```

```text
falling curves: 0.5
chance at 4.5 bar below 0.01 or above 0.99: 0.37
```

Half of the curves fall: they say that more pressure means fewer failures. This is not sensible. And in
more than a third of them, a pressure of 4.5 bar is almost certainly harmless or almost certainly deadly.
So the prior allows much more than we believe. We accept this here because the data are strong enough to
correct it. But it has to be checked, and exercise 2 does so.

### Step 3: the model

How likely is it that 3 of 10 seals fail if each one fails with the chance $p$? In chapter 3, we had the
same question with four seals: number of orders, times $p$ for each failure, times $1 - p$ for each seal
that holds. This is called the *binomial distribution*. PyMC has it, and it accepts the logit directly:

```python
with pm.Model() as seals:
    level = pm.Normal("level", 0, 5)
    steepness = pm.Normal("steepness", 0, 5)
    logit = level + steepness * (pressure - 4.5)
    pm.Binomial("failures", n=10, logit_p=logit, observed=failures)
    pm.Deterministic("half", 4.5 - level / steepness)

result = no_u_turn_sampling(seals, 2000)
```

### Step 4: can we trust the draws?

```python
worst_ratio = max(float(ratio) for ratio in result.convergence_ratios.values())
worst_size = min(float(size) for size in result.effective_sizes.values())
print("divergences:", result.divergences.sum())
print("worst R-hat at most 1.01:", worst_ratio <= 1.01)
print("smallest effective size at least 1000:", worst_size >= 1000)
```

```text
divergences: 0
worst R-hat at most 1.01: True
smallest effective size at least 1000: True
```

There was no warning either. So the chains agree, and there are enough draws.

### Step 5: an independent check

There are only two unknown numbers. So we can afford the grid of chapter 3, with 400 values for each:

```python
def seals_on_a_grid(prior_deviation):
    levels = np.linspace(-5, 5, 400)[:, None]  # a column
    steeps = np.linspace(-2, 8, 400)[None, :]  # a row
    logarithm = -(levels**2 + steeps**2) / (2 * prior_deviation**2)
    for tested, failed in zip(pressure, failures, strict=True):
        logit = levels + steeps * (tested - 4.5)
        logarithm = logarithm + failed * logit - 10 * np.log1p(np.exp(logit))
    certainty = np.exp(logarithm - logarithm.max())
    return levels, steeps, certainty / certainty.sum()


levels, steeps, certainty = seals_on_a_grid(5)
at_four = failure_chance(levels, steeps, 4)
print("grid:   level", np.sum(levels * certainty).round(2), end=", ")
print("steepness", np.sum(steeps * certainty).round(2), end=", ")
print("chance at 4 bar", np.sum(at_four * certainty).round(2))

level_draws = result.draws["level"].ravel()
steepness_draws = result.draws["steepness"].ravel()
at_four_draws = failure_chance(level_draws, steepness_draws, 4)
print("draws:  level", level_draws.mean().round(2), end=", ")
print("steepness", steepness_draws.mean().round(2), end=", ")
print("chance at 4 bar", at_four_draws.mean().round(2))
```

```text
grid:   level -0.32, steepness 1.54, chance at 4 bar 0.26
draws:  level -0.32, steepness 1.54, chance at 4 bar 0.26
```

(The grid works with logarithms, because the product of 60 chances is a tiny number. For $k$ failures of
10, we need the logarithm of $p^k (1 - p)^{10 - k}$, which is $k \ln p + (10 - k) \ln(1 - p)$. Multiply
the top and the bottom of the logistic function {eq}`bs-logistic` by $e^x$. This gives
$p = \frac{e^x}{1 + e^x}$. Then $1 - p = \frac{1}{1 + e^x}$, so

$$
\ln p = x - \ln(1 + e^x) , \qquad \ln(1 - p) = -\ln(1 + e^x) .
$$

Put both in. The sum is $k x - 10 \ln(1 + e^x)$, which is what the code calculates, with $x$ from
{eq}`bs-seals`.)

Both ways agree up to the Monte Carlo error. With five or ten unknown numbers, this check would be
impossible. But you could still try the same model with invented data for which you know the true values.

### Step 6: the answer

```python
half = result.draws["half"].ravel()
print("half of the seals fail at:", np.median(half).round(2), "bar")
print("95% interval:", np.quantile(half, [0.025, 0.975]).round(2))
print("chance of a failure at 4 bar:", at_four_draws.mean().round(2))
print("95% interval:", np.quantile(at_four_draws, [0.025, 0.975]).round(2))
```

```text
half of the seals fail at: 4.71 bar
95% interval: [4.19 5.26]
chance of a failure at 4 bar: 0.26
95% interval: [0.11 0.44]
```

Write it for the customer in plain words: "Half of these seals fail at about 4.7 bar. With 95% certainty,
this pressure is between 4.2 and 5.3 bar. At 4 bar, about one of four seals fails, and it could be
between one of nine and almost one of two. We tested only 60 seals, so the second answer is rough."

```{figure} assets/bayesian_sampling_seals.svg
:alt: Two plots of the chance of a failure against the pressure from 1 to 8 bar. Left, 40 curves from the prior. Many of them jump suddenly from 0 to 1, and about half of them fall. Right, the curve from the posterior rises from near 0 at 2 bar to near 1 at 7 bar, with a shaded 95% band. The six points of the data lie close to the curve. Dashed lines mark one half at 4.7 bar.

Left: what the prior considers possible. Right: what remains after 60 tests, with the 95% band and the
data.
```

Each draw of the posterior is one pair $(a, b)$, and so one complete curve. This is why every further
question is easy: calculate the answer for each draw, and look at the distribution of the answers. We did
this for the pressure at which half of the seals fail, and for the chance at 4 bar. For the second one,
we did not even have to change the model.

### Exercises

1. By how much does one bar more multiply the odds of a failure? Use the steepness 1.54.
2. Does the prior decide the answer? Repeat the grid with the prior standard deviation 2 instead of 5,
   and compare the mean of the steepness and the chance at 4 bar.
3. The customer wants to use the seals at 3 bar. Calculate the mean and the 95% interval of the chance of
   a failure from the draws.
4. The customer also asks about 12 bar, and the model answers "almost 100%". What do you add to this
   answer?

### Solutions

**Solution 1.** By $e^{1.54} \approx 4.7$.

**Solution 2.** The narrower prior pulls the steepness a little toward 0. The chance at 4 bar hardly
changes:

```python
for deviation in (5, 2):
    levels, steeps, certainty = seals_on_a_grid(deviation)
    chance = np.sum(failure_chance(levels, steeps, 4) * certainty)
    print(f"prior {deviation}: steepness {np.sum(steeps * certainty):.2f}, chance {chance:.2f}")
```

```text
prior 5: steepness 1.54, chance 0.26
prior 2: steepness 1.50, chance 0.27
```

**Solution 3.** The chance is small, but not zero:

```python
at_three = failure_chance(level_draws, steepness_draws, 3)
print("mean:", at_three.mean().round(2))
print("95% interval:", np.quantile(at_three, [0.025, 0.975]).round(2))
```

```text
mean: 0.08
95% interval: [0.01 0.2 ]
```

**Solution 4.** No seal was tested above 7 bar. The answer comes only from the assumed form of the curve.
It is plausible here, but the data cannot confirm it.

(mistakes-limits-and-questions)=

## 15. Mistakes, limits, and questions

**Goal.** You recognize the most common mistakes, and you can explain the whole path of this guide. You
need all earlier chapters.

### Common mistakes

- **Ignoring divergences.** They are not lost draws. They show that a part of the posterior may be
  missing (chapter 12).
- **Counting dependent draws as independent.** 4000 draws with the effective size 500 are as accurate as
  500 independent ones (chapter 7).
- **Reporting too many digits.** The standard error of the mean says which digits are reliable (chapter
  13).
- **Trusting good numbers too much.** R-hat and the effective size compare the chains only with each
  other. A second peak that no chain has visited stays invisible (chapter 11).
- **Confusing a good sampler with a good model.** The sampler answers the question: what follows from
  this model and these data? It does not ask whether the model describes the world. Compare the model
  with the data, as in the figure of chapter 14.
- **Hiding the prior.** With little data, the prior matters. Say which one you used, and try a second
  one.
- **Asking for a mean that does not exist.** Some distributions have such heavy ends that the average of
  their draws never settles. R-hat can still look good, because it uses ranks. If a few draws are
  thousands of times larger than the others, report the median and quantiles.

### Limits of the method

- *All unknown numbers must be continuous.* There is no slope between whole numbers (chapter 9).
- *Unknown numbers of very different size.* The sampler learns their widths during the warmup, but it
  begins as if all of them were about 1. Widths from 0.001 to 1000 in the same model are no problem. If
  yours are much smaller or larger, write the model in other units.
- *Time.* Each draw needs many calculations of the slope, and each of them uses all data. With a large
  model and much data, this can take very long. [Variational inference](variational_inference.md) can
  be faster then, but it gives only an approximation.
- *Groups.* For estimates from several groups, you do not have to write a model. The guide to
  [hierarchical models](hierarchical_models.md) explains the function that Axilentra has for them.

### A list for your own work

1. What is the question, and which unknown number answers it?
2. How do the data come about? This is the likelihood.
3. What do you know before? Write it as a prior, draw from it, and look.
4. Sample. Is there a warning or an error?
5. Does the model describe the data?
6. Does another sensible prior change the answer?
7. Write the answer with an interval, in the words of the person who asked.

### Exercises

These questions go through the whole guide. Answer each one in two or three sentences, as if a friend had
asked you.

1. Why does a certainty of 90% that a test finds a fault not mean that an alarm is right with 90%?
2. Why do we use random draws, if random draws have an error?
3. Why does the Metropolis algorithm not need the total area below the posterior?
4. What does the slope give to the sampler that the height alone does not?
5. What does the no-U-turn rule save you from?
6. R-hat is 1.00, the effective size is 3000, and there are 40 divergences. Do you report the result?
7. A friend shows you a posterior that is much narrower than the prior. Does this prove that her model is
   right?

### Solutions

1. An alarm can also come from a good seal. If good seals are much more common than faulty ones, most
   alarms come from them. You have to multiply by how common faults are (chapter 2).
2. The work for a grid grows explosively with the number of unknown numbers. The error of random draws
   depends only on their number, and on how dependent they are, and you can calculate it (chapters 5 to
   7).
3. It uses only the ratio of two heights. The area is a factor in both of them and cancels (chapter 8).
4. A direction. So the sampler can take long steps toward plausible places, and they are still accepted
   almost always. With the height alone, it has to guess the direction (chapter 9).
5. From choosing the length of the path. A short path crawls, and a long one returns to its start and
   wastes the work (chapter 10).
6. No. The chains agree with each other, but they may all miss the same region. Find the place of the
   divergences, and try a larger `target_accept` or another form of the model (chapter 12).
7. No. It shows that the data contain much information about the unknown number, *if* the model is right.
   A wrong model can also give a narrow posterior. Compare its predictions with the data.

## What you can do now

You started with two boxes and a blue seal. Now you can write down what you know before the data, combine
it with the data, and explain how a computer walks through the possible answers. You know why it uses the
slope, when it turns back, and which numbers tell you that something went wrong. Most of all, you know
that a calm sampler does not prove that the answer is right.

Good next steps:

- [The no-U-turn sampler](../probability/no_u_turn_sampling.md): the theory page of `no_u_turn_sampling`,
  with the exact rules and limits of the function.
- [Hierarchical models](hierarchical_models.md): several groups that are similar but not equal.
- [Variational inference](variational_inference.md): an approximation of the posterior without a sampler.
- [Learning from few data](../../tutorials/tutorial-21-learning-from-few-data.md): a tutorial with
  two notebooks that you can run.

The figures are created by
[`docs/theory/guides/assets/bayesian_sampling.py`](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/guides/assets/bayesian_sampling.py).

## References and Further Reading

- The book of Gelman and others {footcite:p}`gelman-2013` is the standard text about Bayesian statistics.
  Its first three chapters continue chapters 1 to 4 and 14 of this guide, and its chapter 11 continues
  chapters 7, 8, and 11.
- Geyer {footcite:p}`geyer-2011` introduces Markov chains and the Metropolis algorithm, with an honest
  view of their dangers.
- Betancourt {footcite:p}`betancourt-2017` explains Hamiltonian Monte Carlo and divergences with many
  pictures and few proofs. It is the best next text after chapters 9 and 12.
- Hoffman and Gelman {footcite:p}`hoffman-2014` describe the no-U-turn sampler. Read it if you want to
  know the complete rules of chapter 10.
- Vehtari and others {footcite:p}`vehtari-2021` explain the improved R-hat and the effective sample size,
  and recommend the limits of chapter 11.

```{footbibliography}
```
