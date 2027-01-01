# Vine copulas, step by step

When the wind is strong, the waves are high and the ferry is late. Three quantities move together, each
in its own unit, and not always in the same way. Maybe they agree only loosely on normal days, and very
closely on stormy ones. A *vine copula* is a model that can describe this. It splits a complicated
relation of many quantities into simple relations of two.

This guide leads you there in small steps. At the end, you can read a vine copula, calculate a small one
by hand, fit one to your data, and say where its answer can be trusted.

**Who it is for.** You need school mathematics: fractions, powers, logarithms, averages, graphs, and the
probability of an event. Everything else is explained before it is used. Basic Python with NumPy helps
with the code, but you can follow the ideas without it.

**How to read it.** Each chapter needs the earlier ones, so start at the beginning. Calculate the
examples on paper. Solve the exercises before you look at the solutions, which follow directly after
them. If an exercise is hard, read its chapter once more: the next chapter will use the same idea.

| Chapter | You learn |
| --- | --- |
| [1](#one-variable-from-values-to-positions) | to replace values by positions between 0 and 1 |
| [2](#two-variables-do-they-move-together) | to measure whether two variables move together |
| [3](#copulas-the-relation-alone) | what a copula is |
| [4](#families-of-copulas) | that a relation has a shape: common extremes |
| [5](#more-families) | to find a family for each shape |
| [6](#what-one-variable-says-about-the-other) | what one variable says about another one |
| [7](#three-variables-from-pairs) | to build a model of three variables from pairs |
| [8](#more-variables-trees) | to do the same for more variables |
| [9](#what-the-model-leaves-out) | what such a model leaves out |
| [10](#how-good-is-a-model) | to judge a model with a number |
| [11](#fitting-a-vine-copula-to-data) | to fit a vine copula to data with Axilentra |
| [12](#chain-or-star) | to choose between two structures |
| [13](#checking-a-model) | to check a model and to avoid mistakes |
| [14](#a-complete-study) | to do a complete study, and then one of your own |

## Before you start

### The story

A small ferry crosses a bay every day. For five days, we write down the wind and the height of the waves.
The numbers are invented:

| Day | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Wind in m/s | 6 | 5 | 14 | 3 | 9 |
| Waves in m | 1.6 | 0.9 | 2.4 | 0.4 | 1.1 |

Each day is one *observation*. Wind and waves are two *variables*. These five days are small enough for
calculations by hand, and we use them until chapter 10. Later, a longer table adds the delay of the
ferry.

```{figure} assets/vine_copulas_days.svg
:alt: Scatter plot of five numbered days with the wind from 3 to 14 m/s on the horizontal axis and the height of the waves from 0.4 to 2.4 m on the vertical one. Days 4, 2, 5, and 3 rise from the lower left to the upper right. Day 1 has less wind than day 5 but higher waves.

The five days. More wind usually comes with higher waves, but day 1 has higher waves than day 5 with less
wind.
```

### Two ideas about curves

You will meet two words again and again. Both have a simple meaning in a graph.

**Slope.** The slope says how steep a curve is: by how much it rises for each step to the right. To find
the slope of $y = x^2$ at $x = 1$, take a small step to 1.01. The curve rises from 1 to
$1.01^2 = 1.0201$. So the slope is about $0.0201 / 0.01 = 2.01$. With the step 0.001, it is 2.001. The
smaller the step, the closer the result comes to 2. This number is the slope at $x = 1$. In school, it
may have been called the *derivative*.

**Area.** The area below a curve adds up what the curve says in many places. You can calculate it with
narrow bars: multiply the height of each bar by its width, and add everything.

### Notation and code

- $P(\dots)$ is the probability of the event in the parentheses, from 0 to 1.
- $\ln$ is the natural logarithm. It belongs to the number $e \approx 2.718$: if $e^x = y$, then
  $x = \ln y$. Three rules are enough for us: $\ln 1 = 0$, $\ln(ab) = \ln a + \ln b$, and
  $\ln(a^b) = b \ln a$.
- $\approx$ means "about equal".
- We number variables from 0, as Python does. This avoids mistakes later.

All code blocks belong together: a later block uses what an earlier one has defined. You need Axilentra
with two optional packages:

```bash
pip install "axilentra[scipy,pyvinecopulib]"
```

```python
import numpy as np
from scipy import stats

from axilentra.probability import empirical_copula, vine_copula

wind = np.array([6, 5, 14, 3, 9])  # m/s
waves = np.array([1.6, 0.9, 2.4, 0.4, 1.1])  # m
```

(one-variable-from-values-to-positions)=

## 1. One variable: from values to positions

**Goal.** You can replace measurements in any unit by numbers between 0 and 1.

### The share of days up to a value

Is a wind of 7 m/s strong? That depends on the place. A number without a comparison says little. So ask
instead: on how many days was the wind at most 7 m/s? In our table, these are the days 1, 2, and 4. This
is three of five days, or $3/5$.

For a long time of many days, this share becomes a probability. It has a name. The *distribution
function* of a variable $X$ is

$$
F(x) = P(X \le x) ,
$$ (vg-distribution-function)

in words: the probability that $X$ is at most $x$. Here, $X$ is the variable, such as the wind on a day
that we do not know yet, and $x$ is a fixed number, such as 7. The function starts at 0 for very small
$x$, never falls, and ends at 1.

*Example.* You wait for a taxi. Let the waiting time have the distribution function
$F(x) = 1 - e^{-x/2}$, with $x$ in minutes. This is called the *exponential distribution* with the
mean 2. The probability of waiting at most one minute is

$$
F(1) = 1 - e^{-1/2} = 1 - 0.6065 = 0.3935 .
$$

The opposite question is also useful: how long do 90% of the people wait at most? You need the $x$ with
$F(x) = 0.9$. This $x$ is the *quantile* for 0.9. We write it as $F^{-1}(0.9)$, because it turns the
function around.

### Density: where the values are

On which waiting times do most people fall? Take a narrow interval and divide its probability by its
width:

$$
\frac{P(1 < X \le 1.1)}{0.1} = \frac{F(1.1) - F(1)}{0.1} = \frac{0.4231 - 0.3935}{0.1} \approx 0.296 .
$$

With narrower and narrower intervals, the result approaches 0.303. This number is the *density* at 1. It
is a probability *per minute*, and not a probability. By its definition, it is the slope of $F$.

The density is large where values are frequent. To get a probability back, take the area below the
density between two values. The whole area is 1, because some value must occur.

### Positions in a table

Now back to the five days. Sort the values of one variable. The place of a value in this order is its
*rank*: 1 for the smallest value and 5 for the largest one. Then divide the rank by the number of days
plus one:

$$
\text{position} = \frac{\text{rank}}{n + 1} ,
$$ (vg-position)

where $n$ is the number of observations, here 5.

| Day | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Wind | 6 | 5 | 14 | 3 | 9 |
| Rank | 3 | 2 | 5 | 1 | 4 |
| Position of the wind | 3/6 | 2/6 | 5/6 | 1/6 | 4/6 |
| Waves | 1.6 | 0.9 | 2.4 | 0.4 | 1.1 |
| Rank | 4 | 2 | 5 | 1 | 3 |
| Position of the waves | 4/6 | 2/6 | 5/6 | 1/6 | 3/6 |

The position says where a day stands among all days. A position of 1/2 is the middle. A position close to
1 means a very windy day *for this place*. The unit has disappeared: measure the wind in km/h, and all
positions stay the same.

*Why $n + 1$ and not $n$?* With $n$, the windiest day would get the position $5/5 = 1$, as if more wind
were impossible. With $n + 1$, the five positions keep the same distance from 0 and from 1. Many formulas
of this guide also do not work at exactly 0 or 1.

*Equal values* share their ranks. In 7, 7, 9, the two smallest values would have the ranks 1 and 2. Both
get the average 1.5.

### Positions are spread evenly

Positions have a property that we need in every later chapter. A tenth of all days has a position between
0 and 0.1, another tenth between 0.1 and 0.2, and so on. Every part of the same width contains the same
share. Such a variable has the *uniform distribution* from 0 to 1. Its distribution function is simply
$F(u) = u$, and its density is 1 everywhere.

The same happens if you know the true distribution function. Put each value into its own $F$. Then $F(X)$
is uniform. To see why, take the taxi again. A wait of at most one minute has $F(x) \le 0.3935$, and this
happens with the probability 0.3935. There is nothing special about one minute. For *every* $u$, the
probability that $F(X)$ is at most $u$ is $u$ itself. (This holds if $F$ has no jumps, so if no single
value has a probability of its own.)

So there are two ways to get a position: with the ranks in a table, or with the distribution function if
it is known. We call both a position.

```python
def find_positions(table):
    """Return the rank of each value in its column, divided by the number of rows plus 1."""
    return stats.rankdata(table, axis=0) / (len(table) + 1)


print("wind: ", find_positions(wind).round(3))
print("waves:", find_positions(waves).round(3))

waiting = np.random.default_rng(1).exponential(2, size=1000)  # 1000 waiting times, mean 2
for name, numbers in (("minutes", waiting), ("positions", 1 - np.exp(-waiting / 2))):
    counts = np.histogram(numbers, bins=10, range=(0, numbers.max()))[0]
    print(f"{name:9} in ten parts of equal width:", counts)
```

```text
wind:  [0.5   0.333 0.833 0.167 0.667]
waves: [0.667 0.333 0.833 0.167 0.5  ]
minutes   in ten parts of equal width: [572 239 112  41  16  11   5   3   0   1]
positions in ten parts of equal width: [ 96 107  92 108 103  98  90 101 103 102]
```

Each of the ten numbers says how many of the 1,000 values are in this part. The waiting times crowd at
the beginning. Their positions fill all ten parts almost equally. The rest is chance.

```{figure} assets/vine_copulas_positions.svg
:alt: Three plots. Left, a staircase for the wind of the five days. It rises at 3, 5, 6, 9, and 14 m/s, and dashed lines lead from 9 m/s to the position 4/6. Middle, a histogram of 1,000 waiting times from 0 to about 17 minutes with high bars at the left and very low ones at the right. Right, a histogram of their positions from 0 to 1 with ten bars of nearly equal height around 100.

Left: from a wind in m/s to its position. Middle and right: 1,000 waiting times before and after the
change to positions.
```

### The normal distribution

One more distribution will be useful. Many quantities follow a symmetric, bell-shaped density: most
values are close to the mean, and few are far away.

How far is "far"? The *standard deviation* answers this. It is the typical distance from the mean. Square
all distances from the mean, take the average, and take the square root. For the wind, the mean is
$37/5 = 7.4$. The distances are $-1.4, -2.4, 6.6, -4.4, 1.6$, and the average of their squares is
$73.2/5 = 14.64$. So the standard deviation is $\sqrt{14.64} \approx 3.8$ m/s.

The *standard normal distribution* has the mean 0 and the standard deviation 1. Its distribution function
is written $\Phi(x)$. There is no simple formula, but every statistics program knows it: `stats.norm.cdf`
in SciPy. Its quantiles are $\Phi^{-1}$, in SciPy `stats.norm.ppf`. Three values to remember:

| $x$ | $-1.28$ | 0 | 1.28 |
| --- | --- | --- | --- |
| $\Phi(x)$ | 0.1 | 0.5 | 0.9 |

The curve is symmetric, so $\Phi(-x) = 1 - \Phi(x)$.

### Exercises

1. Find the positions of the four values 7, 3, 12, 3.
2. A taxi comes after $x$ minutes with $F(x) = 1 - e^{-x/2}$. Which waiting time is the quantile for 0.9?
3. On some day, the position of the wind is 0.25. What does this tell you, and what does it not tell you?
4. In another table with 99 days, a day has the position 0.8. Which rank does it have?

### Solutions

1. The order is 3, 3, 7, 12. The two equal values share the ranks 1 and 2, so both get 1.5. The value 7
   has the rank 3, and 12 has the rank 4. Divide by $4 + 1 = 5$: the positions are $3/5$, $1.5/5 = 3/10$,
   $4/5$, and $3/10$.
2. We need $1 - e^{-x/2} = 0.9$, so $e^{-x/2} = 0.1$. Take the logarithm: $-x/2 = \ln 0.1 = -2.3026$. So
   $x = 4.605$ minutes.
3. About a quarter of the days had less wind, and about three quarters had more. You do not learn the
   wind in m/s.
4. Rank $= 0.8 \cdot 100 = 80$.

(two-variables-do-they-move-together)=

## 2. Two variables: do they move together?

**Goal.** You can say whether two variables depend on each other, and measure it with a number that does
not depend on the units. You need positions and the standard deviation from chapter 1.

### When you know something about one of them

Waves above 1 m occurred on the days 1, 3, and 5, so on $3/5$ of all days. Now look only at the days with
a wind above 5 m/s. These are the same days 1, 3, and 5. All of them had waves above 1 m, so the share is
$3/3 = 1$. Knowing about the wind changed what we expect of the waves.

The probability of an event $A$ among those cases in which $B$ happened is the *conditional probability*.
The bar is read as "given":

$$
P(A \mid B) = \frac{P(A \text{ and } B)}{P(B)} .
$$ (vg-conditional)

Here, $A$ is "waves above 1 m" and $B$ is "wind above 5 m/s": $\frac{3/5}{3/5} = 1$.

Multiply both sides by $P(B)$, and you get the *product rule*, which we need in chapter 7:

$$
P(A \text{ and } B) = P(B) \cdot P(A \mid B) .
$$ (vg-product-rule)

Two variables are *independent* if knowing one never changes the probabilities of the other. Then
$P(A \mid B) = P(A)$, and the product rule becomes simply $P(A \text{ and } B) = P(A) \, P(B)$. Two dice
are independent: a six on the first one does not change the second one. If two variables are not
independent, we say that there is a *dependence*, or a *relation*.

### Kendall's tau: count the pairs of days

Take two days and compare them. Day 3 had more wind than day 4, and also higher waves. The two variables
agree about the order of these days. Such a pair is *concordant*. Days 1 and 5 disagree: day 5 had more
wind (9 against 6), but lower waves (1.1 against 1.6). Such a pair is *discordant*.

*Kendall's tau* is the difference of both counts, divided by the number of all pairs:

$$
\tau = \frac{\text{concordant pairs} - \text{discordant pairs}}{\text{all pairs}} .
$$ (vg-tau)

It is 1 if all pairs agree, $-1$ if all disagree, and for independent variables it is close to 0.

Five days form ten pairs: 1–2, 1–3, 1–4, 1–5, 2–3, 2–4, 2–5, 3–4, 3–5, and 4–5. Only 1–5 is discordant.
So

$$
\tau = \frac{9 - 1}{10} = 0.8 .
$$

Tau uses only the order of the values. So it does not depend on the units. You can also calculate it from
the positions, with the same result.

```{figure} assets/vine_copulas_pairs.svg
:alt: Two plots. Left, the five days with all ten connecting lines. Nine lines rise from left to right and are blue. The line from day 1 to day 5 falls and is orange and thicker. Right, five points on a parabola at x from -2 to 2 with a flat dashed line at the height of their mean.

Left: each line is one pair of days. A rising line is a concordant pair, and the falling one is
discordant. Right: a perfect relation with the correlation 0.
```

### Correlation

You may know another number, the *correlation*. It asks a similar question with distances instead of the
order. For each day, multiply the distance of the wind from its mean by the distance of the waves from
their mean. Take the average of these products and divide it by both standard deviations. The result is
between $-1$ and 1.

For the five days, chapter 1 gave the distances of the wind and its standard deviation,
$\sqrt{14.64} = 3.826$. The mean of
the waves is $6.4/5 = 1.28$:

| Day | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Distance of the wind | $-1.4$ | $-2.4$ | 6.6 | $-4.4$ | 1.6 |
| Distance of the waves | 0.32 | $-0.38$ | 1.12 | $-0.88$ | $-0.18$ |
| Product | $-0.448$ | 0.912 | 7.392 | 3.872 | $-0.288$ |

The average of the products is $11.44/5 = 2.288$. The standard deviation of the waves is
$\sqrt{2.308/5} = 0.679$, calculated as in chapter 1. So the correlation is
$\frac{2.288}{3.826 \cdot 0.679} = 0.88$.

The correlation has two weak points. First, a single extreme value can change it, also if it is only a
typing error. Second, it measures only how well a *straight line* fits. Take $x = -2, -1, 0, 1, 2$ and
$y = x^2$. You can calculate $y$ from $x$ without any error, but the correlation is 0.

```python
def count_pairs(x, y):
    """Return the numbers of concordant and discordant pairs."""
    agree = disagree = 0
    for i in range(len(x)):
        for j in range(i):
            product = (x[i] - x[j]) * (y[i] - y[j])  # positive if both change in the same direction
            agree += product > 0
            disagree += product < 0
    return int(agree), int(disagree)


agree, disagree = count_pairs(wind, waves)
print("concordant", agree, "discordant", disagree, "tau", (agree - disagree) / 10)
print("tau from SciPy:", round(stats.kendalltau(wind, waves).statistic, 3))

typing_error = np.array([6, 5, 40, 3, 9])  # 40 instead of 14
for name, column in (("correct", wind), ("with the error", typing_error)):
    correlation = np.corrcoef(column, waves)[0, 1]
    tau = stats.kendalltau(column, waves).statistic
    print(f"{name}: correlation {correlation:.3f}, tau {tau:.3f}")
x = np.array([-2, -1, 0, 1, 2])
print("x and its square: correlation", round(np.corrcoef(x, x**2)[0, 1], 3))
```

```text
concordant 9 discordant 1 tau 0.8
tau from SciPy: 0.8
correct: correlation 0.880, tau 0.800
with the error: correlation 0.863, tau 0.800
x and its square: correlation 0.0
```

The error changed the correlation a little here, and it can change it much more in other tables. Tau did
not change: 40 is still the largest value.

Remember the last line. One number, whether tau or the correlation, can never describe a relation
completely. This is why we need copulas.

### Exercises

1. Two variables have the values (1, 2, 3, 4) and (2, 1, 4, 3) on four days. Calculate tau.
2. Somebody replaces the wind by its square. What happens to tau in our five days?
3. On 30% of all days, there is fog. On 20% of all days, the ferry is late. On 12% of all days, there is
   fog *and* the ferry is late. How likely is a delay if there is fog? Are both independent?

### Solutions

1. The six pairs of days are: 1–2 (up, down) discordant, 1–3 (up, up) concordant, 1–4 concordant, 2–3
   concordant, 2–4 concordant, 3–4 discordant. So $\tau = (4 - 2)/6 = 1/3$.
2. Nothing: it stays 0.8. All values are positive, so the squares have the same order.
3. $P(\text{late} \mid \text{fog}) = 0.12/0.30 = 0.4$. Without knowing about the fog, it is 0.2. So they
   are not independent. Independent events would happen together on $0.3 \cdot 0.2 = 6\%$ of the days.

(copulas-the-relation-alone)=

## 3. Copulas: the relation alone

**Goal.** You can separate two questions: how does each variable behave, and how do they belong together?
You need positions, densities, and quantiles from chapter 1, and independence from chapter 2.

### The idea

Write down only *which place* each day has for wind and for waves. Forget the meters and the seconds.
What is left is the relation alone. It is called the *copula* of the two variables. The scales can be
added again later, each one separately.

Let $U$ be the position of the wind, and $V$ the position of the waves. Each of them is spread evenly
between 0 and 1 (chapter 1). Everything interesting is in how they occur *together*:

$$
C(u, v) = P(U \le u \text{ and } V \le v) .
$$ (vg-copula)

In words: $C(u, v)$ is the probability that the wind is in its lowest part up to $u$, and at the same
time the waves are in their lowest part up to $v$. For example, $C(1/2, 1/2)$ is the probability that
both are in their lower half.

If you ignore one variable, by setting its limit to 1, only the other one counts. So every copula
fulfills

$$
C(u, 1) = u \quad \text{and} \quad C(1, v) = v .
$$

### Three copulas to compare with

What values can $C(1/2, 1/2)$ have? Three extreme cases help:

| Relation | $C(u, v)$ | $C(1/2, 1/2)$ |
| --- | --- | --- |
| Independent | $u \cdot v$ | 1/4 |
| Always the same order | the smaller one of $u$ and $v$ | 1/2 |
| Always the opposite order | $u + v - 1$, but at least 0 | 0 |

*Independent:* multiply the probabilities, as in chapter 2. *Same order:* the calm half of the days is
then exactly the half with low waves. *Opposite order:* the calm days are the days with high waves, so
both are never low.

The relation between most variables is somewhere between these cases.

### A copula from data

You can simply count. The [empirical copula](../probability/empirical_copula.md) is the share of the days
on which both positions are low enough. For $(1/2, 1/2)$, look at the table of positions in chapter 1.
Days 2 and 4 have both positions at most 1/2. Day 1 does not count: its waves are at 4/6. Day 5 does not
count either: its wind is at 4/6. So the result is $2/5$, more than the $1/4$ of independent variables.

```python
days = np.column_stack([wind, waves])  # one row for each day
print("both in the lower half:", empirical_copula(days, [[0.5, 0.5]]))
```

```text
both in the lower half: [0.4]
```

### A copula from a formula

With five days, counting is rough. A formula describes the relation at all points. Our first example is

$$
C(u, v) = \frac{1}{\dfrac{1}{u} + \dfrac{1}{v} - 1} .
$$ (vg-clayton-one)

It is called the *Clayton copula with the parameter 1*. Do not ask yet where it comes from. Chapter 4
explains for which relations it is suitable. We use it now because you can calculate it with fractions.
Check one property that every copula must have: $C(u, 1) = 1/(1/u + 1 - 1) = u$. And at the point in the
middle,

$$
C\!\left(\tfrac12, \tfrac12\right) = \frac{1}{2 + 2 - 1} = \frac13 .
$$

So both variables are in their lower half with the probability $1/3$. This is between independence,
$1/4$, and always the same order, $1/2$.

### The probability of a rectangle

How likely is it that *both* positions are between 1/4 and 1/2? Start with the large square up to (1/2,
1/2). Take away the part that is too far left, and the part that is too low. Their common corner was then
taken away twice, so add it back once (see the figure):

$$
C\!\left(\tfrac12, \tfrac12\right) - C\!\left(\tfrac14, \tfrac12\right) - C\!\left(\tfrac12, \tfrac14\right)
+ C\!\left(\tfrac14, \tfrac14\right) = \frac13 - \frac15 - \frac15 + \frac17 = \frac{8}{105} \approx 0.076 .
$$ (vg-rectangle)

For independent variables, it would be $1/4 \cdot 1/4 = 1/16 = 0.0625$.

### The density of a copula

Divide the two numbers: $\frac{8/105}{1/16} = \frac{128}{105} \approx 1.22$. In this square, pairs of
positions occur 1.22 times as often as for independent variables.

Make the square smaller and smaller around one point. The ratio

$$
c(u, v) = \frac{\text{probability of a small rectangle at } (u, v)}{\text{area of this rectangle}}
$$ (vg-copula-density)

approaches a number, the *density of the copula*. It is written with a small $c$. This is the same idea
as the density in chapter 1, with an area instead of a width.

The density is easy to read:

- $c = 1$: as often as for independent variables. For them, the density is 1 everywhere.
- $c = 1.5$: one and a half times as often.
- $c = 0.2$: five times less often.

For the Clayton copula with the parameter 1, there is again a formula. It contains $C$ from
{eq}`vg-clayton-one`:

$$
c(u, v) = \frac{2 \, C(u, v)^3}{(u v)^2} .
$$ (vg-clayton-one-density)

At the corners of our square, it gives

$$
c\!\left(\tfrac12, \tfrac12\right) = \frac{2 \cdot (1/3)^3}{(1/4)^2} = \frac{32}{27} \approx 1.19
\quad \text{and} \quad
c\!\left(\tfrac14, \tfrac14\right) = \frac{2 \cdot (1/7)^3}{(1/16)^2} = \frac{512}{343} \approx 1.49 .
$$

The average in the square was 1.22. That fits. The next code makes the square smaller and compares both
ways:

```python
def copula(u, v):
    """Clayton copula with the parameter 1."""
    return 1 / (1 / u + 1 / v - 1)


def density(u, v):
    """Density of the Clayton copula with the parameter 1."""
    return 2 * copula(u, v) ** 3 / (u * v) ** 2


for width in (0.2, 0.02, 0.002):
    low, high = 0.5 - width / 2, 0.5 + width / 2
    probability = copula(high, high) - 2 * copula(low, high) + copula(low, low)
    print(f"square of width {width} around (1/2, 1/2): {probability / width**2:.6f}")
print(f"formula: {density(1 / 2, 1 / 2):.6f}")
```

```text
square of width 0.2 around (1/2, 1/2): 1.174812
square of width 0.02 around (1/2, 1/2): 1.185080
square of width 0.002 around (1/2, 1/2): 1.185184
formula: 1.185185
```

```{figure} assets/vine_copulas_density.svg
:alt: Two plots of the unit square. Left, a large square up to one half in both directions. A vertical strip on its left and a horizontal strip at its bottom, both one quarter wide, are shaded in the same color, and their common corner at the lower left is darker. The remaining square between one quarter and one half is orange and labeled 8/105. Right, a map of the density of the Clayton copula with the parameter 1. It is darkest at the lower left corner, less dark at the upper right corner, and pale at the two other corners. Points mark 32/27 at the center and 512/343 at one quarter.

Left: the probability of the orange square is the large square, minus the two strips, plus their common
corner. Right: the density. It is largest where both positions are small, and smallest where one is small
and the other one is large.
```

### Back to the units: Sklar's theorem

Now add the scales again. Let $F$ and $G$ be the distribution functions of two variables $X$ and $Y$.
They turn values into positions. So the probability that both values are small enough is

$$
P(X \le x \text{ and } Y \le y) = C\big(F(x), G(y)\big) .
$$ (vg-sklar)

This is *Sklar's theorem*. It says that every relation of two variables can be written like this, with
some copula. So you can always study the scales and the relation separately {footcite:p}`czado-2022`.

*Example.* Two taxi companies both have the waiting time $F(x) = 1 - e^{-x/2}$ from chapter 1. Their
times are related by the Clayton copula with the parameter 1. How likely is it to wait at most 1 minute
for the first taxi and at most 3 minutes for the second one?

- Positions: $F(1) = 1 - e^{-0.5} = 0.3935$ and $F(3) = 1 - e^{-1.5} = 0.7769$.
- Copula: $C(0.3935, 0.7769) = \frac{1}{2.5415 + 1.2872 - 1} = 0.3535$.
- For independent taxis, it would be $0.3935 \cdot 0.7769 = 0.3057$.

**The same for densities.** Let $f$ and $g$ be the densities of $X$ and $Y$ in their units. Take a small
rectangle, $a$ wide and $b$ high, at the values $(x, y)$. In positions, it is about $f(x) \, a$ wide and
$g(y) \, b$ high, because a density is a probability per unit. So its probability is about
$c \cdot f(x) \, a \cdot g(y) \, b$. Divide by its area $a \, b$:

$$
\text{density of the data} = c\big(F(x), G(y)\big) \cdot f(x) \cdot g(y) .
$$ (vg-sklar-density)

In words: *the density of the relation times the densities of the single variables*. Remember this
sentence. It is the key to chapter 7.

### Exercises

1. Calculate $C(1/4, 1/2)$ for the Clayton copula with the parameter 1. Compare it with independent
   variables.
2. Use the same copula. How likely is it that *both* positions are above 1/2? Hint: use the idea of the
   rectangle, with $C(u, 1) = u$.
3. Calculate the density $c(1/4, 3/4)$. What does the result mean?
4. Two variables have $c(u, v) = 1$ everywhere. What do you know about them?

### Solutions

1. $C(1/4, 1/2) = 1/(4 + 2 - 1) = 1/5$. For independent variables, it is $1/8$.
2. The rectangle goes from 1/2 to 1 in both directions:
   $C(1, 1) - C(1/2, 1) - C(1, 1/2) + C(1/2, 1/2) = 1 - 1/2 - 1/2 + 1/3 = 1/3$.
3. First, $C(1/4, 3/4) = 1/(4 + 4/3 - 1) = 3/13$. Then
   $c = 2 \cdot (3/13)^3 / (3/16)^2 = \frac{54}{2197} \cdot \frac{256}{9} = \frac{1536}{2197} \approx 0.70$.
   A low first position together with a high second one occurs only 0.7 times as often as for independent
   variables.
4. They are independent. The density says nothing about each variable alone.

(families-of-copulas)=

## 4. Shapes of a relation: common extremes

**Goal.** You can choose the *shape* of a relation, not only its strength, and you know what tail
dependence is. You need the normal distribution from chapter 1, tau, correlation, and conditional
probabilities from chapter 2, and copulas from chapter 3.

### Same strength, different shape

Two pairs of variables can have the same tau and still behave differently. Wind and waves may agree most
closely in storms, and two rivers most closely in a drought. For a ferry in a storm, this difference
decides everything.

Statisticians have collected many formulas for copulas. A *family* is one formula with a number that you
can choose, the *parameter*. The parameter sets the strength, and the family sets the shape. In this
chapter, you meet two families that are as different as possible.

### The Clayton family

With the parameter $\theta$ (the Greek letter "theta"), the Clayton copula is

$$
C(u, v) = \left( u^{-\theta} + v^{-\theta} - 1 \right)^{-1/\theta} , \quad \theta > 0 .
$$ (vg-clayton)

Put in $\theta = 1$, and you get the formula of chapter 3, because $u^{-1} = 1/u$. A larger $\theta$
gives a stronger relation. Tau is simply

$$
\tau = \frac{\theta}{\theta + 2} .
$$

For $\theta = 1$, tau is $1/3$. For $\theta = 2$, it is $1/2$.

### What happens in the extreme corner

Ask about very low values: *if* one variable is in its lowest part up to $t$, how likely is the other one
there too? This is a conditional probability:

$$
P(V \le t \mid U \le t) = \frac{P(U \le t \text{ and } V \le t)}{P(U \le t)} = \frac{C(t, t)}{t} .
$$ (vg-tail)

For the Clayton copula with $\theta = 1$, $C(t, t) = \frac{1}{2/t - 1} = \frac{t}{2 - t}$. So the answer
is $\frac{1}{2 - t}$:

| $t$ | 1/2 | 1/10 | 1/100 | close to 0 |
| --- | --- | --- | --- | --- |
| Clayton, $\theta = 1$ | 0.667 | 0.526 | 0.503 | 1/2 |
| Independent | 0.5 | 0.1 | 0.01 | 0 |

Even for the most extreme low values, the chance that the other variable is also extreme stays at one
half. This is called *tail dependence*. The *lower tail* means both values very low, and the *upper tail*
means both very high. The limit for $t$ close to 0 measures the lower tail dependence. For the upper
tail, ask the same about very high values.

The Clayton copula has only lower tail dependence.

### Two normal variables that belong together

For the second family, we first need two related variables with the normal distribution. You can build
them. Take two *independent* standard normal numbers $X$ and $E$, and choose a number $\rho$ (the Greek
letter "rho") from $-1$ to 1. Then mix them:

$$
Y = \rho \, X + \sqrt{1 - \rho^2} \; E .
$$ (vg-normal-pair)

For $\rho = 0.6$, this is $Y = 0.6 \, X + 0.8 \, E$. So $Y$ takes a part from $X$, and $E$ adds something
new. Three facts about this mixture, without a proof:

- $Y$ has a normal distribution again.
- Its standard deviation is 1. For independent variables, the *squares* of the standard deviations add
  up, and here $0.6^2 + 0.8^2 = 1$. This is the reason for the square root.
- The correlation of $X$ and $Y$ is $\rho$.

*Example.* $X = 1$ and $E = -0.5$ give $Y = 0.6 - 0.4 = 0.2$.

We say: $X$ and $Y$ are *normal together*, with the correlation $\rho$. In SciPy, the object
`stats.multivariate_normal` describes such a pair, if you give it the means 0 and the correlations.

### The normal copula

Change $X$ and $Y$ into positions with $\Phi$. In the example, $\Phi(1) = 0.841$ and $\Phi(0.2) = 0.579$.
The copula of these positions is the *normal copula* with the parameter $\rho$, also called the *Gaussian
copula*. It describes positive relations, with $\rho$ above 0, and also negative ones. Its tau is
$\frac{2}{\pi} \arcsin \rho$, with the angle in radians.

The normal copula has *no* tail dependence, whatever its $\rho$ below 1. The next code checks the facts
about the mixture. Then it compares two copulas with the same $\tau = 1/2$:

```python
generator = np.random.default_rng(5)
x, e = generator.normal(size=(2, 100_000))  # independent standard normal numbers
y = 0.6 * x + 0.8 * e
print(f"standard deviation of y {y.std():.2f}, correlation {np.corrcoef(x, y)[0, 1]:.2f}")


def copula_clayton(u, v, theta):
    """Clayton copula."""
    return (u**-theta + v**-theta - 1) ** (-1 / theta)


rho = np.sin(np.pi / 4)  # the normal copula with tau = 1/2
both = stats.multivariate_normal([0, 0], [[1, rho], [rho, 1]])  # x and y are normal together
print("    t   Clayton 2   normal")
for t in (0.5, 0.1, 0.01, 0.001):
    clayton = copula_clayton(t, t, 2) / t
    normal = both.cdf(stats.norm.ppf([t, t])) / t  # both.cdf: P(X <= x and Y <= y)
    print(f"{t:5}   {clayton:.3f}       {normal:.3f}")
```

```text
standard deviation of y 1.00, correlation 0.60
    t   Clayton 2   normal
  0.5   0.756       0.750
  0.1   0.709       0.474
 0.01   0.707       0.273
0.001   0.707       0.165
```

The Clayton column settles at $2^{-1/2} \approx 0.707$. The normal column falls and never stops falling.

### Why this matters for the ferry

How likely is it that wind and waves are *both* among their highest 5%? Use the rectangle of chapter 3,
from 0.95 to 1 in both directions: $1 - 0.95 - 0.95 + C(0.95, 0.95)$. For the Clayton copula with
$\theta = 2$, $C(0.95, 0.95) = 0.9068$, so the result is 0.0068. For the normal copula, it is 0.0199, and
for independent variables 0.0025:

| Copula with $\tau = 1/2$ | Normal | Clayton | Independent |
| --- | --- | --- | --- |
| Both above 0.95 | 2.0% | 0.7% | 0.25% |

The strength is the same, but the risk is not. Neither copula has tail dependence among the *high*
values. Wind and waves do. If you describe them with a normal copula, you will call the dangerous days
rarer than they are. The next chapter shows families for this case.

### Exercises

1. Which $\theta$ has the Clayton copula with $\tau = 0.8$? Which $\rho$ has the normal copula with this
   tau?
2. For any $\theta$, {eq}`vg-tail` gives $(2 - t^\theta)^{-1/\theta}$ for the Clayton copula. For $t$ close
   to 0, $t^\theta$ disappears, and the limit is $2^{-1/\theta}$. Calculate it
   for the Clayton copula of exercise 1.
3. Calculate $C(t, t) / t$ by hand for the Clayton copula with $\theta = 2$ and $t = 1/2$. Compare it
   with the table of the code.
4. Let $\rho = -0.6$. Write down the formula for $Y$. Calculate $Y$ for $X = 1$ and $E = 0$. What does
   the sign of $\rho$ do?

### Solutions

1. Clayton: $\frac{\theta}{\theta + 2} = 0.8$, so $\theta = 0.8 \, \theta + 1.6$ and $\theta = 8$.
   Normal: $\frac{2}{\pi} \arcsin \rho = 0.8$, so $\rho = \sin(0.4 \, \pi) = 0.951$.
2. $2^{-1/8} = 0.917$.
3. $C(1/2, 1/2) = (4 + 4 - 1)^{-1/2} = 0.378$. Divide by 1/2: 0.756, as in the table.
4. $Y = -0.6 \, X + 0.8 \, E$, because $\sqrt{1 - 0.36} = 0.8$ again. So $Y = -0.6$. If $X$ is high, $Y$
   is usually low: the relation is negative.

(more-families)=

## 5. More families, and copulas turned around

**Goal.** You can find a family for common low extremes, for common high ones, for both, and for none.
You need chapter 4.

### The t copula

The *t copula* is similar to the normal one. But imagine that every day also has a random "size" that
stretches both variables at once. On days with a large size, both are then extreme together. A second
parameter $\nu$ (the Greek letter "nu"), the *degrees of freedom*, says how strong this effect is: it is
strong for a small $\nu$, and it disappears for a large one. So the t copula has tail dependence on both
sides.

### An overview

The next table shows the families of this guide. All numbers belong to $\tau = 1/2$. The columns of the
tails contain the limit from chapter 4: the chance that the second variable is extreme if the first one
is.

| Family | Parameter for $\tau = 1/2$ | Lower tail | Upper tail | In words |
| --- | --- | --- | --- | --- |
| Independence | none | 0 | 0 | no relation |
| Normal | $\rho = 0.707$ | 0 | 0 | common extremes become rarer and rarer |
| t | $\rho = 0.707$, here with $\nu = 4$ | 0.397 | 0.397 | common extremes on both sides |
| Clayton | $\theta = 2$ | 0.707 | 0 | common low extremes |
| Gumbel | $\theta = 2$ | 0 | 0.586 | common high extremes |
| Frank | $\theta = 5.74$ | 0 | 0 | even weaker in the extremes than the normal one |
| Joe | $\theta = 2.86$ | 0 | 0.725 | like Gumbel, stronger in the upper corner |

```{figure} assets/vine_copulas_families.svg
:alt: Six scatter plots of 1,000 pairs of positions, all with tau one half. Normal: a band along the diagonal that is loose at both ends. t: the same band with points in all four corners and sharp tips at both ends of the diagonal. Clayton: a sharp tip at the lower left and a wide cloud at the upper right. Gumbel: a sharp tip at the upper right. Frank: a band of even width without sharp tips. Clayton rotated by 180 degrees: a wide cloud at the lower left and a sharp tip at the upper right.

1,000 pairs of positions from six copulas with the same $\tau = 1/2$. Look at the corners: a sharp tip
means tail dependence.
```

The formulas of the three new copulas are here only for reference. You do not have to remember them. They
follow from the overview of Brechmann and Schepsmeier {footcite:p}`brechmann-2013`. ($\exp(x)$ is another
way to write $e^x$.)

| Family | $C(u, v)$ | Tau |
| --- | --- | --- |
| Gumbel, $\theta \ge 1$ | $\exp\!\left( -\left( (-\ln u)^\theta + (-\ln v)^\theta \right)^{1/\theta} \right)$ | $1 - 1/\theta$ |
| Frank, $\theta \ne 0$ | $-\frac{1}{\theta} \ln\!\left( 1 + \frac{(e^{-\theta u} - 1)(e^{-\theta v} - 1)}{e^{-\theta} - 1} \right)$ | no simple formula |
| Joe, $\theta \ge 1$ | $1 - \left( (1 - u)^\theta + (1 - v)^\theta - (1 - u)^\theta (1 - v)^\theta \right)^{1/\theta}$ | no simple formula |

### Turning a copula around

The Clayton copula has common *low* extremes. Wind and waves need common *high* ones. No new formula is
necessary. Turn the picture by half a turn: replace each position $u$ by $1 - u$. Low becomes high, and
the sharp tip moves to the other corner. This is the *rotation by 180 degrees*:

$$
c_{180}(u, v) = c(1 - u, 1 - v) .
$$ (vg-rotation)

*Example.* How often are two variables both above 0.95, if their relation is a Clayton copula with
$\theta = 2$, rotated by 180 degrees? In the picture before the turn, this is the corner with both
positions *below* 0.05. So the answer is $C(0.05, 0.05) = (400 + 400 - 1)^{-1/2} = 0.035$.

If you replace only one of the two positions, a positive relation becomes a negative one. In Axilentra,
the rotation by 90 degrees replaces the first position, and 270 degrees the second one.

Now compare the risk for all families with $\tau = 1/2$:

| Copula | Clayton, 180 degrees | Gumbel | Normal | Frank | Clayton |
| --- | --- | --- | --- | --- | --- |
| Both above 0.95 | 3.5% | 3.0% | 2.0% | 1.1% | 0.7% |

The strength is the same, but the risk differs by a factor of five.

### Exercises

1. Which parameter has the Gumbel copula with $\tau = 0.8$?
2. Strong wind and high waves usually occur together. Calm wind and low waves do not. Which families
   describe this?
3. Two variables have a negative relation: if the first one is high, the second one is low. Which of
   these copulas can describe it: Clayton, Clayton rotated by 90 degrees, normal?
4. Two variables are related by the Clayton copula with the parameter 1, rotated by 180 degrees. How
   often are both above 1/2? How often are both above 3/4? Compare the second result with independent
   variables.

### Solutions

1. $1 - 1/\theta = 0.8$, so $1/\theta = 0.2$ and $\theta = 5$.
2. Those with upper tail dependence and without a lower one: Gumbel, Joe, and Clayton rotated by 180
   degrees.
3. Clayton rotated by 90 degrees, and the normal copula with $\rho$ below 0. The Clayton copula without
   rotation describes only positive relations.
4. Turn the picture: $C(1/2, 1/2) = 1/3$ and $C(1/4, 1/4) = 1/(4 + 4 - 1) = 1/7 \approx 0.14$. For
   independent variables, the second result would be $1/16 \approx 0.06$.

(what-one-variable-says-about-the-other)=

## 6. What one variable says about the other

**Goal.** You can answer the question: "I know that the waves are at the position 0.25 today. What do I
now expect of the wind?" And you can remove the influence of the waves from the wind. You need
conditional probabilities from chapter 2, the Clayton copula from chapters 3 and 4, and slopes from the
beginning.

This chapter and the next one are the heart of the guide. Go slowly.

### Step 1: a condition with an interval

We stay with the Clayton copula with the parameter 1, so $C(u, v) = 1/(1/u + 1/v - 1)$. Let $U$ be the
position of the wind and $V$ the position of the waves.

Suppose that you know only roughly where the waves are: between 1/4 and 1/2. How likely is it that the
wind is in its lower half? This is a conditional probability (chapter 2):

$$
P\!\left( U \le \tfrac12 \;\middle|\; \tfrac14 < V \le \tfrac12 \right)
= \frac{P\!\left( U \le \frac12 \text{ and } \frac14 < V \le \frac12 \right)}{P\!\left( \frac14 < V \le \frac12 \right)} .
$$

*The number below the line* is the width of the interval, $1/2 - 1/4 = 1/4$, because positions are spread
evenly.

*The number above the line* belongs to a strip: $U$ up to 1/2, and $V$ between 1/4 and 1/2. Take
everything up to $V = 1/2$ and subtract everything up to $V = 1/4$:

$$
C\!\left( \tfrac12, \tfrac12 \right) - C\!\left( \tfrac12, \tfrac14 \right) = \frac13 - \frac15 = \frac{2}{15} .
$$

Together:

$$
\frac{2/15}{1/4} = \frac{8}{15} \approx 0.533 .
$$

### Step 2: make the interval narrow

Now you learn more about the waves: they are between 0.25 and 0.35. Or between 0.25 and 0.26. Do the same
calculation with narrower and narrower strips. For a strip of the width $w$ that starts at 0.25:

$$
\frac{C\!\left( \frac12, 0.25 + w \right) - C\!\left( \frac12, 0.25 \right)}{w} .
$$ (vg-narrow-strip)

```python
for width in (0.25, 0.1, 0.01, 0.001, 0.0001):
    strip = copula(0.5, 0.25 + width) - copula(0.5, 0.25)
    print(f"waves from 0.25 to {0.25 + width:<6}: {strip / width:.4f}")
```

```text
waves from 0.25 to 0.5   : 0.5333
waves from 0.25 to 0.35  : 0.5926
waves from 0.25 to 0.26  : 0.6349
waves from 0.25 to 0.251 : 0.6395
waves from 0.25 to 0.2501: 0.6399
```

The numbers approach 0.64. This is the answer for waves *exactly* at 0.25: the wind is in its lower half
with the probability 0.64.

Why did we need the narrow strips? The probability that the waves are at exactly 0.25000... is 0, and we
cannot divide by zero. So we come closer and closer instead.

### Step 3: recognize a slope

Look at {eq}`vg-narrow-strip` once more. "How much does $C$ rise if $v$ grows by a small $w$, divided by
$w$": this is the slope of $C$. Only $v$ moves. The other number, $u = 1/2$, stays where it is.

A slope of this kind has its own sign. $\frac{\partial C}{\partial v}$ means: hold $u$ fixed, move $v$,
and take the slope. It is called a *partial* derivative, because only one part moves.

### Step 4: the function h

We give this slope a short name. It is the most important function of this guide:

$$
h(u, v) = P(U \le u \mid V = v) = \frac{\partial C(u, v)}{\partial v} .
$$ (vg-h)

**The second number is always what you know.** The first one is the limit that you ask about.

For the Clayton copula with the parameter 1, the slope has a simple formula:

$$
h(u, v) = \frac{C(u, v)^2}{v^2} .
$$ (vg-h-one)

We do not derive it here, but you can test it at any point with narrow strips. Check it with our example:
$C(1/2, 1/4) = 1/(2 + 4 - 1) = 1/5$. So $h(1/2, 1/4) = \frac{1/25}{1/16} = \frac{16}{25} = 0.64$. This is
the number from step 2.

Now change what you know:

| Waves at | $C(1/2, v)$ | $h(1/2, v)$ | In words |
| --- | --- | --- | --- |
| 1/4 | 1/5 | 16/25 = 0.64 | low waves: the wind is probably in its lower half |
| 1/2 | 1/3 | 4/9 = 0.44 | |
| 3/4 | 3/7 | 16/49 = 0.33 | high waves: the wind is probably *not* in its lower half |

Without knowing the waves, it would be 0.5.

```{figure} assets/vine_copulas_condition.svg
:alt: Two plots. Left, 1500 pairs of positions of wind and waves with a narrow shaded strip where the waves are close to one quarter. Within the strip, 64 percent of the points are left of the vertical line where the wind is at one half. Right, three curves of h against u from 0 to 1. The curve for waves at one quarter is the highest, at one half it passes through 0.64. The curve for one half passes through 0.44, and the curve for three quarters through 0.33.

Left: among the days in the narrow strip, 64% are left of the line. Right: the same question for every
$u$, and for three positions of the waves.
```

The right side shows something useful. Hold $v$ fixed and move $u$ from 0 to 1: then $h$ rises from 0
to 1. So $h(u, v)$ is a distribution function, as in chapter 1. It is the distribution function of the
wind *on the days with waves at $v$*.

### Step 5: judge a value by similar days

Two days have the same wind: its position is 1/2, exactly the middle.

- On the first day, the waves are low, at the position 1/4. Then $h = 0.64$.
- On the second day, the waves are high, at the position 3/4. Then $h = 0.33$.

What do these numbers say? On days with such *low* waves, the wind is usually weaker, and 64% of these
days have less wind. So for a day with low waves, this wind is rather strong. On days with such *high*
waves, only 33% have less wind. So for a day with high waves, the same wind is rather weak.

So $h(u, v)$ is again a position. But it compares the day only with similar days, those with the same
waves, and no longer with all days. In this sense, **$h$ removes what the waves already told us about the
wind.** What is left is the part of the wind that the waves do not explain.

Compare this with a tall child. 140 cm is a middle height among all pupils of a school. Among the pupils
of the first grade, it is very tall. The age explains a part of the height, and the position within the
same age is the rest.

**The rest has two properties that we need in chapter 7:**

1. It is spread evenly between 0 and 1. This is the fact from chapter 1: put a value into its own
   distribution function, and the result is uniform. Here, we do this within each group of days with the
   same waves.
2. It is independent of the waves. In *each* group, whatever its waves are, the rest is spread in the
   same even way. So knowing the waves does not help to predict it.

The code checks both below.

### Step 6: the other direction

You may also know the wind and ask about the waves: $P(V \le v \mid U = u)$. Then the wind is the
condition. All copulas of this guide without a rotation treat both variables in the same way:
$C(u, v) = C(v, u)$. So you can use the same function and exchange the numbers: $h(v, u)$. Again, the
second number is what you know.

### Step 7: backwards, to create related numbers

The function $h$ also helps to *make* data with a known relation. We will do this often, because then we
know the truth and can check our models.

Take two independent random numbers $v$ and $p$ between 0 and 1. Use $v$ as the position of the waves.
Use $p$ as the rest: the position of the wind among similar days. Which wind $u$ belongs to them? The one
with $h(u, v) = p$.

*By hand.* Let $v = 1/2$ and $p = 1/4$. Look for $u$ with $h(u, 1/2) = 1/4$. By {eq}`vg-h-one`, this
means $C^2 / (1/4) = 1/4$, so $C = 1/4$. And $C = \frac{1}{1/u + 2 - 1} = 1/4$ means $1/u + 1 = 4$. So
$u = 1/3$.

For a Clayton copula with any $\theta$, the slope and this way back are

$$
h(u, v) = v^{-\theta - 1} \left( u^{-\theta} + v^{-\theta} - 1 \right)^{-1 - 1/\theta} ,
$$ (vg-h-clayton)

$$
u = \left( \left( p \, v^{\theta + 1} \right)^{-\theta / (\theta + 1)} + 1 - v^{-\theta} \right)^{-1/\theta} .
$$ (vg-inverse)

You do not have to remember them. Only check the second one with $\theta = 1$:
$\left( (1/4 \cdot 1/4)^{-1/2} + 1 - 2 \right)^{-1} = (4 - 1)^{-1} = 1/3$.

```python
def h_clayton(u, v, theta):
    """Probability of a position up to u in a Clayton copula, if the other position is v."""
    return v ** (-theta - 1) * (u**-theta + v**-theta - 1) ** (-1 - 1 / theta)


def inverse_h_clayton(p, v, theta):
    """Return the u with h_clayton(u, v, theta) = p."""
    return ((p * v ** (theta + 1)) ** (-theta / (theta + 1)) + 1 - v**-theta) ** (-1 / theta)


print("h(1/2, 1/4):", round(h_clayton(1 / 2, 1 / 4, 1), 4))
print("u for p = 1/4 and v = 1/2:", round(inverse_h_clayton(1 / 4, 1 / 2, 1), 4))

v, p = np.random.default_rng(4).random((2, 1000))  # two independent columns
u = inverse_h_clayton(p, v, 1)
rest = h_clayton(u, v, 1)
print("tau of wind and waves:", round(stats.kendalltau(u, v).statistic, 2), "(formula: 0.33)")
print("tau of the rest and waves:", round(stats.kendalltau(rest, v).statistic, 3))
print("rest in ten equal parts:", np.histogram(rest, bins=10, range=(0, 1))[0])
```

```text
h(1/2, 1/4): 0.64
u for p = 1/4 and v = 1/2: 0.3333
tau of wind and waves: 0.32 (formula: 0.33)
tau of the rest and waves: -0.003
rest in ten equal parts: [110  93  98  99 107 105  91  95 104  98]
```

We made related numbers from independent ones. Then $h$ removed the relation again: tau fell from about
one third to about zero, and the rest fills all ten parts almost equally.

```{figure} assets/vine_copulas_rest.svg
:alt: Two scatter plots of 1,000 days with the position of the waves on the vertical axis. Left, the position of the wind on the horizontal axis: the points form a cloud with a sharp tip at the lower left. Two days with the wind at one half are marked, one with waves at one quarter and one with waves at three quarters. Right, the position of the wind among similar days, calculated with h: the points fill the square evenly. The two marked days have moved to 0.64 and 0.33.

Left: wind and waves are related. Right: after the influence of the waves is removed, nothing is left to
see. The two marked days are those of step 5. They move to the right or to the left, because their wind
is judged by similar days.
```

### Step 8: the function h for other copulas

Every family has its own function $h$. We need two more, and the rotation.

**Normal copula.** Here, you can find $h$ yourself. Remember the mixture {eq}`vg-normal-pair`. Let $X$
belong to the waves and $Y$ to the wind. You know the waves, so $X$ is a fixed number $x = \Phi^{-1}(v)$.
Only $E$ is still open:

$$
Y = \rho \, x + \sqrt{1 - \rho^2} \; E .
$$

The question "is the wind at most at $u$?" means "is $Y$ at most $y$?", with $y = \Phi^{-1}(u)$. Solve
this for $E$: it is true if $E$ is at most $\frac{y - \rho x}{\sqrt{1 - \rho^2}}$. And $E$ is a standard
normal number, so the probability is $\Phi$ of this limit:

$$
h(u, v) = \Phi\!\left( \frac{\Phi^{-1}(u) - \rho \, \Phi^{-1}(v)}{\sqrt{1 - \rho^2}} \right) .
$$ (vg-h-normal)

*Example.* Let $\rho = 0.6$, and let the waves be at 0.25. How likely is a wind in the lower half?
$\Phi^{-1}(0.25) = -0.6745$ and $\Phi^{-1}(0.5) = 0$. So the limit is
$\frac{0 + 0.6 \cdot 0.6745}{0.8} = 0.506$, and $\Phi(0.506) = 0.69$. The code below checks this by
counting days in a narrow strip.

**Frank copula.** We need it only once, in the last chapter, so here is just the formula:

$$
h(u, v) = \frac{a}{a + b \, e^{-\theta (u - v)}} , \quad a = 1 - e^{-\theta u} , \quad b = 1 - e^{-\theta (1 - u)} .
$$ (vg-h-frank)

**A copula rotated by 180 degrees.** If $U$ and $V$ have the rotated copula, then $1 - U$ and $1 - V$
have the copula without rotation. So translate the question, one step at a time:

$$
\begin{aligned}
P(U \le u \mid V = v) &= P(1 - U \ge 1 - u \mid 1 - V = 1 - v) \\
&= 1 - P(1 - U \le 1 - u \mid 1 - V = 1 - v) \\
&= 1 - h(1 - u, 1 - v) .
\end{aligned}
$$ (vg-h-rotated)

In the first line, "at most" becomes "at least", because $1 - U$ is small if $U$ is large. The second
line says: "at least" is the opposite of "at most".

*Example.* Take the Clayton copula with the parameter 1, rotated by 180 degrees. The waves are at 3/4.
How likely is it that the wind is at most at 3/4? It is $1 - h(1/4, 1/4)$. With $C(1/4, 1/4) = 1/7$, we
get $h(1/4, 1/4) = \frac{1/49}{1/16} = \frac{16}{49}$. So the answer is $\frac{33}{49} = 0.673$.

```python
def h_normal(u, v, rho):
    """Probability of a position up to u in a normal copula, if the other position is v."""
    return stats.norm.cdf((stats.norm.ppf(u) - rho * stats.norm.ppf(v)) / np.sqrt(1 - rho**2))


def h_frank(u, v, theta):
    """The same for the Frank copula."""
    a, b = 1 - np.exp(-theta * u), 1 - np.exp(-theta * (1 - u))
    return a / (a + b * np.exp(-theta * (u - v)))


x, e = np.random.default_rng(6).normal(size=(2, 1_000_000))
wind_numbers = 0.6 * x + 0.8 * e  # normal together with x, correlation 0.6
strip = np.abs(stats.norm.cdf(x) - 0.25) < 0.01  # days with the waves close to 0.25
print("normal, formula:", h_normal(0.5, 0.25, 0.6).round(2))
print("normal, counted:", np.mean(wind_numbers[strip] <= 0).round(2))
print("rotated Clayton:", round(1 - h_clayton(1 - 3 / 4, 1 - 3 / 4, 1), 3))
```

```text
normal, formula: 0.69
normal, counted: 0.69
rotated Clayton: 0.673
```

### Exercises

All copulas are Clayton copulas with the parameter 1, unless the exercise says something else.

1. Calculate $h(1/4, 1/2)$. Write the question that it answers as a sentence about wind and waves.
2. Calculate $h(1/2, 1/2)$ and $h(1/2, 1/4)$ again without looking at the table. Which day has more wind
   "for its waves"?
3. Two variables are independent, so $C(u, v) = u v$. What is $h(u, v)$? Use the idea of the narrow
   strip.
4. The relation is a normal copula with $\rho = 0.6$. The waves are at the position 0.9. How likely is it
   that the wind is in its lower half? Use $\Phi^{-1}(0.9) = 1.2816$, $\Phi^{-1}(0.5) = 0$, and
   $\Phi(-0.961) = 0.168$.
5. The Clayton copula with the parameter 1 is rotated by 180 degrees. The waves are at 3/4. How likely is
   a wind in the lower half?

### Solutions

1. $C(1/4, 1/2) = 1/(4 + 2 - 1) = 1/5$. So $h(1/4, 1/2) = \frac{1/25}{1/4} = \frac{4}{25} = 0.16$. The
   question: "The waves are exactly in the middle. How likely is it that the wind is in its lowest
   quarter?"
2. $h(1/2, 1/2) = \frac{1/9}{1/4} = \frac49 \approx 0.44$ and $h(1/2, 1/4) = 0.64$. The second day, with
   the waves at 1/4, has more wind for its waves.
3. The strip has the probability $u (v + w) - u v = u w$. Divide by $w$: the result is $u$. So
   $h(u, v) = u$. Knowing $v$ changes nothing, as it must be for independent variables.
4. $h(0.5, 0.9) = \Phi\!\left( \frac{0 - 0.6 \cdot 1.2816}{\sqrt{1 - 0.36}} \right) = \Phi\!\left( \frac{-0.769}{0.8} \right) = \Phi(-0.961) = 0.168$.
5. $1 - h(1 - 1/2, 1 - 3/4) = 1 - h(1/2, 1/4) = 1 - 0.64 = 0.36$.

(three-variables-from-pairs)=

## 7. Three variables from pairs

**Goal.** You can build the density of three variables from three copulas of two variables. You need the
product rule from chapter 2, the density of a copula and Sklar's theorem from chapter 3, and the function
$h$ from chapter 6.

We add the delay of the ferry. From now on, the variables have numbers: 0 is the wind, 1 is the waves,
and 2 is the delay. Their positions are $u_0$, $u_1$, and $u_2$.

### Step 1: the plan in words

Wind and delay are related. But perhaps only because both depend on the waves: wind makes waves, and
waves make the ferry slow. Or perhaps the wind slows down the ferry even beyond that, for example in the
harbor. To find out, proceed in three parts:

1. Describe how the wind and the waves are related. This is a copula of two variables.
2. Describe how the delay and the waves are related. This is another copula of two variables.
3. Remove the influence of the waves from the wind, and also from the delay. Are the two rests still
   related? This is a third copula of two variables.

The result has three pairs and no formula for three variables at once. This is the whole idea of a vine
copula.

### Step 2: the product rule, twice

Start with simple probabilities. Of 100 days, 40 have high waves. On 30 of these 40 days, the wind is
also strong. On 24 of these 30 days, the ferry is also late. How often does everything happen together?
Of course on 24 of 100 days. You can get this step by step:

$$
\frac{40}{100} \cdot \frac{30}{40} \cdot \frac{24}{30} = \frac{24}{100} .
$$

In words: the waves, then the wind *given* the waves, then the delay *given* both. This is the product
rule of chapter 2, used twice. It works for any order, and also for densities:

$$
\text{density of all three} = (\text{waves}) \cdot (\text{wind and delay, given the waves}) .
$$ (vg-plan)

What is a density of three variables? The same as for two in chapter 3, with a small box instead of a
small rectangle: the probability of the box, divided by its volume. A density of 2 means again: twice as
often as for independent variables.

We need the two factors on the right.

### Step 3: the first factor

The position of the waves is spread evenly, so its density is 1 (chapter 1). The first factor is 1. One
thing less.

### Step 4: look only at similar days

For the second factor, hold the waves fixed at some position $u_1$. Keep only the days with these waves.
Call them the *similar days*. Among them, there are only two variables left: the wind and the delay. And
for two variables, we know from chapter 3 what to do:

> density = the density of the relation times the densities of the single variables.

So we need three things, *for the similar days*:

**The wind alone.** In chapter 6, you found its distribution function among the similar days: it is
$h(u_0, u_1)$. But now we need its *density*. Chapter 1 says how to get it: **the density is the slope of
the distribution function.** So hold the waves $u_1$ fixed, move the wind $u_0$ a little, and look how
much $h$ rises.

*Try it.* Take the Clayton copula with the parameter 1, the wind at 1/2, and the waves at 1/4. We know
$h(0.5, 0.25) = 0.64$. One small step further, $h(0.501, 0.25) = 0.641023$. So the slope is

$$
\frac{0.641023 - 0.640000}{0.001} = 1.023 .
$$

Now calculate the density of the copula at the same point with {eq}`vg-clayton-one-density`. With
$C(1/2, 1/4) = 1/5$, it is

$$
c_{01}\!\left( \tfrac12, \tfrac14 \right) = \frac{2 \cdot (1/5)^3}{(1/8)^2} = \frac{128}{125} = 1.024 .
$$

Both numbers are the same, up to the size of the step. This is always so. **The density of the wind among
the similar days is $c_{01}(u_0, u_1)$.**

*Why?* Remember the small rectangle of chapter 3. Its probability, divided by its width and by its
height, is $c_{01}$. Do the two divisions one after the other:

1. Divide by the height first. The height is the probability that the waves are in this narrow strip. So
   you get the probability of the wind interval, *given* these waves. This is a small rise of $h$.
2. Then divide by the width, which is the small step of the wind. Now you have the slope of $h$.

**The delay alone.** The same for the delay: its distribution function among the similar days is
$h(u_2, u_1)$, and its density is $c_{12}(u_1, u_2)$.

**The relation of wind and delay** among the similar days. This is a copula, too. We call its density
$c_{02|1}$: the variables 0 and 2, *given* the variable 1. Like every copula, it needs positions. But
which ones? Positions *among the similar days*. And these are the numbers $h(u_0, u_1)$ and
$h(u_2, u_1)$.

One more decision is hidden here. Other waves mean other similar days, and the relation of wind and delay
could be different among them. We use the *same* copula $c_{02|1}$ for all waves. This makes the model
simple. Chapter 9 asks when it is allowed.

### Step 5: put everything together

$$
c(u_0, u_1, u_2) =
\underbrace{c_{01}(u_0, u_1)}_{\text{wind and waves}} \cdot
\underbrace{c_{12}(u_1, u_2)}_{\text{waves and delay}} \cdot
\underbrace{c_{02|1}\big( h(u_0, u_1) , \, h(u_2, u_1) \big)}_{\text{the two rests}} .
$$ (vg-three)

This formula is a *pair-copula construction*. Read it from left to right: two pairs with the original
positions, and one pair with the rests. Bedford, Cooke, and Joe had this idea. Aas and others made it
popular as a practical method {footcite:p}`aas-2009`.

*Attention:* in both functions $h$, the waves are the second number, because they are what we know.

```{figure} assets/vine_copulas_blocks.svg
:alt: A diagram with two rows. At the top, three boxes named 0 wind, 1 waves, and 2 delay, connected by two lines labeled c01 and c12. At the bottom, two boxes named wind without the waves, h of u0 and u1, and delay without the waves, h of u2 and u1. They are connected by a line labeled c02 given 1. Arrows lead from the two upper lines to the two lower boxes.

Three pairs make one model. The function $h$ leads from the first row to the second one.
```

### Step 6: a complete calculation by hand

All three copulas are Clayton copulas with the parameter 1. The day is exactly in the middle:
$u_0 = u_1 = u_2 = 1/2$.

1. Wind and waves: $c_{01}(1/2, 1/2) = 32/27$, from chapter 3.
2. Waves and delay: $c_{12}(1/2, 1/2) = 32/27$.
3. The rest of the wind: $h(1/2, 1/2) = 4/9$, from chapter 6.
4. The rest of the delay: $h(1/2, 1/2) = 4/9$.
5. The relation of the rests: $c(4/9, 4/9)$. First, $C(4/9, 4/9) = \frac{1}{9/4 + 9/4 - 1} = \frac27$.
   Then
   $c = \frac{2 \cdot (2/7)^3}{(16/81)^2} = \frac{16}{343} \cdot \frac{6561}{256} = \frac{6561}{5488} \approx 1.196$.
6. Multiply: $\frac{32}{27} \cdot \frac{32}{27} \cdot \frac{6561}{5488} = \frac{576}{343} \approx 1.679$.

Such a day in the middle occurs 1.68 times as often as for three independent variables.

```python
def density_clayton(u, v, theta):
    """Density of the Clayton copula."""
    total = u**-theta + v**-theta - 1
    return (1 + theta) * (u * v) ** (-1 - theta) * total ** (-2 - 1 / theta)


def density_of_three(u0, u1, u2):
    """Density of three variables. All three pairs are Clayton copulas with the parameter 1."""
    wind_rest, delay_rest = h_clayton(u0, u1, 1), h_clayton(u2, u1, 1)
    factors = (
        density_clayton(u0, u1, 1),
        density_clayton(u1, u2, 1),
        density_clayton(wind_rest, delay_rest, 1),
    )
    print("rests:", round(wind_rest, 4), round(delay_rest, 4), "factors:", np.round(factors, 4))
    return np.prod(factors)


print("density:", round(density_of_three(1 / 2, 1 / 2, 1 / 2), 4), "by hand:", round(576 / 343, 4))
```

```text
rests: 0.4444 0.4444 factors: [1.1852 1.1852 1.1955]
density: 1.6793 by hand: 1.6793
```

### Step 7: when the third pair disappears

Suppose that the wind slows down the ferry *only* through the waves. Then the rests have nothing in
common. The third copula is the independence copula, and its density is 1. The formula becomes shorter:

$$
c(u_0, u_1, u_2) = c_{01}(u_0, u_1) \cdot c_{12}(u_1, u_2) .
$$

We say: wind and delay are *conditionally independent*, given the waves. In our example, the density
would be $(32/27)^2 = 1.405$ instead of 1.679.

Conditionally independent does not mean independent. If you do not know the waves, the wind still tells
you something about the delay. But if you already know the waves, the wind adds nothing.

Let us see this in data. We create 1,000 days in which the wind and the delay both depend on the waves,
and on nothing else in common:

```python
generator = np.random.default_rng(6)
wave_position = generator.random(1000)
wind_position = inverse_h_clayton(generator.random(1000), wave_position, 2)
delay_position = inverse_h_clayton(generator.random(1000), wave_position, 2)
tau = stats.kendalltau(wind_position, delay_position).statistic
print("tau of wind and delay:", round(tau, 2))
wind_rest = h_clayton(wind_position, wave_position, 2)
delay_rest = h_clayton(delay_position, wave_position, 2)
print("tau of their rests:", round(stats.kendalltau(wind_rest, delay_rest).statistic, 2))
```

```text
tau of wind and delay: 0.35
tau of their rests: -0.02
```

```{figure} assets/vine_copulas_removed.svg
:alt: Two scatter plots of the same 1,000 days. Left, the position of the delay against the position of the wind: the points crowd along the diagonal, most closely at the lower left. Right, the delay without the waves against the wind without the waves: the points fill the square evenly.

Wind and delay before and after the influence of the waves is removed.
```

### Step 8: the normal copula as a check

There is one case that you can check in another way. In chapter 4, we built a second normal variable from
the first one and something new. You can go on like this: build a third one from the first two and a new
independent number. Then all three are *normal together*. If they are also *standard* normal, their three
correlations $\rho_{01}$, $\rho_{12}$, and $\rho_{02}$ describe them completely. Change them to
positions, and you get the *normal copula of three variables*. It can be written as {eq}`vg-three` with
three normal copulas. The third one has the parameter

$$
\rho_{02|1} = \frac{\rho_{02} - \rho_{01} \, \rho_{12}}{\sqrt{(1 - \rho_{01}^2)(1 - \rho_{12}^2)}} .
$$ (vg-partial)

This number is called the *partial correlation*. Look at its upper part: from the correlation of wind and
delay, it takes away what comes through the waves.

*Example.* Let $\rho_{01} = 0.6$ and $\rho_{12} = 0.5$. If $\rho_{02} = 0.3$, the upper part is
$0.3 - 0.6 \cdot 0.5 = 0$. So the whole correlation of 0.3 comes through the waves, and the rests are
independent.

A vine copula can do more than this. You can choose another family for each of its three pairs.

### Exercises

1. Use three Clayton copulas with the parameter 1. Calculate the density for $u_0 = 1/4$, $u_1 = 1/2$,
   and $u_2 = 3/4$. Proceed in the same six steps. Use decimal numbers from step 5 on.
2. Calculate the partial correlation for $\rho_{01} = 0.6$, $\rho_{12} = 0.5$, and $\rho_{02} = 0.7$.
   What does its sign mean?
3. In the formula {eq}`vg-three`, the waves are in the middle. Write the formula with the wind in the
   middle.
4. Ice cream sales and sunburns are strongly related. What do you expect after you remove the influence
   of the sunshine? Which copula would describe the rests?

### Solutions

1. Step by step:
   1. $C(1/4, 1/2) = 1/5$, so $c_{01} = \frac{2 \cdot (1/5)^3}{(1/8)^2} = \frac{128}{125} = 1.024$.
   2. $C(1/2, 3/4) = \frac{1}{2 + 4/3 - 1} = \frac37$, so
      $c_{12} = \frac{2 \cdot (3/7)^3}{(3/8)^2} = \frac{384}{343} = 1.1195$.
   3. The rest of the wind: $h(1/4, 1/2) = \frac{(1/5)^2}{(1/2)^2} = \frac{4}{25} = 0.16$.
   4. The rest of the delay: $h(3/4, 1/2) = \frac{(3/7)^2}{(1/2)^2} = \frac{36}{49} = 0.7347$.
   5. $C(0.16, 0.7347) = \frac{1}{6.25 + 1.3611 - 1} = 0.15126$, so
      $c = \frac{2 \cdot 0.15126^3}{(0.16 \cdot 0.7347)^2} = 0.5009$.
   6. The product: $1.024 \cdot 1.1195 \cdot 0.5009 = 0.574$.

   This day has little wind and a long delay. Such days occur about half as often as for independent
   variables.
2. $\rho_{02|1} = \frac{0.7 - 0.3}{\sqrt{0.64 \cdot 0.75}} = \frac{0.4}{0.6928} = 0.577$. It is positive:
   on days with the same waves, more wind still means more delay.
3. $c(u_0, u_1, u_2) = c_{01}(u_0, u_1) \cdot c_{02}(u_0, u_2) \cdot c_{12|0}\big( h(u_1, u_0), h(u_2, u_0) \big)$.
   Now the wind is what we know, so it is the second number in both functions $h$.
4. Probably no relation is left, because both come from the sunshine. Then the independence copula
   describes the rests. (If people with an ice cream stay in the sun longer, something would be left.)

(more-variables-trees)=

## 8. More variables: trees

**Goal.** You can write down all pairs of a larger model and understand the argument `order`. You need
the function $h$ from chapter 6 and the formula for three variables from chapter 7.

### A drawing instead of a long formula

The ferry company also counts the complaints of each day. Now there are four variables: 0 wind, 1 waves,
2 delay, and 3 complaints. The formula becomes long. A drawing is easier.

Draw a point for each variable. Draw a line between two points if you describe their relation by a
copula. Such a drawing of points and lines is called a *graph*. The points are *nodes*, and the lines are
*edges*. If you can get from each node to each other one, and there is only one way to do it, the graph
is a *tree*.

Put the variables in a row, and connect each one with the next: wind – waves – delay – complaints. This
is the simplest tree, a *chain*. It has three edges, so it describes three pairs: (0, 1), (1, 2), and (2,
3).

### The next trees

A model needs more than one tree. The rule for the next one is: **the edges of a tree are the nodes of
the next tree.** You may connect two of them only if, in the tree before, these two edges *met in a
common node* (Czado and Nagler, page 10 {footcite:p}`czado-2022`).

*Tree 1:* three edges, 01, 12, and 23.

*Tree 2:* these three are now the nodes. In tree 1, the edges 01 and 12 met in the node 1, the waves. So
we connect them, and the new edge describes the pair of the two *other* variables, 0 and 2, given the
common one: $02|1$. This is the third pair of chapter 7. In the same way, 12 and 23 met in the node 2,
the delay, which gives $13|2$. But 01 and 23 did not meet, so we must not connect them.

*Tree 3:* the nodes are $02|1$ and $13|2$. In tree 2, both edges met in the node 12. So we may connect
them. They have the variables 1 and 2 in common, and the other two are 0 and 3. The edge is $03|12$: wind
and complaints, without the influence of the waves and the delay.

```{figure} assets/vine_copulas_trees.svg
:alt: Three trees of a chain with four variables. Tree 1 has the nodes 0 wind, 1 waves, 2 delay, and 3 complaints in a row, with edges labeled 01, 12, and 23. Tree 2 has the nodes 01, 12, and 23 with edges labeled 02 given 1 and 13 given 2. Tree 3 has the nodes 02 given 1 and 13 given 2 and one edge labeled 03 given 1 and 2.

The three trees of a chain with four variables. Each edge is one copula of two variables.
```

Each tree removes the influence of one more variable. Together, there are $3 + 2 + 1 = 6$ pairs. This is
every possible pair of four variables, each exactly once. In general, $d$ variables have
$\frac{d (d - 1)}{2}$ pairs.

A model of this kind is called a *vine copula*, because the trees hang on each other like the branches of
a vine. If all trees are chains, it is a *D-vine*. In Axilentra, it is `structure="chain"`. Chapter 12
introduces another shape.

### The new step: removing two influences

For tree 3, we need the position of the wind without the waves *and* without the delay. We write it as
$F(u_0 \mid u_1, u_2)$. Read it as: "the position of the wind among the days with the same waves *and*
the same delay".

Start with an example. The wind is at 1/4, the waves at 1/2, and the delay at 3/4. Use Clayton copulas
with the parameter 1.

**First influence, the waves.** This is chapter 6. Compare the day with all days that have the same
waves:

- The wind: $h(u_0, u_1) = h(1/4, 1/2) = 4/25 = 0.16$. Only 16% of these days have less wind.
- The delay: $h(u_2, u_1) = h(3/4, 1/2) = 36/49 = 0.735$. 73% of these days have a shorter delay.

Now there are two rests, and the waves are out of the game.

**Second influence, the delay.** Look at both rests. The delay was rather long for these waves. In this
group, a long delay usually comes with more wind. But our wind was low. So among the days that also have
such a *delay*, this wind must be even more unusual than 16%. How unusual? The two rests are related by
the copula $c_{02|1}$. So take the function $h$ of *this* copula. The first number is what we judge, and
the second one is what we know:

$$
F(u_0 \mid u_1, u_2) = h_{02|1}\big( F(u_0 \mid u_1) , \, F(u_2 \mid u_1) \big) .
$$ (vg-two-conditions)

Here, $F(u_0 \mid u_1)$ is the rest of the wind, 0.16, and $F(u_2 \mid u_1)$ is the rest of the delay,
0.735. By {eq}`vg-h-one`:

$$
C(0.16, 0.7347) = \frac{1}{6.25 + 1.3611 - 1} = 0.15126 ,
\qquad
h(0.16, 0.7347) = \frac{0.15126^2}{0.7347^2} = 0.0424 .
$$

Only 4% of the days with such waves *and* such a delay have less wind.

So removing two influences is the same step, done twice. The second time, you put rests into $h$ instead
of positions. This is a special case of the equation (6) of Aas and others {footcite:p}`aas-2009`.

### Every edge has two rests

An edge connects two variables, and you can ask in both directions. Take the edge 12 between waves and
delay:

- $h(u_1, u_2)$: the waves, judged by days with the same *delay*.
- $h(u_2, u_1)$: the delay, judged by days with the same *waves*.

These are two different numbers, and a chain needs both. The first one goes to the edge $13|2$, where the
delay is known. The second one goes to $02|1$, where the waves are known. The rule for finding the right
one: **look at the condition of the next edge. It must be the second number in $h$.**

### A complete calculation by hand

Now all four variables: wind 1/4, waves 1/2, delay 3/4, complaints 1/2. All six copulas are Clayton
copulas with the parameter 1. For each edge, we calculate $C$, then the density $c = 2 C^3 / (u v)^2$,
and then the rests.

*Tree 1:*

| Edge | Positions | $C$ | Density $c$ | Rests for tree 2 |
| --- | --- | --- | --- | --- |
| 01 | 1/4, 1/2 | 1/5 | 1.0240 | $h(u_0, u_1) = 4/25 = 0.1600$ |
| 12 | 1/2, 3/4 | 3/7 | 1.1195 | $h(u_2, u_1) = 36/49 = 0.7347$ and $h(u_1, u_2) = 16/49 = 0.3265$ |
| 23 | 3/4, 1/2 | 3/7 | 1.1195 | $h(u_3, u_2) = 16/49 = 0.3265$ |

The two ends of a chain have only one neighbor. So the edges 01 and 23 could also give a second rest, but
nobody needs it.

*Tree 2:* each edge takes the two rests with the same condition.

| Edge | Rests that go in | $C$ | Density $c$ | Rest for tree 3 |
| --- | --- | --- | --- | --- |
| $02 \vert 1$ | wind 0.1600, delay 0.7347 | 0.15126 | 0.5009 | wind: $h(0.1600, 0.7347) = 0.0424$ |
| $13 \vert 2$ | waves 0.3265, complaints 0.3265 | 0.19512 | 1.3069 | complaints: $h(0.3265, 0.3265) = 0.3571$ |

In the last line, both rests happen to be equal. The order still matters: the complaints come first in $h$,
and the waves, whose influence we remove, come second.

*Tree 3:* one edge is left, $03|12$, with the rests 0.0424 and 0.3571. First,
$C = \frac{1}{1/0.0424 + 1/0.3571 - 1} = 0.03938$. Then

$$
c = \frac{2 \cdot 0.03938^3}{(0.0424 \cdot 0.3571)^2} = 0.533 .
$$

The density of the day is the product of all six densities:

$$
1.0240 \cdot 1.1195 \cdot 1.1195 \cdot 0.5009 \cdot 1.3069 \cdot 0.533 = 0.448 .
$$

Such a day occurs less than half as often as for independent variables. Density, $h$, density, $h$,
density: nothing else is needed, also not for 20 variables.

(If you calculate with the rounded numbers of the tables, your last digit may differ.)

```python
def chain_density(positions, theta):
    """Density of a chain in which all pairs are Clayton copulas with the same parameter."""
    left, right = positions[:-1], positions[1:]  # the two ends of each edge
    density, tree = 1.0, 1
    while len(left):
        factors = density_clayton(left, right, theta)
        print(f"tree {tree}: left {left.round(4)}, right {right.round(4)}, c {factors.round(4)}")
        density *= np.prod(factors)
        # Each edge gives the rest of its left end and the rest of its right end.
        # An edge of the next tree needs the left rest of one edge and the right rest of the next.
        left_rest, right_rest = h_clayton(left, right, theta), h_clayton(right, left, theta)
        left, right, tree = left_rest[:-1], right_rest[1:], tree + 1
    return density


print("density:", round(chain_density(np.array([1 / 4, 1 / 2, 3 / 4, 1 / 2]), 1), 4))
```

```text
tree 1: left [0.25 0.5  0.75], right [0.5  0.75 0.5 ], c [1.024  1.1195 1.1195]
tree 2: left [0.16   0.3265], right [0.7347 0.3265], c [0.5009 1.3069]
tree 3: left [0.0424], right [0.3571], c [0.5332]
density: 0.448
```

### The argument `order`

Which variables should be neighbors? You decide this with `order`. It lists the columns of your table in
the order of the chain. Columns are counted from 0.

For `order=[2, 0, 3, 1]`, the chain is 2 – 0 – 3 – 1. The pairs are:

- Tree 1, neighbors: (2, 0), (0, 3), (3, 1).
- Tree 2, one variable between them: (2, 3) given 0, and (0, 1) given 3.
- Tree 3, two variables between them: (2, 1) given 0 and 3.

So *given* are always the variables between the two ends.

A chain that is read backwards is the same chain. So $d$ variables have
$\frac{1 \cdot 2 \cdot 3 \cdots d}{2}$ different chains: 3 for three variables, 12 for four, and 60 for
five. For ten variables, there are already 1,814,400.

Does the order matter? If all copulas could have any shape, no. But we choose them from a few families,
and we make one more simplification in chapter 9. So different orders give slightly different models.
Chapter 11 shows how to choose.

### Exercises

1. Write down all pairs of a chain with `order=[1, 2, 0, 3]`.
2. How many pairs and how many different chains are there for five variables?
3. Why does `order=[3, 0, 2, 1]` describe the same chain as exercise 1?
4. Use Clayton copulas with the parameter 1. Calculate $F(u_0 \mid u_1, u_2)$ for the positions
   $u_0 = 1/2$, $u_1 = 1/4$, $u_2 = 1/2$. First remove the waves from the wind and from the delay. Then
   remove the delay.
5. For five variables in a chain, tree 2 has the edges $02|1$, $13|2$, and $24|3$. May you connect $02|1$
   and $24|3$ in tree 3?

### Solutions

1. Tree 1: (1, 2), (2, 0), (0, 3). Tree 2: (1, 0) given 2, and (2, 3) given 0. Tree 3: (1, 3) given 2
   and 0.
2. $5 \cdot 4 / 2 = 10$ pairs and $120 / 2 = 60$ chains.
3. It is the same row, read from the other end. All neighbors are the same.
4. The waves are removed with $h(u_0, u_1) = h(1/2, 1/4) = \frac{(1/5)^2}{(1/4)^2} = \frac{16}{25}$. The
   delay has the same numbers: $h(u_2, u_1) = \frac{16}{25}$. Then we need $h(16/25, 16/25)$. First,
   $C = \frac{1}{25/16 + 25/16 - 1} = \frac{8}{17}$. Then
   $h = \left( \frac{8/17}{16/25} \right)^2 = \left( \frac{25}{34} \right)^2 = 0.541$. Among days with
   such low waves, the wind was rather strong (0.64). But the delay was also long for these waves, and
   this explains a part of it. So the wind is now close to the middle.
5. No. In tree 2, $02|1$ connects the nodes 01 and 12, and $24|3$ connects 23 and 34. They have no common
   node. It is not enough that both contain the variable 2.

(what-the-model-leaves-out)=

## 9. What the model leaves out

**Goal.** You know the one simplification that almost every vine copula makes, and you can check whether
it is acceptable for your data. You need tau from chapter 2, and chapters 7 and 8.

### The simplification

In chapter 7, step 4, we looked only at the days with the same waves. Among them, we described the
relation of wind and delay by the copula $c_{02|1}$, and we decided to use the same copula for all waves.
Is the relation really the same on calm days and in a storm?

It does not have to be. A vine copula simply *assumes* that it is. One copula $c_{02|1}$ is used for all
positions of the waves. This is the *simplifying assumption* {footcite:p}`stober-2013`.

Be careful not to confuse two things. The *rests* do depend on the waves: $h(u_0, u_1)$ contains $u_1$.
Only the *relation* of the rests is assumed to be always the same.

### An example in which it fails

On days with low waves, the crew uses the engine power to make up for strong wind, and the ferry is even
early. On days with high waves, strong wind makes everything worse. So on calm days, more wind means less
delay, and on stormy days, more wind means more delay.

What will one copula for all days say? The two effects cancel each other. The average is "no relation",
which is wrong on almost every day.

We create such rests. They have the normal distribution, and their correlation rises with the position of
the waves, from $-0.9$ to $0.9$. Then we divide the days into three parts by their waves and calculate
tau in each part:

```python
generator = np.random.default_rng(8)
wave_position = generator.random(3000)
strength = 0.9 * (2 * wave_position - 1)  # the correlation, from -0.9 to 0.9
wind_rest, noise = generator.normal(size=(2, 3000))
delay_rest = strength * wind_rest + np.sqrt(1 - strength**2) * noise

print("tau, all days:", round(stats.kendalltau(wind_rest, delay_rest).statistic, 3))
third = np.minimum((3 * wave_position).astype(int), 2)  # 0, 1, or 2
for part, name in enumerate(("low", "middle", "high")):
    days_in_part = third == part
    tau = stats.kendalltau(wind_rest[days_in_part], delay_rest[days_in_part]).statistic
    print(f"tau, {name} waves: {tau:.2f}")
```

```text
tau, all days: -0.002
tau, low waves: -0.42
tau, middle waves: -0.02
tau, high waves: 0.42
```

(The line with `strength` creates two normal variables with this correlation, as in {eq}`vg-normal-pair`.)

These rests are normal numbers, and not positions. With $\Phi$, you could turn them into positions. But
tau uses only the order, so it would not change.

```{figure} assets/vine_copulas_assumption.svg
:alt: Three scatter plots of the rest of the delay against the rest of the wind, for low, middle, and high waves. With low waves, the cloud falls from the upper left to the lower right, with tau about -0.4. With middle waves, it is round, with tau about 0. With high waves, it rises, with tau about 0.4.

The same pair in three groups of days. One copula for all of them would show the middle picture.
```

### How serious is it?

A change of the sign is an extreme example, made for this chapter. Often, the relation changes in
strength, but keeps its sign. For example, some families also exist for three variables at once. One is
the Frank copula: all its three pairs have the same Frank copula of chapter 5. Take it with the
parameter 5. Then tau of two variables is 0.10 if the third one is at 0.1, 0.29 if it is at 0.5, and 0.33
if it is at 0.9. One copula for all cases gives the average strength. It is too strong for low values of
the third variable, and a little too weak for high ones. Stöber, Joe, and Czado discuss this example, and
which copulas fulfill the assumption exactly {footcite:p}`stober-2013`. The normal copula and the t
copula are among them.

More data do not help if the assumption is wrong. The model then only becomes more certain of a wrong
average.

**The check is simple:** calculate the rests, divide the rows into two or three parts by the given
variable, and compare tau. This is exactly what the code above does. Small differences are chance. How
small? For 100 rows and two unrelated variables, *one* tau is usually between $-0.13$ and $0.13$. But you
compare *two* of them, and both have such errors. So the difference of two parts with 100 rows each is
usually up to about 0.19 by chance alone. With 1,000 rows in each part, it is only about 0.06. (For
related variables, these limits are slightly smaller.)

### Exercises

1. You divide your data into three parts by the given variable. Tau of the rests is $-0.42$, $-0.02$, and
   $0.42$. For all rows together, it is $-0.01$. What will a vine copula say about this pair? Is it
   right?
2. Somebody says: "Then I will collect ten times as many days." Does this help?
3. Tau of the rests in three parts with 100 rows each is 0.31, 0.24, and 0.35. What do you conclude?

### Solutions

1. It will find almost no relation. This is wrong: in the first part, there is a clear negative relation,
   and in the last part, a clear positive one. Only the average is close to zero.
2. No. The random error becomes smaller, but the error of the model stays.
3. The largest difference is $0.35 - 0.24 = 0.11$. This is less than 0.19, so it can be chance, and the
   sign is the same. Nothing speaks against the assumption here. But it is also not proven.

(how-good-is-a-model)=

## 10. How good is a model?

**Goal.** You can compare two models of the same data with a number. You need positions from chapter 1,
and the density of the Clayton copula from chapters 3 and 7.

So far, we chose the copulas ourselves. In practice, you have only a table, and a family and its
parameters must be found. This chapter explains how to judge them. It uses the five days from the
beginning. The next chapter lets the computer do the work.

### The likelihood

A model is good if the observed days do not surprise it. In other words, its density should be large at
the points that really occurred.

Multiply the densities of all days, and you have the *likelihood* of the model. The product of hundreds
of numbers becomes extremely large or small, so we add the logarithms instead. By the rule
$\ln(ab) = \ln a + \ln b$, this is the logarithm of the product. It is called the *log-likelihood*:

$$
\ell = \ln c_1 + \ln c_2 + \dots + \ln c_n ,
$$ (vg-likelihood)

where $c_i$ is the density of the model at the positions of the day $i$. Larger is better.

*By hand.* How well does the Clayton copula with the parameter 1 fit the five days of the beginning? Put
the positions of chapter 1 into {eq}`vg-clayton-one-density`:

| Day | 1 | 2 | 3 | 4 | 5 | Sum |
| --- | --- | --- | --- | --- | --- | --- |
| Positions | 1/2, 2/3 | 1/3, 1/3 | 5/6, 5/6 | 1/6, 1/6 | 2/3, 1/2 | |
| $c_i$ | 1.152 | 1.296 | 1.511 | 1.947 | 1.152 | |
| $\ln c_i$ | 0.141 | 0.259 | 0.413 | 0.666 | 0.141 | 1.622 |

So $\ell = 1.622$ (with more digits than in the table). Is this much? Compare it with independence. Its
density is always 1, and $\ln 1 = 0$, so its log-likelihood is 0. The Clayton copula describes these days
better.

### The best parameter

Another $\theta$ may be better still. Try many of them and take the one with the largest $\ell$. This is
the *maximum likelihood estimate*:

```python
positions = find_positions(days)
thetas = np.linspace(0.1, 20, 2000)
likelihoods = [np.log(density_clayton(*positions.T, theta)).sum() for theta in thetas]
best = int(np.argmax(likelihoods))
print("theta 1: ", round(np.log(density_clayton(*positions.T, 1)).sum(), 3))
print(f"best theta: {thetas[best]:.1f}, log-likelihood {likelihoods[best]:.3f}")
```

```text
theta 1:  1.622
best theta: 8.8, log-likelihood 5.746
```

```{figure} assets/vine_copulas_likelihood.svg
:alt: A curve of the log-likelihood of the five days against the parameter theta from 0 to 20. It starts at 0, passes through 1.62 at theta 1, rises to the highest point of 5.75 at theta 8.8, and then falls slowly. A dashed line at 0 marks independent variables.

The log-likelihood of the five days for each parameter of the Clayton copula. The best one is at the top.
```

Do not trust this result: five days are far too few. Other values of $\theta$ are almost as good.

### The price of a parameter

Now repeat this for each family, and take the one with the largest $\ell$? Not quite. The t copula has
two parameters, and the normal one has only one. With more parameters, a model can always follow the data
a little better, even if it only follows chance. So each parameter must have a price.

Two rules are common. They use the number of parameters $k$ and the number of rows $n$:

$$
\text{AIC} = 2 k - 2 \ell , \qquad \text{BIC} = k \ln n - 2 \ell .
$$ (vg-criteria)

Here, **smaller is better**. AIC takes 2 for each parameter. BIC takes $\ln n$, which is 6.2 for 500
rows. So BIC is stricter and leads to simpler models. In Axilentra, `criterion="bic"` is the default, and
you can choose `criterion="aic"`. The guide
[How to choose a model with AIC and BIC](model_selection_criteria.md) explains where these prices come
from and when you should prefer which one.

*Attention with the sign.* Both numbers are often negative. Smaller then means further below 0: $-732$ is
better than $-727$.

### How large must the difference be?

The number itself means nothing. Only the difference $\Delta$ between two models of the same data counts.
The guide on AIC and BIC turns it into a share, which says how much of our trust goes to the better one of two models:
$\frac{1}{1 + e^{-\Delta/2}}$. If both models were equally good, each would get 0.5.

| Difference $\Delta$ | 0 | 1 | 2 | 6 | 10 |
| --- | --- | --- | --- | --- | --- |
| Share of the better model | 0.50 | 0.62 | 0.73 | 0.95 | 0.99 |

From this, we take a rough scale for the whole guide:

- **Below 2: close.** The data do not decide.
- **From 2 to 6: a hint.** One model is ahead, but other data could change the order.
- **Above 6: clear.**

These limits are only a rule of thumb. Be more careful if no model is a special case of the other one,
such as two copulas of different families. Then the criteria are less reliable (Brechmann and
Schepsmeier, page 14 {footcite:p}`brechmann-2013`).

### Exercises

1. A model has the densities 2, 0.5, and 4 on three days. Calculate its log-likelihood. Use
   $\ln 2 = 0.693$.
2. A model has $\ell = 375.7$ and 3 parameters, for 500 rows. Calculate AIC and BIC. Use
   $\ln 500 = 6.215$.
3. A second model of the same data has $\ell = 377.0$ and 4 parameters. Which model does AIC prefer, and
   which one does BIC prefer? How clear are both decisions?

### Solutions

1. $\ln 2 + \ln 0.5 + \ln 4 = 0.693 - 0.693 + 1.386 = 1.386$. Or multiply first:
   $2 \cdot 0.5 \cdot 4 = 4$, and $\ln 4 = 1.386$.
2. $2 \ell = 751.4$. AIC $= 6 - 751.4 = -745.4$. BIC $= 3 \cdot 6.215 - 751.4 = -732.8$.
3. AIC $= 8 - 754 = -746.0$, which is smaller than $-745.4$, so AIC prefers the second model. But the
   difference is only 0.6: this is close. BIC $= 4 \cdot 6.215 - 754.0 = -729.1$, which is larger than
   $-732.8$, so BIC prefers the first one. The difference of 3.6 is a hint.

(fitting-a-vine-copula-to-data)=

## 11. Fitting a vine copula to data

**Goal.** You understand what `vine_copula` does, and you can read its result. You need the families from
chapters 4 and 5, the pairs and `order` from chapters 7 and 8, and BIC from chapter 10.

### The data

From now on, we use 500 days of the ferry with wind, waves, and delay. They are simulated: we make them
with the function of chapter 6, step 7. So we know the truth and can compare the model with it. At the
end, the function puts the positions back into units with quantiles, as in chapter 1. You may skip the
details of this code. Only its result matters.

```python
def simulate_ferry(n, seed):
    """Return n days with the wind in m/s, the waves in m, and the delay in minutes."""
    a, b, c = np.random.default_rng(seed).random((n, 3)).T  # three independent columns
    # Clayton copulas describe common low values. Use 1 - position to get common high ones.
    low_waves = 1 - a
    low_wind = inverse_h_clayton(b, low_waves, 2.0)
    # b is the rest of the wind. The rest of the delay is related to it: a normal copula with 0.3.
    rest = stats.norm.cdf(0.3 * stats.norm.ppf(b) + np.sqrt(1 - 0.3**2) * stats.norm.ppf(c))
    low_delay = inverse_h_clayton(rest, low_waves, 1.5)
    wind = 8 * np.sqrt(-np.log(low_wind))
    waves = np.exp(0.2 + 0.5 * stats.norm.ppf(1 - low_waves))
    delay = -20 * np.log(low_delay)
    return np.column_stack([wind, waves, delay])


ferry = simulate_ferry(500, 2026)
print("first three days (wind, waves, delay):")
print(ferry[:3].round(1))
```

```text
first three days (wind, waves, delay):
[[ 3.6  0.8  6.8]
 [ 6.3  1.   4.4]
 [13.3  2.4 37.3]]
```

### From tree to tree

These are the main steps of `vine_copula`:

1. Change each column into positions with the ranks.
2. For each pair of tree 1, try the families of chapter 5, also turned around. For each family, find the
   parameters with the largest $\ell$. Then keep the family with the smallest BIC.
3. Remove the influence of the neighbors with the function $h$ of the chosen copulas.
4. Do the same for the pairs of tree 2, then for tree 3, and so on.

The function needs at least 10 rows, and some hundreds are much better. It is *experimental*: it may
change between releases of Axilentra.

### The first model

```python
def find_bic(result, rows):
    """Return the BIC of a fitted vine copula."""
    return result.parameter_count * np.log(rows) - 2 * result.log_likelihood


def show(result, names):
    """Print each pair in words."""
    for pair in result.pairs:
        text = " and ".join(names[k] for k in pair.variables)
        text += "".join(f", without {names[k]}" for k in pair.given)
        numbers = ", ".join(f"{number:.2f}" for number in pair.parameters)
        print(f"{text}: {pair.family} {pair.rotation} ({numbers})")


middle = [[0.5, 0.5, 0.5], [0.95, 0.95, 0.95], [0.95, 0.5, 0.05]]
model = vine_copula(ferry, middle, [0, 1, 2])
show(model, ["wind", "waves", "delay"])
print("log-likelihood", round(model.log_likelihood, 1), "parameters", model.parameter_count)
print("BIC", round(find_bic(model, len(ferry)), 1))
print("density at the three points:", model.density.round(2))
```

```text
wind and waves: clayton 180 (2.12)
waves and delay: clayton 180 (1.27)
wind and delay, without waves: gaussian 0 (0.30)
log-likelihood 375.7 parameters 3
BIC -732.8
density at the three points: [ 2.02 83.82  0.  ]
```

Read the result line by line:

- *Wind and waves: Clayton, rotated by 180 degrees.* They have common high values: in a storm, they agree
  closely.
- *Waves and delay:* the same shape, a little weaker.
- *Wind and delay, without waves: normal with 0.30.* On days with the same waves, more wind still means
  more delay, but only slightly.

The days were made with exactly these families and with the parameters 2, 1.5, and 0.3. The fit came
close.

The second argument contains the points at which you want the density. **They are positions from 0 to 1,
and not m/s or minutes.** Their columns have the same order as in the table. The results are densities,
and not probabilities. All three variables at 0.95 occur about 84 times as often as for independent
variables. All three in the middle occur twice as often. Strong wind with middle waves and almost no
delay hardly ever occurs.

### Which order?

For three variables, the order only decides who is in the middle. Two steps help:

1. *Start with the strongest neighbors.* Calculate $|\tau|$ for each pair, where $| \dots |$ means
   "without the sign". Choose the chain with the largest sum for its neighbors. The reason: the first
   tree describes its pairs directly, and errors there continue into the later trees
   {footcite:p}`czado-2022`.
2. *Compare a few orders by their BIC.* The first step is only a rule of thumb.

```python
names = ["wind", "waves", "delay"]
for order in ([0, 1, 2], [1, 0, 2], [0, 2, 1]):
    neighbors = zip(order[:-1], order[1:], strict=True)
    strength = sum(abs(stats.kendalltau(ferry[:, i], ferry[:, j]).statistic) for i, j in neighbors)
    for criterion in ("bic", "aic"):
        fitted = vine_copula(ferry, np.empty((0, 3)), order, criterion=criterion)
        families = ", ".join(pair.family for pair in fitted.pairs)
        print(
            f"{names[order[1]]} in the middle: sum {strength:.3f}, {criterion}: {families};"
            f" BIC {find_bic(fitted, len(ferry)):.1f}"
        )
```

```text
waves in the middle: sum 0.908, bic: clayton, clayton, gaussian; BIC -732.8
waves in the middle: sum 0.908, aic: clayton, clayton, gaussian; BIC -732.8
wind in the middle: sum 0.921, bic: clayton, clayton, gumbel; BIC -727.9
wind in the middle: sum 0.921, aic: clayton, clayton, gumbel; BIC -727.9
delay in the middle: sum 0.797, bic: clayton, clayton, gumbel; BIC -708.7
delay in the middle: sum 0.797, aic: clayton, clayton, gumbel; BIC -708.7
```

(The empty array of points means: fit the model, and calculate no densities.)

The rule of step 1 prefers the wind in the middle, with the sum 0.921 against 0.908. But BIC prefers the
waves: $-732.8$ is further below 0 than $-727.9$, so it is better. By the scale of chapter 10, the
difference of 4.9 is a strong hint, but not yet clear. Against the delay in the middle, the difference is
24.1, and this is clear. We made the data, so we know that the waves are right. This is why step 2 is
necessary. Here, both criteria choose the same families.

### Exercises

1. For three variables, which sums of $|\tau|$ do you have to compare?
2. `vine_copula` returns the density 8 at a point. Somebody says: "A probability cannot be 8, so this is
   an error." What do you answer?
3. For three other columns, `show` prints these lines. Describe the model in words.

   ```
   rain and river: gumbel 0 (1.80)
   river and mud: gaussian 0 (0.60)
   rain and mud, without river: independence 0 ()
   ```

4. You want the density for a day with 10 m/s of wind, waves of 1 m, and a delay of 5 minutes. Why is the
   point `[[10, 1, 5]]` wrong? What do you need instead?

### Solutions

1. Three sums, one for each variable in the middle. With 1 in the middle: $|\tau_{01}| + |\tau_{12}|$.
   With 0: $|\tau_{01}| + |\tau_{02}|$. With 2: $|\tau_{02}| + |\tau_{12}|$.
2. It is a density, and not a probability. Around this point, such days occur 8 times as often as for
   independent variables. A density can be larger than 1.
3. Rain and river have common high values: after very much rain, the river is very high. River and mud
   are related, but extremes of both become rarer and rarer together. If you know the river, the rain
   says nothing more about the mud.
4. The points must be positions from 0 to 1, and not values in units. You need the position of each
   number among the values of its column. (Chapter 13 shows a function for this.)

(chain-or-star)=

## 12. Chain or star?

**Goal.** You know that there are two structures, you see the same data calculated in both ways, and you
can choose. You need trees and `order` from chapter 8, conditional independence from chapter 7, and BIC
from chapter 10.

### A river and the sun

*A river.* Four towns lie along a river. Each one measures the water level. The level at a town depends
mainly on the level at the town before it. The shortest description is a **chain**: 0 – 1 – 2 – 3.

*The sun.* In another place, you note the hours of sunshine for each day, and also the energy from solar
panels, the visitors of a park, and the sale of lemonade. The three last ones depend on the sunshine, and
hardly on each other. The shortest description is a **star**: the sun is the center, and each other
variable is connected with it.

```{figure} assets/vine_copulas_structures.svg
:alt: Two drawings of four nodes. Left, a chain: town 0, town 1, town 2, and town 3 in a row, connected by three lines. Right, a star: the sun in the center with three lines to the panels, the visitors, and the lemonade.

The first tree of a chain and of a star. Both have three edges.
```

### The star in detail

A star also has several trees. The rule of chapter 8 remains: edges become nodes. But now one node in
each tree is the *center*, and it is connected with all others. In a star, `order` lists the centers:
first the center of tree 1, then the center of tree 2, and so on.

For `order=[0, 1, 2, 3]`, the center of tree 1 is the node 0. In tree 2, the nodes are 01, 02, and 03, so
its center must be one of these. It is 01. All nodes of this tree contain the 0, so `order` names only
what is new: 1. In tree 3, only two nodes are left.

```{figure} assets/vine_copulas_star.svg
:alt: Three trees of a star with four variables. Tree 1 has the center 0 sun with lines to 1 panels, 2 visitors, and 3 lemonade, labeled 01, 02, and 03. Tree 2 has the center 01 with lines to 02 and 03, labeled 12 given 0 and 13 given 0. Tree 3 has the nodes 12 given 0 and 13 given 0 and one line labeled 23 given 0 and 1.

The three trees of a star with `order=[0, 1, 2, 3]`. The orange node is the center of its tree.
```

Compare the pairs of both structures for this order:

| Tree | Chain | Star |
| --- | --- | --- |
| 1 | (0, 1), (1, 2), (2, 3) | (0, 1), (0, 2), (0, 3) |
| 2 | (0, 2) given 1, and (1, 3) given 2 | (1, 2) given 0, and (1, 3) given 0 |
| 3 | (0, 3) given 1 and 2 | (2, 3) given 0 and 1 |

In the chain, we remove the influence of the variables *between* the two ends. In the star, we remove the
influence of the *earlier centers*. Both have six pairs, and each pair of variables occurs once in each
of them.

In the star, the order of the last two columns does not matter: (2, 3) is the same pair as (3, 2). So
four variables have 12 stars, and there are also 12 chains. A star is also called a *C-vine*, from
"canonical". In Axilentra, it is `structure="star"`. The default is the chain.

### The same point in both ways, by hand

Take three variables with `order=[0, 1, 2]` and three Clayton copulas with the parameter 1. The point is
$u_0 = 1/2$, $u_1 = 1/4$, $u_2 = 3/4$.

The chain has the variable 1 in the middle. The star has the variable 0 as its center. In both cases, we
use the formula of chapter 7, but something else is known:

| Step | Chain: 1 is known | Star: 0 is known |
| --- | --- | --- |
| Tree 1, first pair | $c(u_0, u_1) = c(1/2, 1/4) = 1.0240$ | $c(u_0, u_1) = c(1/2, 1/4) = 1.0240$ |
| Tree 1, second pair | $c(u_1, u_2) = c(1/4, 3/4) = 0.6991$ | $c(u_0, u_2) = c(1/2, 3/4) = 1.1195$ |
| First rest | $h(u_0, u_1) = h(1/2, 1/4) = 16/25$ | $h(u_1, u_0) = h(1/4, 1/2) = 4/25$ |
| Second rest | $h(u_2, u_1) = h(3/4, 1/4) = 144/169$ | $h(u_2, u_0) = h(3/4, 1/2) = 36/49$ |
| Tree 2 | $c(16/25, 144/169) = 1.2852$ | $c(4/25, 36/49) = 0.5009$ |
| Product | $0.920$ | $0.574$ |

The function `density_of_three` of chapter 7 expects the known variable as its second number:

```python
print("chain:", round(density_of_three(1 / 2, 1 / 4, 3 / 4), 4))
print("star: ", round(density_of_three(1 / 4, 1 / 2, 3 / 4), 4))
```

```text
rests: 0.64 0.8521 factors: [1.024  0.6991 1.2852]
chain: 0.9201
rests: 0.16 0.7347 factors: [1.024  1.1195 0.5009]
star:  0.5742
```

The point and the copulas are the same, but the results are different. So these are two different
*models*. Neither is wrong by itself. The data must decide.

For three variables, a star with the center 1 is the same model as a chain with 1 in the middle. Both
structures give the same three models. The real choice begins with four variables.

### The same data in both ways, with the computer

Now a fair test. We make two tables with 400 days each, one for the river and one for the sun. They
differ in only *one* thing: on whom each column depends. The copulas are the same.

```python
def simulate_network(parents, n, seed):
    """Return positions. Column 0 is free, and column k depends only on column parents[k - 1]."""
    low = np.random.default_rng(seed).random((n, len(parents) + 1))
    for k, (parent, theta) in enumerate(zip(parents, (2.0, 1.5, 1.5), strict=True), start=1):
        low[:, k] = inverse_h_clayton(low[:, k], low[:, parent], theta)
    return 1 - low  # Clayton rotated by 180 degrees: common high values


networks = {"river": (0, 1, 2), "sun": (0, 0, 0)}
tables = {name: simulate_network(parents, 400, 2026) for name, parents in networks.items()}
for name, table in tables.items():
    tau = [[stats.kendalltau(a, b).statistic for a in table.T] for b in table.T]
    print(f"{name}: tau of all pairs")
    print(np.round(tau, 2))
```

```text
river: tau of all pairs
[[1.   0.48 0.27 0.2 ]
 [0.48 1.   0.4  0.25]
 [0.27 0.4  1.   0.41]
 [0.2  0.25 0.41 1.  ]]
sun: tau of all pairs
[[1.   0.48 0.39 0.41]
 [0.48 1.   0.29 0.29]
 [0.39 0.29 1.   0.25]
 [0.41 0.29 0.25 1.  ]]
```

Look at the first table. The numbers next to the diagonal are the largest ones (0.48, 0.40, 0.41), and
they fall with the distance. This is typical of a chain. In the second table, the first row has the
largest numbers (0.48, 0.39, 0.41). This is typical of a star with the center 0.

Now fit both structures to both tables. We use three chains and three stars for each table:

```python
candidates = {
    "chain": ([0, 1, 2, 3], [2, 0, 1, 3], [0, 2, 1, 3]),
    "star": ([0, 1, 2, 3], [1, 2, 0, 3], [2, 0, 1, 3]),
}
for name, table in tables.items():
    for structure, orders in candidates.items():
        for order in orders:
            fitted = vine_copula(table, np.empty((0, 4)), order, structure=structure)
            print(
                f"{name}, {structure} {order}: parameters {fitted.parameter_count},"
                f" log-likelihood {fitted.log_likelihood:.1f}, BIC {find_bic(fitted, 400):.1f}"
            )
```

```text
river, chain [0, 1, 2, 3]: parameters 3, log-likelihood 390.7, BIC -763.5
river, chain [2, 0, 1, 3]: parameters 5, log-likelihood 375.5, BIC -721.1
river, chain [0, 2, 1, 3]: parameters 5, log-likelihood 378.1, BIC -726.2
river, star [0, 1, 2, 3]: parameters 6, log-likelihood 375.0, BIC -714.0
river, star [1, 2, 0, 3]: parameters 4, log-likelihood 383.6, BIC -743.3
river, star [2, 0, 1, 3]: parameters 4, log-likelihood 385.2, BIC -746.4
sun, chain [0, 1, 2, 3]: parameters 6, log-likelihood 362.5, BIC -689.1
sun, chain [2, 0, 1, 3]: parameters 4, log-likelihood 380.8, BIC -737.6
sun, chain [0, 2, 1, 3]: parameters 6, log-likelihood 367.6, BIC -699.2
sun, star [0, 1, 2, 3]: parameters 3, log-likelihood 384.4, BIC -750.9
sun, star [1, 2, 0, 3]: parameters 6, log-likelihood 371.8, BIC -707.6
sun, star [2, 0, 1, 3]: parameters 5, log-likelihood 363.2, BIC -696.5
```

Smaller BIC is better. For the river, the chain `[0, 1, 2, 3]` wins, and for the sun, the star
`[0, 1, 2, 3]`. Each time, the winner has only three parameters: three pairs in tree 1, and all others
are independent. The other structure needs more pairs and still describes the days less well. The
differences are $-746.4 + 763.5 = 17.1$ for the river and $-737.6 + 750.9 = 13.3$ for the sun. Both are
clear by the scale of chapter 10.

The next figure shows all 24 models of each table:

```{figure} assets/vine_copulas_choice.svg
:alt: Two rows of points, one row for each table, with the BIC on the horizontal axis. River: the best model is a chain at -763, the best star is at -746, and the other points of both colors reach up to about -708. Sun: the best model is a star at -751, the best chain is at -738, and the others reach up to about -679.

BIC of the 12 chains and 12 stars for each table. Points further to the left are better.
```

A wrong *order* can hurt more than a wrong *structure*. The worst chain for the river is much worse than
the best star.

### How to choose, step by step

1. **Think about where the data come from.** An order in time or along a way suggests a chain. One main
   column that influences the others suggests a star {footcite:p}`aas-2009`. This column must be in your
   table.
2. **Look at $|\tau|$.** For the chain, take the order with the largest sum for its neighbors. For the
   star, take as the first center the column with the largest sum of its $|\tau|$ with all others. Repeat
   this with the remaining columns until two are left.
3. **Fit both and compare BIC.** Use the same rows and the same `criterion`. Also try a few other orders.
4. **Check the winner with new data.** Chapter 13 shows how.

*Example for step 2, the sun.* The sums of the columns 0 to 3 are $0.48 + 0.39 + 0.41 = 1.28$,
$0.48 + 0.29 + 0.29 = 1.06$, $0.39 + 0.29 + 0.25 = 0.93$, and $0.41 + 0.29 + 0.25 = 0.95$. So 0 is the
first center. Among the remaining columns, 1 has the largest sum, $0.29 + 0.29$. So start with the star
`[0, 1, 2, 3]`.

### Is one of them always better?

No. And often it hardly matters:

- With two variables, there is only one pair. With three, only the variable in the middle counts.
- If all pairs have a similar relation, both structures fit about equally well.
- If the common cause is *not* in your table, no column is a good center.

If both values of BIC are close, with a difference below 2, the data do not decide. Then take the model
that is easier to explain. From 2 to 6, you have a hint, and you should check it with new data. Do not read
a structure as a proof: a star with the center 0 does not show that the variable 0 *causes* the others.
It only shows that this is a short description.

### Exercises

1. Write down all pairs of a star with `order=[2, 0, 3, 1]`.
2. Which stars describe the same model as the chain `[0, 1, 2]`?
3. For the sun, why can no chain have all three strongest pairs as neighbors?
4. For your data, the best chain has the BIC $-500.2$, and the best star has $-500.7$. What do you write
   in your report?
5. Many students take a test on five days. The result of each day depends mainly on the day before. Your
   table has one row for each student and one column for each day, 0 to 4. Which structure do you try
   first, and with which order?

### Solutions

1. Tree 1, center 2: (2, 0), (2, 3), (2, 1). Tree 2, center 0: (0, 3) given 2, and (0, 1) given 2. Tree
   3: (3, 1) given 2 and 0.
2. `[1, 0, 2]` and `[1, 2, 0]`. Their center is the variable 1, which is in the middle of the chain.
3. The three strongest pairs are (0, 1), (0, 3), and (0, 2). All of them contain 0. In a chain, a column
   has at most two neighbors.
4. The difference is only 0.5. The data do not distinguish the two structures. Choose the one that is
   easier to explain, or collect more data. Mention both.
5. A chain in the order of the days, `[0, 1, 2, 3, 4]`.

(checking-a-model)=

## 13. Checking a model

**Goal.** You can doubt your own model, and you know the usual mistakes. You need the standard deviation
from chapter 1, the density from chapter 3, tail dependence from chapter 4, and the models of chapters 11
and 12.

### Days that the model has not seen

Every model fits the data from which it was made. This proves little. A pupil who knows the answers by
heart has not necessarily understood the subject. So ask questions that were not practiced: keep some
days aside, and test the model on them.

For this, a new day needs positions, *among the old days*. Count the old days with a smaller value. Add
half of the old days with an equal value. Then

$$
\text{position of a new value} = \frac{\text{number of smaller ones} + \tfrac12 \, \text{number of equal ones} + \tfrac12}{n + 1} .
$$ (vg-new-position)

The $\frac12$ places a value between its two neighbors. The result is always between 0 and 1. *Example*
with the old winds 6, 5, 14, 3, 9:

- New wind 8: three old values are smaller. So $(3 + 1/2)/6 = 7/12$. This is the middle between the
  positions 3/6 and 4/6 of the winds 6 and 9.
- New wind 9: three are smaller and one is equal. So $(3 + 1/2 + 1/2)/6 = 4/6$, the same as for the old
  day with this wind.
- New wind 20: all five are smaller. So $5.5/6 = 11/12$.

### A model to compare with

A number alone says little. So we compare with the simplest common model: a normal copula for all
variables (chapter 7, step 8). To get its density, use the sentence of chapter 3 the other way round: the
density of the relation is the density of the data, *divided* by the densities of the single variables.
The correlations are calculated from the values $\Phi^{-1}(\text{position})$.

```python
def find_new_positions(old, new):
    """Return the position of each new value among the old values of its column."""
    columns = []
    for before, after in zip(np.sort(old, axis=0).T, np.transpose(new), strict=True):
        smaller = np.searchsorted(before, after, side="left")
        equal = np.searchsorted(before, after, side="right") - smaller
        columns.append((smaller + equal / 2 + 1 / 2) / (len(old) + 1))
    return np.column_stack(columns)


def normal_copula_density(table, points):
    """Fit one normal copula to all columns and return its density at the points."""
    correlation = np.corrcoef(stats.norm.ppf(find_positions(table)).T)
    x = stats.norm.ppf(points)
    together = stats.multivariate_normal(np.zeros(len(correlation)), correlation).pdf(x)
    return together / stats.norm.pdf(x).prod(axis=1)


print("new winds:", find_new_positions(wind.reshape(5, 1), [[8], [9], [20]]).ravel().round(3))

old, later = ferry[:400], ferry[400:]  # fit on 400 days, test on 100
later_positions = find_new_positions(old, later)
vine = vine_copula(old, later_positions, [0, 1, 2]).density
normal = normal_copula_density(old, later_positions)
print("NaN:", np.isnan(vine).sum())
print("average log-density, vine:  ", round(np.log(vine).mean(), 2))
print("average log-density, normal:", round(np.log(normal).mean(), 2))


def compare_days(first, second):
    """Return the average difference of two log-densities and its standard error."""
    gains = np.log(first) - np.log(second)  # one number for each day
    return f"{np.nanmean(gains):.3f} with the standard error {np.nanstd(gains) / np.sqrt(len(gains)):.3f}"


print("vine minus normal:", compare_days(vine, normal))
```

```text
new winds: [0.583 0.667 0.917]
NaN: 0
average log-density, vine:   0.85
average log-density, normal: 0.71
vine minus normal: 0.147 with the standard error 0.048
```

The average of $\ln c$ over the new days is like the log-likelihood, divided by the number of days.
Larger is better, and independence has 0. Here, the vine copula describes the unseen days better: the
difference is 0.147.

Is this difference only chance? With other 100 days, it would be a little different. To find out how
much, calculate the difference of the two log-densities *for each day*. You get 100 numbers with the
average 0.147. The typical error of an average of $n$ independent numbers is called its *standard error*:

$$
\text{standard error of an average} = \frac{\text{standard deviation of the numbers}}{\sqrt{n}} .
$$ (vg-error-of-average)

With more days, it becomes smaller. A useful rule: **a difference of less than about two standard errors
can easily be chance.** Here, the standard error is 0.048. So the difference is three standard errors,
and the vine copula is really better for such days.

### What NaN means

The code counts `NaN` ("not a number"). `vine_copula` returns it instead of a density that it cannot
calculate accurately. This is rare. It concerns points very close to an edge, points that are almost
impossible in the model, or models with many very closely related columns. Always count the `NaN` values
first. Then:

- *If you add up densities over many points*, `np.nansum` treats each `NaN` like a 0. This is fine for a
  few of some thousand points. If many are missing, the sum is too small. Then do not use it.
- *If you calculate an average log-density*, report the number of `NaN` values. Do not hide them: these
  may be the days that surprise the model most.

The number `log_likelihood` can also be `NaN`, and then the BIC is `NaN` too. In this case, do not trust
the model at all.

Some tables are refused with an error (`ValueError`): a table that contains `NaN`, a column with only one
value, or two columns that are related too strongly, such as the same quantity in two units. The message
says what is wrong, and for the last two cases also in which columns.

### Does the model know the dangerous corner?

Ask the question that matters to you. For the ferry: how often are wind, waves, and delay *all* among
their highest 10%?

In the data, count the days with all three positions above 0.9. In the model, this is the probability of
a small cube. It is the average density in the cube, multiplied by its volume
$0.1 \cdot 0.1 \cdot 0.1 = 0.001$.

The share in the data is partly chance, too. It is also an average: write 1 for each day in the corner
and 0 for all others. For such numbers, the standard error has a simple form. For a share $p$ of $n$
independent days:

$$
\text{standard error} = \sqrt{\frac{p (1 - p)}{n}} .
$$ (vg-standard-error)

```python
share = (find_positions(ferry) > 0.9).all(axis=1).mean()
error = np.sqrt(share * (1 - share) / len(ferry))
print(f"data: {share:.3f}, standard error {error:.4f}")

steps = 0.9 + 0.1 * (np.arange(30) + 0.5) / 30  # the middles of 30 small parts
cube = np.stack(np.meshgrid(steps, steps, steps), axis=-1).reshape(-1, 3)  # 27,000 points
vine = vine_copula(ferry, cube, [0, 1, 2]).density
print(f"vine copula: {np.nansum(vine) / len(cube) * 0.001:.3f}, NaN {np.isnan(vine).sum()}")
print(f"normal copula: {normal_copula_density(ferry, cube).mean() * 0.001:.3f}")
```

```text
data: 0.046, standard error 0.0094
vine copula: 0.052, NaN 0
normal copula: 0.023
```

The vine copula differs from the data by less than one standard error. (With finer parts, its number
comes closer to 0.050.) The normal copula is more than two standard errors too low: it has no tail
dependence, and the data have it.

*Is this fair?* We asked the model about the same 500 days from which it was made, although this chapter
began with a warning. It is a weaker check, but it is not worthless here. The model had only three
numbers to choose, and nobody told it to care about the corner. So it cannot know the 23 days in the
corner by heart. And new days would hardly help: among 100 days kept aside, you expect only about five in
this corner. For a model with many parameters, or if you have thousands of days, use new days for this
check, too.

```{figure} assets/vine_copulas_corner.svg
:alt: Share of days on which all three positions are above a threshold, from 0.8 to 0.97. A black line for the data with a gray band of two standard errors falls from about 10 to about 2 percent. The line of the vine copula stays within the band. The line of the normal copula is below the band everywhere.

The share of days with all three variables above a threshold. The gray band shows two standard errors
around the data.
```

Attention: a successful check does not prove a model. It only says that *this* check found nothing. So
use several.

### Back to the river and the sun

In chapter 12, BIC chose the chain for the river and the star for the sun. Do new days agree?

```python
best_orders = {
    "river": {"chain": [0, 1, 2, 3], "star": [2, 0, 1, 3]},
    "sun": {"chain": [2, 0, 1, 3], "star": [0, 1, 2, 3]},
}
for name, table in tables.items():
    new_days = simulate_network(networks[name], 5000, 1)
    new_days_positions = find_new_positions(table, new_days)
    densities = {}
    for structure, order in best_orders[name].items():
        fitted = vine_copula(table, new_days_positions, order, structure=structure)
        densities[structure] = fitted.density
        missing = np.isnan(fitted.density).sum()
        average = np.nanmean(np.log(fitted.density))
        print(f"{name}, {structure}: average log-density {average:.3f}, NaN {missing}")
    print("    chain minus star:", compare_days(densities["chain"], densities["star"]))
```

```text
river, chain: average log-density 1.047, NaN 0
river, star: average log-density 1.021, NaN 0
    chain minus star: 0.026 with the standard error 0.003
sun, chain: average log-density 1.008, NaN 0
sun, star: average log-density 1.029, NaN 0
    chain minus star: -0.021 with the standard error 0.003
```

Yes. In both cases, the structure with the smaller BIC also describes the new days better. For the sun,
the difference is negative, so the star is better. Both differences are small, but with 5,000 new days,
they are more than six standard errors, so they are not chance.

### The usual mistakes

- *Points in m/s or meters instead of positions.* An error for numbers above 1. But 0.9 m looks like a
  position, so check it yourself.
- *Columns of the points in the order of the chain.* The points must have the same columns as the table.
  Only `order` contains the chain.
- *Counting columns from 1.* An error: `order` must contain each number from 0 once.
- *Reading the density as a probability.* It can be larger than 1. Calculate an average times a volume,
  as above.
- *Conclusions about 1 day in 1,000 from 500 days.* No data exist there. The result comes only from the
  family.
- *Rows that depend on each other, such as hours of the same storm.* The standard errors are then too
  small, and the model is too certain.
- *Columns with few different values, such as grades from 1 to 6.* Many equal values share their ranks.
  The function may refuse such data.
- *No check of the simplifying assumption.* Use the three parts of chapter 9.
- *Treating the structure as a cause.* See the end of chapter 12.

### Exercises

1. A model has a better log-likelihood than another one on the data from which both were made, but a
   worse average log-density on new days. What does this mean?
2. The old values are 10, 20, 30, 40. Find the positions of the new values 25, 30, and 5.
3. In 1,000 days, 20 days are in the dangerous corner. Calculate the share and its standard error. A
   model says 2.6%. Does it contradict the data?
4. The average density in the cube with all three positions above 0.95 is 180. How likely is this corner?
5. Two models are compared on 400 new days. The average difference of their log-densities is 0.03, and
   the standard deviation of the 400 differences is 0.5. Is one model really better?

### Solutions

1. The model has adapted too much to chance in the old data, for example with too many parameters. Prefer
   the other one.
2. 25: two are smaller, so $2.5/5 = 0.5$. 30: two are smaller and one is equal, so
   $(2 + 0.5 + 0.5)/5 = 0.6$. 5: none is smaller, so $0.5/5 = 0.1$.
3. The share is 0.02. The standard error is $\sqrt{0.02 \cdot 0.98 / 1000} = 0.0044$. The difference of
   0.006 is 1.4 standard errors. This is not a contradiction.
4. The volume is $0.05^3 = 0.000125$. The probability is $180 \cdot 0.000125 = 0.0225$, so about 2%.
5. The standard error is $0.5 / \sqrt{400} = 0.025$. The difference is only 1.2 standard errors. It can
   easily be chance, so the new days do not decide.

(a-complete-study)=

## 14. A complete study

**Goal.** You do everything in one go: first together with the text, then alone. You need all earlier
chapters.

### The question

The ferry company asks: "Strong wind and high waves are forecast, both at the position 0.95. How likely
is a delay among the longest 5%?" In our data, this means a delay of more than about 57 minutes. If you
know nothing about the day, the chance is 5%.

### Step 1: look at the pairs

```python
for i, j in ((0, 1), (1, 2), (0, 2)):
    print(names[i], "-", names[j], round(stats.kendalltau(ferry[:, i], ferry[:, j]).statistic, 3))
print("95% quantile of the delay in minutes:", round(np.quantile(ferry[:, 2], 0.95), 1))
```

```text
wind - waves 0.516
waves - delay 0.392
wind - delay 0.405
95% quantile of the delay in minutes: 56.6
```

All relations are positive and of middle strength.

### Step 2: choose the order

There are three variables, so chain and star offer the same models. In chapter 11, the chain wind –
waves – delay had the smallest BIC. It also makes sense: wind makes waves, and waves delay the ferry.

### Step 3: read the model

Also from chapter 11: two Clayton copulas, rotated by 180 degrees, so close relations on stormy days.
Without the influence of the waves, wind and delay still have a weak normal relation.

### Step 4: answer the question

Fix the wind and the waves at 0.95. Then only the delay can still change. The density along this line
shows which delays are likely. Calculate it at 2,000 positions of the delay. The share of the sum that
belongs to positions above 0.95 is the probability that we need. This is the conditional probability of
chapter 2: "both" divided by "the condition".

Why may we simply add up densities? Remember the narrow bars from "Before you start". The area below the
curve is the sum of height times width. Here, each bar is $1/2000$ wide. This width occurs above and
below the line of the fraction, so it cancels.

```python
delays = (np.arange(2000) + 0.5) / 2000  # positions of the delay


def find_risk(density):
    """Return the share of the density above the position 0.95 of the delay."""
    return np.nansum(density[delays > 0.95]) / np.nansum(density)


for known in (0.95, 0.5):
    line = np.column_stack([np.full(2000, known), np.full(2000, known), delays])
    vine = vine_copula(ferry, line, [0, 1, 2]).density
    print(
        f"wind and waves at {known}: vine {find_risk(vine):.3f},"
        f" normal {find_risk(normal_copula_density(ferry, line)):.3f}, NaN {np.isnan(vine).sum()}"
    )
```

```text
wind and waves at 0.95: vine 0.326, normal 0.251, NaN 0
wind and waves at 0.5: vine 0.004, normal 0.017, NaN 2
```

### The same answer with h alone

You can find the number 0.326 in a second way, without 2,000 points. The question is "how likely is such
a delay, *given* the waves and the wind?". This is a position without two influences, as in chapter 8. So
the function $h$ is enough.

Both Clayton copulas are rotated by 180 degrees. So work in the turned picture: 0.95 becomes 0.05, and "a
delay above 0.95" becomes "at most 0.05". The normal copula looks the same after half a turn.

1. Remove the waves from the delay: $h(0.05, 0.05)$ with the parameter of the pair of waves and delay.
2. Remove the waves from the wind: $h(0.05, 0.05)$ with the parameter of the pair of wind and waves.
3. Remove the second rest from the first one, with the $h$ of the normal copula.

```python
wind_pair, delay_pair, rest_pair = model.pairs
delay_rest = h_clayton(0.05, 0.05, *delay_pair.parameters)
wind_rest = h_clayton(0.05, 0.05, *wind_pair.parameters)
risk = h_normal(delay_rest, wind_rest, *rest_pair.parameters)
print(f"rests {delay_rest:.3f} and {wind_rest:.3f}, risk {risk:.3f}")
```

```text
rests 0.296 and 0.361, risk 0.326
```

Both ways give the same number. The sum works for every question. The way with $h$ is shorter, but you
have to think more.

### Step 5: check

The dangerous corner was checked in chapter 13: the vine copula agrees with the data, and the normal
copula is too low. Now the simplifying assumption. Calculate the rests with the fitted copulas. Both are
rotated by 180 degrees. So we put in $1 - u$ and $1 - v$, as in step 8 of chapter 6. Then compare tau in
three parts of the waves:

```python
def compare_three_parts(first_rest, second_rest, known):
    """Return tau of two rests in the lower, middle, and upper third of the known variable."""
    part = np.minimum((3 * known).astype(int), 2)
    taus = [stats.kendalltau(first_rest[part == k], second_rest[part == k]) for k in range(3)]
    return [round(float(tau.statistic), 2) for tau in taus]


low_wind, low_waves, low_delay = 1 - find_positions(ferry).T
wind_rest = 1 - h_clayton(low_wind, low_waves, *wind_pair.parameters)
delay_rest = 1 - h_clayton(low_delay, low_waves, *delay_pair.parameters)
print("tau in three parts:", compare_three_parts(wind_rest, delay_rest, 1 - low_waves))
```

```text
tau in three parts: [0.2, 0.16, 0.17]
```

The three numbers have the same sign, and they differ by at most 0.04. With about 167 days in each part,
much larger differences can be chance (chapter 9). We can keep the model.

### Step 6: the answer in two sentences

"With such wind and waves, the chance of a very long delay is about one third, more than six times as
high as usual. On a day with middle wind and waves, it is below 1%."

We made these data, so we can look at the truth: 0.352 for the stormy day and 0.002 for the middle day.
(This is the chance of a delay above the true limit for the longest 5%, which is 60 minutes. The 57 minutes
are the limit in our 500 days, and only an estimate.)
The vine copula came close. The normal copula says only 0.251 for the storm, and 0.017 for the middle
day.

```{figure} assets/vine_copulas_risk.svg
:alt: Two plots of the density of the delay against its position. Left, wind and waves at 0.95: the truth and the vine copula have a high peak near 0.97, and the normal copula rises more slowly to the right. Right, wind and waves at 0.5: three wide hills in the middle. Above 0.95, the normal copula has the most density.

The density of the delay for two forecasts. Its area above 0.95 is the risk. The area of each whole curve
is 1.
```

### Your own study

Now it is your turn. An ice cream shop has noted three numbers on 300 days: the temperature in °C, the
use of electricity in kWh, and the number of ice creams sold. These data are simulated, too. You do not
have to understand the function. It uses the same ideas as the ferry.

```python
def simulate_shop(n, seed):
    """Return n days with the temperature in degrees Celsius, the electricity in kWh, and the sales."""
    a, b, c = np.random.default_rng(seed).random((3, n))
    power = -np.log1p(-(1 - np.exp(-6)) / ((1 / b - 1) * np.exp(-6 * a) + 1)) / 6
    sales = inverse_h_clayton(c, a, 2.0)
    x, y, z = stats.norm.ppf([a, power, sales])
    return np.column_stack([22 + 5 * x, 80 + 12 * y, 150 * np.exp(0.4 * z)])


shop = simulate_shop(300, 7)
later_shop = simulate_shop(4000, 8)  # new days for the check
print("first day:", shop[0].round(1))
```

```text
first day: [ 23.6  86.1 240.3]
```

**The question:** the forecast says that tomorrow will be cold, with the temperature at the position
0.05. The use of electricity will be at 0.5. How likely is it that the sales are among the lowest 5%?

### Exercises

1. Calculate the positions of the first day and tau of each pair.
2. Choose an order with $|\tau|$, and check it with BIC.
3. Read the model in words.
4. Check it in two ways: with the new days `later_shop`, and with tau of the rests in three parts.
   Compare with the normal copula.
5. Answer the question, also with the normal copula.
6. Write two sentences for the owner of the shop.
7. Back to the ferry: fit the model with `order=[1, 0, 2]` and repeat step 4. How much does the answer
   depend on the order?

### Solutions

**Solution 1.** The temperature has the strongest relations, with the electricity and with the sales:

```python
shop_names = ["temperature", "electricity", "sales"]
print("positions:", find_positions(shop)[0].round(3))
for i, j in ((0, 1), (0, 2), (1, 2)):
    tau = stats.kendalltau(shop[:, i], shop[:, j]).statistic
    print(shop_names[i], "-", shop_names[j], round(tau, 3))
```

```text
positions: [0.605 0.668 0.914]
temperature - electricity 0.54
temperature - sales 0.506
electricity - sales 0.334
```

**Solution 2.** With the temperature in the middle, the sum is $0.540 + 0.506 = 1.046$. It is the largest
one: the others are $0.540 + 0.334 = 0.874$ and $0.506 + 0.334 = 0.840$. BIC agrees:

```python
for order in ([1, 0, 2], [0, 1, 2], [0, 2, 1]):
    fitted = vine_copula(shop, np.empty((0, 3)), order)
    print(order, "parameters", fitted.parameter_count, "BIC", round(find_bic(fitted, 300), 1))
```

```text
[1, 0, 2] parameters 2 BIC -471.3
[0, 1, 2] parameters 3 BIC -419.4
[0, 2, 1] parameters 3 BIC -434.9
```

**Solution 3.** The model:

```python
shop_positions = find_new_positions(shop, later_shop)
shop_model = vine_copula(shop, shop_positions, [1, 0, 2])
show(shop_model, shop_names)
```

```text
electricity and temperature: frank 0 (6.49)
temperature and sales: clayton 0 (1.99)
electricity and sales, without temperature: independence 0 ()
```

Electricity and temperature: a Frank copula, so a relation in which common extremes become rarer and
rarer. Temperature and sales: a Clayton copula, so the relation is closest on cold days with low sales.
Without the influence of the temperature, electricity and sales are independent. They go together only
because both depend on the temperature.

**Solution 4.** The vine copula describes the new days better, by many standard errors. The rests have a
tau close to 0 in all three parts, so nothing speaks against the simplifying assumption:

```python
normal = normal_copula_density(shop, shop_positions)
print("NaN:", np.isnan(shop_model.density).sum())
print("vine:", round(np.nanmean(np.log(shop_model.density)), 3))
print("normal:", round(np.log(normal).mean(), 3))
print("vine minus normal:", compare_days(shop_model.density, normal))

temperature, electricity, sales = find_positions(shop).T
electricity_rest = h_frank(electricity, temperature, *shop_model.pairs[0].parameters)
sales_rest = h_clayton(sales, temperature, *shop_model.pairs[1].parameters)
print("three parts:", compare_three_parts(electricity_rest, sales_rest, temperature))
```

```text
NaN: 0
vine: 0.727
normal: 0.579
vine minus normal: 0.148 with the standard error 0.009
three parts: [-0.04, -0.07, -0.03]
```

**Solution 5.** Fix the temperature and the electricity, and use 2,000 positions of the sales:

```python
line = np.column_stack([np.full(2000, 0.05), np.full(2000, 0.5), delays])
for name, heights in (
    ("vine", vine_copula(shop, line, [1, 0, 2]).density),
    ("normal", normal_copula_density(shop, line)),
):
    risk = np.nansum(heights[delays < 0.05]) / np.nansum(heights)
    print(name, round(risk, 3))
```

```text
vine 0.354
normal 0.254
```

The true value is also 0.354. You can check it with chapter 6: if the electricity adds nothing, the
answer is $h(0.05, 0.05)$ of a Clayton copula with $\theta = 2$.

**Solution 6.** For example: "On such a cold day, the chance of very low sales is about 35%, seven times
as high as usual. The use of electricity adds nothing to this if you know the temperature."

**Solution 7.** The numbers change a little, and the conclusion stays:

```python
for known in (0.95, 0.5):
    line = np.column_stack([np.full(2000, known), np.full(2000, known), delays])
    risk = find_risk(vine_copula(ferry, line, [1, 0, 2]).density)
    print(f"wind and waves at {known}: {risk:.3f}")
```

```text
wind and waves at 0.95: 0.300
wind and waves at 0.5: 0.002
```

## What you can do now

You started with five days and a pencil. Now you can change data into positions, describe the relation of
two variables by a copula, remove the influence of a third one with $h$, and join pairs to a model of
many variables. You can fit such a model, choose its order and structure, and, most importantly, doubt
it.

Good next steps:

- [Vine copula](../probability/vine_copula.md): the theory page of `vine_copula`, with the exact rules
  and limits of the function.
- [Empirical copula](../probability/empirical_copula.md): how accurate the simple counting of chapter 3
  is.
- [How to choose a model with AIC and BIC](model_selection_criteria.md): more about the prices of
  chapter 10.
- [Risks that come together](../../tutorials/tutorial-20-dependent-risks.md): a tutorial with two notebooks that you
  can run.

The figures are created by
[`docs/theory/guides/assets/vine_copulas.py`](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/guides/assets/vine_copulas.py).

## References and Further Reading

- The review of Czado and Nagler {footcite:p}`czado-2022` is the best next text. It covers the same ideas
  with more mathematics, and it names many applications.
- Brechmann and Schepsmeier {footcite:p}`brechmann-2013` list the formulas of the families and work
  through real data with the language R.
- Aas and others {footcite:p}`aas-2009` give the complete formulas and algorithms for chains and stars.
  Read it if you want to program a vine copula yourself.
- Stöber, Joe, and Czado {footcite:p}`stober-2013` study the simplifying assumption of chapter 9. This is
  the most difficult text of the list.

```{footbibliography}
```
