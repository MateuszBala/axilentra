# AIC and BIC, step by step

You have several models for the same data. One is simple, and another one is complicated and fits better.
Is the better fit worth the complication? Two rules answer this question with a single number for each
model: the *AIC* and the *BIC*. This guide shows where they come from, why they sometimes disagree, and
which one to use.

**Who it is for.** You need school mathematics: averages, powers, logarithms, and the probability of an
event. Everything else is explained before it is used. Basic Python with NumPy helps with the code, but
you can follow the ideas without it.

**How to read it.** Each chapter needs the earlier ones. Calculate the examples on paper, and solve the
exercises before you look at the solutions.

| Chapter | You learn |
| --- | --- |
| 1 | why the best fit is not the best model |
| 2 | to measure a fit with the likelihood |
| 3 | how much a model gains by chance |
| 4 | to calculate the AIC |
| 5 | to calculate the BIC |
| 6 | to choose between the two |
| 7 | what both cannot tell you |
| 8 | to use them with Axilentra |
| 9 | to solve a complete problem |

Two examples go through the guide: plants that get different amounts of water, and a coin that may be
unfair.

**Notation.** $\ln$ is the natural logarithm, and $e \approx 2.718$ is its base. Three rules are enough:
$\ln 1 = 0$, $\ln(ab) = \ln a + \ln b$, and $\ln(a^b) = b \ln a$. The sign $\approx$ means "about equal".
All code blocks belong together: a later one uses what an earlier one has defined.

## 1. Why the best fit is not enough

**Goal.** You can explain why the model with the smallest error on your data can be a bad model.

**The idea.** A *model* is a simplified description of data, often a formula. Its *parameters* are the
numbers that we choose so that the formula fits the data. Choosing them is called *fitting*. A formula
with many parameters can bend into almost any shape. So it follows not only the real pattern, but also
the accidental ups and downs of these particular data. On new data, the accidents are different, and the
model is wrong. This is called *overfitting*.

**The example.** Twenty plants get from 0 to 1 liter of water per week. We measure their growth in
centimeters. Too little water is bad for a plant, and too much is bad too. The data are simulated, so we
know the true curve: the growth is $2 + 3x - 2.5x^2$ for $x$ liters. Each plant deviates from it by
chance.

We try formulas of a growing *degree*. Degree 0 is a constant $a$, degree 1 a straight line $a + bx$,
degree 2 a curve $a + bx + cx^2$, and so on. Each degree adds one parameter.

**How to measure the error.** Take the difference between each plant and the curve. Square the
differences, average them, and take the square root. This is the *typical error*. By hand, for the
differences 0.3, −0.1, and 0.2: the squares are 0.09, 0.01, and 0.04, their average is 0.0467, and the
root is 0.22.

The program calculates it twice: for the 20 plants that were used for the fit, and for 100,000 new
plants.

```python
import numpy as np
from scipy import stats

water = np.linspace(0, 1, 20)
growth = np.array(
    [1.76, 1.75, 2.21, 2.54, 2.86, 2.65, 2.53, 2.53, 3.04, 3.35]
    + [2.97, 2.53, 2.61, 3.36, 2.91, 2.29, 2.73, 2.33, 2.41, 2.35]
)
generator = np.random.default_rng(0)
new_water = np.tile(water, 5_000)
new_growth = 2 + 3 * new_water - 2.5 * new_water**2 + generator.normal(0, 0.3, 100_000)


def typical_error(curve, x, y):
    return np.sqrt(np.mean((y - curve(x)) ** 2))


print("degree  same plants  new plants")
curves = {}
for degree in range(8):
    curves[degree] = np.polynomial.Polynomial.fit(water, growth, degree)
    same = typical_error(curves[degree], water, growth)
    new = typical_error(curves[degree], new_water, new_growth)
    print(f"{degree:6} {same:12.3f} {new:11.3f}")
```

```text
degree  same plants  new plants
     0        0.419       0.398
     1        0.403       0.370
     2        0.258       0.325
     3        0.252       0.330
     4        0.252       0.330
     5        0.249       0.331
     6        0.248       0.332
     7        0.245       0.335
```

On the same plants, the error never grows with the degree. The most complicated curve wins. On new
plants, the degree 2 is best, and this is the true one.

```{figure} assets/model_selection_curves.svg
:alt: Left, 20 points for the growth from 1.75 to 3.4 cm against the water from 0 to 1 liter, with three curves. The straight line rises slightly and misses the hump in the middle. The curve of degree 2 is a smooth hill. The curve of degree 7 has two additional bends. Right, the typical error against the degree from 0 to 7. For the same plants, it falls from 0.42 to 0.25 and keeps falling slightly. For new plants, it falls from 0.40 to 0.32 at the degree 2 and then rises slowly to 0.34.

Left: three of the curves. Right: the error on the same and on new plants.
```

Usually, we do not have 100,000 new plants. The question of this guide is therefore: **can we find the
best degree from the 20 plants alone?**

### Exercises

1. Calculate the typical error for the differences 1, −1, 2, and 0.
2. Why can degree 3 never have a larger error than degree 2 on the same data?
3. Somebody shows you a model with the error 0 on 20 points. Are you impressed?

### Solutions

1. The squares are 1, 1, 4, and 0. Their average is $6/4 = 1.5$, and $\sqrt{1.5} \approx 1.22$.
2. A curve of degree 3 with $d = 0$ in $a + bx + cx^2 + dx^3$ *is* a curve of degree 2. So the best curve
   of degree 3 is at least as good as the best one of degree 2.
3. No. A curve of degree 19 goes through any 20 points with different $x$. The error 0 shows only that
   the model has enough parameters. Ask for its error on new data.

## 2. Likelihood: how well does a model fit?

**Goal.** You can calculate the log-likelihood of a model, and compare two models with it.

**You need** chapter 1: model, parameter, fitting.

**The idea.** A good model is one that is not surprised by the data. If a model says that the observed
data are almost impossible, it is a bad model. So we ask each model: *how probable are these data,
according to you?* The answer is the *likelihood* $L$.

**The example.** We toss a coin 100 times and get 60 heads. Two models compete:

- *Model A:* the coin is fair. Heads have the probability $p = 1/2$. Nothing was chosen to fit the data,
  so there are 0 parameters.
- *Model B:* the coin has some probability $p$ of heads, and we choose the one that fits best. This is 1
  parameter.

**The formula.** One toss gives heads with the probability $p$ and tails with $1 - p$. The tosses do not
influence each other, so the probabilities are multiplied. A certain series with $s$ heads in $n$ tosses
therefore has the probability $L = p^s (1 - p)^{n - s}$. This number is tiny. Its logarithm is easier to
handle. It is called the *log-likelihood*, and we write $\ell$ for it:

$$
\ell(p) = s \ln p + (n - s) \ln(1 - p) .
$$

The logarithm grows with its argument, so a larger $\ell$ still means a better fit. Here, $\ell$ is
negative, because the logarithm of a number below 1 is negative. So "larger" means closer to 0.

Which $p$ gives the largest $\ell$? It is the share of heads in the data, $p = s/n = 0.6$. This is no
surprise, and the figure shows it.

**By hand.**

- *Model A:* $\ell_A = 100 \ln 0.5 = 100 \cdot (-0.69315) = -69.315$.
- *Model B:* $\ell_B = 60 \ln 0.6 + 40 \ln 0.4 = 60 \cdot (-0.51083) + 40 \cdot (-0.91629) = -67.301$.

Model B fits better, by 2.014.

```{figure} assets/model_selection_likelihood.svg
:alt: Curve of the log-likelihood of 60 heads in 100 tosses against p from 0.4 to 0.8. It is a hill with its top at p = 0.6, marked as model B with -67.3. Model A is marked at p = 0.5 with -69.3, a little lower on the left slope.

The log-likelihood for 60 heads in 100 tosses. Model B stands on the top by construction.
```

```python
def coin_log_likelihood(heads, tosses, p):
    return heads * np.log(p) + (tosses - heads) * np.log(1 - p)


fair, fitted = coin_log_likelihood(60, 100, 0.5), coin_log_likelihood(60, 100, 0.6)
print(f"A: {fair:.3f}, B: {fitted:.3f}")
```

```text
A: -69.315, B: -67.301
```

**Measured values.** The growth of a plant is not heads or tails. It can be any number, such as 2.5317
cm. That it is *exactly* this number has the probability 0. So we cannot multiply probabilities here.

We use the *density* instead. This is a curve that is high where values are frequent and low where they
are rare. For each observation, we read the height of the curve, and we multiply these heights. The rest
stays the same: a better model gives a larger product.

The most common curve is the *normal distribution*, the bell curve. It needs two things:

- Where is its top? At the value that the model predicts.
- How wide is it? This is one more parameter, the *spread*. A wide curve means that large errors are
  normal.

Which spread fits best? It is the typical error of chapter 1.

Now write down the product of all heights, take the logarithm, and insert the best spread. Much cancels,
and only the errors remain. Let RSS be the sum of the squared differences between data and model. So
$\text{RSS} / n$ is the average square, which is the typical error *before* you take the root. The result
is

$$
\ell = -\frac{n}{2} \left( \ln \frac{2 \pi \cdot \text{RSS}}{n} + 1 \right) .
$$

You do not need to derive this formula. You only need to use it.

*By hand,* for the three differences of chapter 1, which are 0.3, −0.1, and 0.2: $n = 3$ and
$\text{RSS} = 0.09 + 0.01 + 0.04 = 0.14$. So $2 \pi \cdot 0.14 / 3 = 0.293$, and its logarithm is
$-1.227$. This gives $\ell = -1.5 \cdot (-1.227 + 1) = 0.34$.

Three facts matter later:

- A smaller error gives a larger $\ell$.
- $\ell$ can be positive here. The height of a curve is not a probability, and it can be larger than 1.
- The spread is a parameter too. So a straight line has 3 parameters: two for the line, and the spread.

### Exercises

1. Calculate $\ell_A$ and $\ell_B$ for 55 heads in 100 tosses. Use $\ln 0.5 = -0.69315$, $\ln 0.55 =
   -0.59784$, and $\ln 0.45 = -0.79851$.
2. Can model A ever have a larger $\ell$ than model B?
3. How many parameters has a curve of degree 2, including the spread?

### Solutions

1. $\ell_A = -69.315$. It does not depend on the number of heads. $\ell_B = 55 \cdot (-0.59784) + 45
   \cdot (-0.79851) = -32.881 - 35.933 = -68.814$. Now B is better by only 0.50.
2. No. B chooses the best $p$ of all, and $p = 1/2$ is one of the candidates. With exactly 50 heads, both
   are equal. This is exercise 2 of chapter 1 again.
3. Four: $a$, $b$, $c$, and the spread.

## 3. How much does a model gain by chance?

**Goal.** You can say how much a useless parameter improves the fit, and why this is an illusion.

**You need** chapters 1 and 2.

**The idea.** Suppose that the coin is really fair. Model A is then the truth. But 100 tosses rarely give
exactly 50 heads, and model B adjusts to each accident. So B fits better in almost every experiment,
although its parameter is useless. By how much, on average?

**Two questions.** For each possible number of heads, we calculate

- the *gain*: by how much is $\ell$ of B better than $\ell$ of A, on the data that B was fitted to?
- the *loss*: by how much is B worse than A on 100 **new** tosses, on average?

Then we average both over all numbers of heads, each with its probability.

**By hand, one case.** We got 60 heads, so B uses 0.6. The gain is 2.014, from chapter 2. New tosses of a
fair coin give 50 heads on average. For them, A has $100 \ln 0.5 = -69.315$, and B has $50 \ln 0.6 + 50
\ln 0.4 = -25.541 - 45.815 = -71.356$. So B loses 2.041. The larger the accident, the larger the apparent
gain, and the larger the real loss.

**All cases.** The probability of each number of heads is known: it is called the *binomial
distribution*. So the program needs no simulation. One detail: if a fitted $p$ were exactly 0 or 1, a
single other result would have the probability 0, and the loss would be infinite. So the program moves
$p$ a little away from both ends. For 100 tosses of a fair coin, this case practically never occurs.

```python
def average_gain_and_loss(p, tosses):
    heads = np.arange(tosses + 1)
    chance = stats.binom.pmf(heads, tosses, p)
    fitted = np.clip(heads / tosses, 0.5 / tosses, 1 - 0.5 / tosses)
    gain = coin_log_likelihood(heads, tosses, fitted) - coin_log_likelihood(heads, tosses, p)
    new_heads = tosses * p  # the average number in new tosses
    new_truth = coin_log_likelihood(new_heads, tosses, p)
    loss = new_truth - coin_log_likelihood(new_heads, tosses, fitted)
    return np.sum(chance * gain), np.sum(chance * loss)


for tosses in (100, 1_000):
    gain, loss = average_gain_and_loss(0.5, tosses)
    print(f"{tosses} tosses: gain on the same data {gain:.3f}, loss on new data {loss:.3f}")
```

```text
100 tosses: gain on the same data 0.503, loss on new data 0.508
1000 tosses: gain on the same data 0.500, loss on new data 0.501
```

**The result.** The useless parameter *seems* to improve $\ell$ by about 1/2. In truth, it makes the
forecast worse by about 1/2. Why do we add the two numbers? Because they lie on two sides of the same
value, the $\ell$ of the true model A. Look at the averages for 100 tosses:

| Average $\ell$ | On its own data | On new data |
| --- | --- | --- |
| Model A, the truth | −69.315 | −69.315 |
| Model B, fitted | −68.81 | −69.82 |

On its own data, B is 1/2 *above* A. On new data, it is 1/2 *below* A. If we see only the first number,
−68.81, and expect the same for new data, we are wrong by the whole distance: $69.82 - 68.81 = 1.01$. So
the fit flatters the model by about $1/2 + 1/2 = 1$.

This is not a special property of coins. Under general conditions and with enough data, **each fitted
parameter flatters the model by about 1** (Gelman and others describe this correction on page 172
{footcite:p}`gelman-2013`). If we want to know how well a model will predict, we have to subtract 1 for
each parameter.

### Exercises

1. With the program, calculate the gain and the loss for an unfair coin with $p = 0.6$ and 100 tosses.
   What do you notice?
2. A model with 5 useless parameters is compared with the true model. How much better does its $\ell$
   look, on average?
3. In one experiment, B gained 2.014. Is this more than chance usually gives?

### Solutions

1. `average_gain_and_loss(0.6, 100)` gives 0.503 and 0.508, the same as before. The result does not
   depend on the coin being fair.
2. About $5 \cdot 1/2 = 2.5$. On new data, it is worse by about 2.5.
3. Yes, it is four times the average of 0.5. But averages hide the large accidents. A fair coin gives a
   gain of 2.014 or more if it shows at least 60 or at most 40 heads. This happens in 5.7% of all
   experiments: rarely, but not never.

## 4. The AIC

**Goal.** You can calculate the AIC and choose a model with it.

**You need** chapters 2 and 3.

**The idea.** Chapter 3 tells us what to do: take the log-likelihood, and subtract 1 for each parameter.
The result estimates how well the model predicts new data.

**The formula.** Let $k$ be the number of parameters. By convention, everything is multiplied by $-2$:

$$
\text{AIC} = -2 \ell + 2 k .
$$

Because of the minus sign, **lower is better**. The part $2k$ is called the *penalty*. AIC stands for
*Akaike information criterion*, after the statistician who introduced it.

**By hand.** For 60 heads in 100 tosses:

| Model | $\ell$ | $k$ | $-2\ell$ | Penalty | AIC |
| --- | --- | --- | --- | --- | --- |
| A, fair | −69.315 | 0 | 138.629 | 0 | 138.629 |
| B, fitted | −67.301 | 1 | 134.602 | 2 | **136.602** |

AIC chooses model B. The gain of 2.014 is larger than the price of 1.

**Two scales.** In this guide, the *price* of a parameter is measured on the scale of $\ell$, as the
gain. For the AIC, it is 1. The *penalty* is the same thing on the scale of the criterion, where
everything is doubled. There, it is 2.

```python
def aic(log_likelihood, parameters):
    return -2 * log_likelihood + 2 * parameters


print(f"A: {aic(fair, 0):.3f}, B: {aic(fitted, 1):.3f}")
```

```text
A: 138.629, B: 136.602
```

**What it estimates.** The AIC does not ask which model is *true*. It asks which one will describe new
data better. A model that is a little wrong, but simple, can win this competition.

### Exercises

1. Calculate both AIC values for 55 heads. Use the results of chapter 2. Which model wins?
2. Model C has $\ell = -40$ and 3 parameters, model D has $\ell = -38.5$ and 5 parameters. Which one does
   the AIC choose?
3. For $x = 0, 1, \dots, 5$, we measured $y = 1, 2, 2, 4, 3, 5$. The best straight line has RSS = 1.905,
   and the best constant 10.833. Calculate both AIC values with the formula for measured values. Do not
   forget the spread.

### Solutions

1. A: 138.629. B: $2 \cdot 68.814 + 2 = 139.628$. Now A wins: 55 heads are no reason to give up the fair
   coin.
2. C: $80 + 6 = 86$. D: $77 + 10 = 87$. C wins, although D fits better.
3. *Line:* $2\pi \cdot 1.905 / 6 = 1.995$ and $\ln 1.995 = 0.691$. So $\ell = -3 \cdot 1.691 = -5.072$.
   With $k = 3$, the AIC is $10.14 + 6 = 16.14$. *Constant:* $2\pi \cdot 10.833 / 6 = 11.344$ and $\ln
   11.344 = 2.429$. So $\ell = -3 \cdot 3.429 = -10.286$. With $k = 2$, the AIC is $20.57 + 4 = 24.57$.
   The line wins clearly.

## 5. The BIC

**Goal.** You can calculate the BIC, and say how its question differs from that of the AIC.

**You need** chapters 2 to 4.

**The idea.** The AIC judges model B by its *best* $p$. But B did not know this $p$ before the tosses. It
only said: "there is some $p$, and I do not know which one". The BIC judges this whole statement. It
asks: *how probable are the data on average, over all values of $p$ that B allows?* This average is lower
than the best value, because most values of $p$ do not fit. On the scale of $\ell$, the difference is the
price of the parameter.

We follow this idea in four steps.

**Step 1: how well does A predict 60 heads?** For a fair coin, the binomial distribution of chapter 3
gives 60 heads in 100 tosses the probability 0.0108. In chapter 2, we looked at one series of tosses. Here,
we count all series with 60 heads together, which is easier. Their number is the same for every $p$. So it
cancels when we compare, and the price does not change.

**Step 2: how well does B predict them?** We treat all values of $p$ from 0 to 1 as equally plausible.
Then each number of heads, from 0 to 100, is equally probable. Here is the reason. You can toss a coin
with a computer: draw a random number from 0 to 1, and call it heads if it is below $p$. So 100 tosses
are 100 random numbers, and $p$ is one more random number of the same kind. The number of heads says how
many of them are below $p$, which is the place of $p$ among all 101 numbers. No place is special. So each
of the 101 results has the probability $1/101 = 0.0099$.

A predicted the 60 heads slightly better than B did: 0.0108 against 0.0099. With its best value, $p =
0.6$, B seemed to be much better: then 60 heads have the probability 0.081. But B also allowed 10 heads
and 95 heads, and it pays for this. Its average is only about 1/8 of its best value. On the scale of
$\ell$, this is a price of $\ln(0.0812 / 0.0099) = 2.10$.

**Step 3: where does $n$ come in?** The figure shows how well each $p$ fits 60% heads, for three numbers
of tosses. Only a narrow range of $p$ fits well. With four times as many tosses, this range is only half
as wide. In general, its width shrinks like $1 / \sqrt{n}$. The program below checks this.

```{figure} assets/model_selection_range.svg
:alt: Three hills over p from 0.4 to 0.8, all with the top 1 at p = 0.6, for 60 percent heads in 100, 400, and 1,600 tosses. Horizontal bars at the height one half show their widths: 0.115, 0.058, and 0.029. Each hill is half as wide as the one before.

Likelihood of each $p$, compared with the best one, for 60% heads. The bars show the range that reaches
at least half of the best likelihood.
```

The average over all $p$ is the area under the hill, because $p$ runs from 0 to 1, a base of the length 1. In
the figure, each hill is divided by its best value, so the area there is the average divided by the best
value. And the area is roughly the height times the width:

$$
\text{average likelihood} \approx \text{best likelihood} \cdot \frac{c}{\sqrt{n}} .
$$

The number $c$ depends on the shape of the hill, but not on $n$. So more tosses do not help B here: they
make the range of good values narrower, and the part of all $p$ that was useless grows.

**Step 4: take the logarithm.** A product becomes a sum, and $\ln \sqrt{n} = \frac{1}{2} \ln n$. So

$$
\ln(\text{average likelihood}) \approx \ell - \frac{1}{2} \ln n + \ln c .
$$

This is where the logarithm comes from: **it measures how much narrower the good range gets with more
data.** The BIC leaves out $\ln c$, because it does not grow with $n$. So the price of one parameter is
$\frac{1}{2} \ln n$.

**The formula.** With $k$ parameters, each one has its own narrow range, so the price is paid $k$ times.
Finally, everything is multiplied by $-2$, as for the AIC:

$$
\text{BIC} = -2 \ell + k \ln n .
$$

Again, **lower is better**. BIC stands for *Bayesian information criterion*.

**How good is the approximation?** For the coin, the computer can calculate the average over all $p$
almost exactly, with 100,000 values of $p$:

```python
all_p = (np.arange(100_000) + 0.5) / 100_000
print("tosses  good range  exact price  (ln n) / 2")
for tosses in (100, 400, 1_600, 10_000):
    heads = 0.6 * tosses
    best = coin_log_likelihood(heads, tosses, 0.6)
    compared = np.exp(coin_log_likelihood(heads, tosses, all_p) - best)  # 1 at the best p
    width = np.mean(compared >= 0.5)  # the part of all p that fits well
    price = -np.log(np.mean(compared))
    print(f"{tosses:6} {width:11.3f} {price:12.2f} {np.log(tosses) / 2:11.2f}")
```

```text
tosses  good range  exact price  (ln n) / 2
   100       0.115         2.10        2.30
   400       0.058         2.79        3.00
  1600       0.029         3.48        3.69
 10000       0.012         4.40        4.61
```

The BIC is a little too strict here, by 0.2 for each $n$. This is the $\ln c$ that it leaves out. The
difference stays the same, while the price grows. So it matters less and less. Remember what is not
exact:

- $c$ is left out, and "height times width" holds only for many observations.
- "All $p$ are equally plausible" was our choice. Another choice changes $c$, but not the part with $\ln
  n$.

Wagenmakers and Farrell describe the BIC as an approximation of this average on page 194
{footcite:p}`wagenmakers-2004`.

**The penalty in numbers.** On the scale of the criterion, one parameter costs:

| $n$ | 8 | 50 | 100 | 1,000 | 1,000,000 |
| --- | --- | --- | --- | --- | --- |
| AIC | 2 | 2 | 2 | 2 | 2 |
| BIC | 2.08 | 3.91 | 4.61 | 6.91 | 13.82 |

From 8 observations on, the BIC is stricter than the AIC. On the scale of $\ell$, the price is half of
these numbers: 1 for the AIC and $\frac{1}{2} \ln n$ for the BIC.

**What it estimates.** The average likelihood says how probable the data are if the model is true. So the
BIC belongs to the question: *if one of these models is the true one, which one is it?* Wagenmakers and
Farrell compare this with the question of the AIC on pages 194 and 195. Gelman and others call the name
misleading, and stress that the BIC is not made for judging predictions (page 175
{footcite:p}`gelman-2013`).

**By hand.** For 60 heads in 100 tosses, $\ln 100 = 4.605$:

- A: 138.629, as before, because A has no parameters.
- B: $134.6023 + 4.6052 = 139.208$.

**The BIC chooses A. The AIC chose B, for the same data.** Nobody has made a mistake. 60 heads are a
hint, but not a strong one. The AIC accepts it, and the BIC wants more. The exact average in step 2 agrees
with the BIC: there, A was also slightly better, with 0.0108 against 0.0099.

**Back to the plants.** Now we can answer the question of chapter 1, without any new plants:

```python
def bic(log_likelihood, parameters, observations):
    return -2 * log_likelihood + parameters * np.log(observations)


print(f"coin: A {bic(fair, 0, 100):.3f}, B {bic(fitted, 1, 100):.3f}")
print("degree  parameters  log-likelihood    AIC    BIC")
for degree, curve in curves.items():
    square = typical_error(curve, water, growth) ** 2  # RSS / n
    log_likelihood = -20 / 2 * (np.log(2 * np.pi * square) + 1)
    parameters = degree + 2  # the coefficients and the spread
    values = aic(log_likelihood, parameters), bic(log_likelihood, parameters, 20)
    print(f"{degree:6} {parameters:11} {log_likelihood:15.2f}", "{:6.2f} {:6.2f}".format(*values))
```

```text
coin: A 138.629, B 139.208
degree  parameters  log-likelihood    AIC    BIC
     0           2          -10.99  25.99  27.98
     1           3          -10.18  26.36  29.34
     2           4           -1.28  10.56  14.55
     3           5           -0.77  11.55  16.53
     4           6           -0.77  13.55  19.52
     5           7           -0.61  15.22  22.19
     6           8           -0.50  17.00  24.97
     7           9           -0.21  18.43  27.39
```

Both criteria have their lowest value at the degree 2, the true one, and the best one on new plants.

```{figure} assets/model_selection_plants.svg
:alt: AIC and BIC against the degree from 0 to 7. Both start near 26 and 28, stay there for the degree 1, and fall steeply to the lowest values at the degree 2, 10.56 and 14.55. Then both rise, the BIC faster, to 18.4 and 27.4 at the degree 7.

AIC and BIC of the curves for the plants. Both are lowest at the degree 2.
```

### Exercises

1. Model 1 has $\ell = 50$ and 1 parameter, model 2 has $\ell = 51.5$ and 2 parameters. There are 100
   observations. Calculate AIC and BIC. Who chooses what?
2. By how much must an additional parameter improve $\ell$, so that the BIC accepts it for $n = 100$? And
   the AIC?
3. For which numbers of heads in 100 tosses does each criterion choose the unfair coin? Use the program,
   or try a few numbers.
4. You toss the coin 400 times instead of 100 times. By how much does the price of the BIC on the scale
   of $\ell$ grow? Use $\ln 4 = 1.386$. How does the figure show this?

### Solutions

1. AIC: $-100 + 2 = -98$ and $-103 + 4 = -99$. It chooses model 2. BIC: $-100 + 4.6 = -95.4$ and $-103 +
   9.2 = -93.8$. It chooses model 1. Negative values are nothing special: lower is still better, and
   $-99$ is lower than $-98$.
2. The gain must be larger than the price on the scale of $\ell$. So BIC needs more than $4.605 / 2 =
   2.30$, and AIC more than 1.
3. AIC from 58 heads on, BIC from 61 on. For 57 heads, the gain is 0.983, just below 1. For 58, it is
   1.286. For 60, it is 2.014, below 2.30, and for 61, it is 2.440. Few heads are just as suspicious as
   many: AIC also chooses B for 42 heads or fewer, and BIC for 39 or fewer.
4. By $\frac{1}{2} \ln 400 - \frac{1}{2} \ln 100 = \frac{1}{2} \ln 4 = 0.69$. The good range is half as
   wide, so the average is half as large, and $\ln 2 = 0.69$.

## 6. Which one should you use?

**Goal.** You can choose a criterion for your problem and give a reason.

**You need** chapters 3, 4, and 5.

**The idea.** There are two ways to be wrong. You can *invent* an effect that does not exist, or you can
*overlook* one that does. No rule avoids both. A strict rule overlooks more, and a generous rule invents
more. The BIC is the strict one.

**The example.** We calculate for several coins how often each criterion chooses the fitted model B. And
we calculate the cost of both mistakes together: the average loss of the chosen model. The word *loss*
changes a little here. In chapter 3, it was for 100 new tosses and compared with the fair coin, which was
the truth. Now it is for *one* new toss, and compared with a model that knows the true $p$. As in chapter
3, all possible numbers of heads are weighted with their probability, so there is no randomness in the
table. The loss is multiplied by 1,000. Lower is better.

```python
def judge(p, tosses):
    heads = np.arange(tosses + 1)
    chance = stats.binom.pmf(heads, tosses, p)
    fitted = np.clip(heads / tosses, 0.5 / tosses, 1 - 0.5 / tosses)
    gain = coin_log_likelihood(heads, tosses, fitted)
    gain -= coin_log_likelihood(heads, tosses, 0.5)
    truth = coin_log_likelihood(p, 1, p)  # the average of one new toss
    loss_fair = truth - coin_log_likelihood(p, 1, 0.5)
    loss_fitted = truth - coin_log_likelihood(p, 1, fitted)
    for price in (1, np.log(tosses) / 2):  # AIC and BIC, on the scale of the gain
        choice = gain > price
        loss = np.where(choice, loss_fitted, loss_fair)
        yield np.sum(chance[choice]), 1_000 * np.sum(chance * loss)


print("true p  tosses    AIC takes B  BIC takes B    AIC loss  BIC loss")
coins = (0.5, 100), (0.5, 10_000), (0.52, 1_000), (0.55, 100), (0.55, 1_000), (0.6, 100)
for p, tosses in (*coins, (0.7, 1_000)):
    (often_a, loss_a), (often_b, loss_b) = judge(p, tosses)
    shares = f"{often_a:13.1%} {often_b:12.1%}"
    print(f"{p:6} {tosses:7} {shares} {loss_a:11.3f} {loss_b:9.3f}")
```

```text
true p  tosses    AIC takes B  BIC takes B    AIC loss  BIC loss
   0.5     100         13.3%         3.5%       2.668     1.125
   0.5   10000         15.9%         0.2%       0.029     0.001
  0.52    1000         44.1%         8.7%       0.714     0.883
  0.55     100         31.5%        13.5%       6.188     6.326
  0.55    1000         96.0%        70.6%       0.607     1.735
   0.6     100         69.7%        46.2%       8.822    13.460
   0.7    1000        100.0%       100.0%       0.501     0.501
```

Read the table line by line:

- **The coin is fair** ($p = 0.5$). Choosing B is always a mistake. The AIC makes it in 13% to 16% of the
  cases, and more data do not make it rarer. But each mistake costs less, because the fitted $p$ is
  closer to 0.5: the loss falls from 2.668 to 0.029. The BIC makes the mistake less often, and ever more
  rarely with more data. The BIC is better.
- **The effect is small, but real** ($p = 0.52$ or 0.55 with 1,000 tosses, or 0.6 with 100). Choosing A
  is a mistake. The AIC finds the effect much more often, and predicts better.
- **Small effect, few data** ($p = 0.55$, 100 tosses). Both often overlook it, and their losses are
  almost equal. Both losses are even larger than without any criterion: always taking A loses 5.01, and
  always taking B 5.08. The reason: the AIC takes B only from 58 heads on, or for 42 or fewer. Then the
  fitted $p$ is often too far from the true 0.55. With 58 or 59 heads, B is still better than A, but with 60
  or more, or with 42 or fewer, it is worse. Few data cannot answer the question, and a criterion does not
  change this.
- **The effect is large** ($p = 0.7$). Both always find it. The criterion does not matter.

```{figure} assets/model_selection_choice.svg
:alt: Two plots of how often the fitted model is chosen against the number of tosses from 20 to 10,000, on a logarithmic axis. Left, a fair coin: the AIC jumps between about 12 and 20 percent at first and then stays near 16, and the BIC falls from about 12 percent to almost 0. Right, a coin with p = 0.55: both start near 15 percent and rise to 100 percent, the AIC earlier. At 1,000 tosses, the AIC is at 96 and the BIC at 71 percent.

How often each criterion chooses the unfair coin. Left, this is a mistake. Right, it is correct. The
lines are uneven, because the number of heads is a whole number. The lower axis is logarithmic: each
step from 100 to 1,000 to 10,000 has the same length.
```

**A rule for practice:**

| Your question | Take |
| --- | --- |
| Which effects are real? I want a short, simple description | BIC |
| What will happen next? I want good predictions | AIC |
| Overlooking a weak effect would be dangerous | AIC |
| Showing an effect that does not exist would be embarrassing | BIC |

If both choose the same model, there is nothing to decide. If they disagree, say so in your report. This
is useful information: the data do not decide clearly.

**No criterion is always better.** Studies that prefer the BIC usually assume that a simple, true model
is in the list. Studies that prefer the AIC usually assume that reality is more complicated than all
models (Wagenmakers and Farrell, page 195 {footcite:p}`wagenmakers-2004`). Ask yourself which of the two
describes your problem. And choose the criterion *before* you see the results. Otherwise, you will choose
the one that says what you like.

### Exercises

1. A coin was tossed 1,000 times, with 530 heads. Model A has $\ell = -693.147$, model B has $\ell =
   -691.346$. What do AIC and BIC choose? What do you write in your report?
2. A hospital looks for early signs of a dangerous side effect. Which criterion fits better?
3. Why does the AIC not improve for a fair coin if you toss it more often?

### Solutions

1. AIC: A 1386.29, B $1382.69 + 2 = 1384.69$. It chooses B. BIC: A 1386.29, B $1382.69 + 6.91 = 1389.60$.
   It chooses A. Report: "There is a weak hint that the coin is unfair. The two criteria disagree, so we
   need more tosses."
2. The AIC. Overlooking the effect is worse than a false alarm, which a second study can correct. It is
   still a weak tool for such an important question.
3. Chapter 3 showed that the *average* gain by chance stays at about 1/2. In fact, not only the average,
   but also the share of small and large gains hardly changes with the number of tosses. A gain above 1
   has a probability of 13% for 100 tosses, 15% for 1,000, and 16% for 10,000. The price of the AIC stays
   at 1, so the mistake stays equally frequent. The price of the BIC grows, so fewer and fewer accidents
   reach it.

## 7. What both criteria cannot tell you

**Goal.** You can name the limits, and recognize results that you should not trust.

**You need** chapters 1 to 6.

**The idea.** A criterion compares the models that you give it, for the data that you have. Everything
else is your job.

- **The best model can still be bad.** If you compare only the constant and the straight line for the
  plants, one of them wins. Both are wrong. Always look at a plot of the data and the model.
- **The number itself means nothing.** An AIC of 10 is neither good nor bad. Only differences count, and
  only for the same observations of the same quantity. The [theory page on Akaike
  weights](../probability/akaike_weights.md) lists such mistakes.
- **A criterion can be wrong.** In the table of chapter 5, the AIC prefers the degree 0 to the degree 1
  (25.99 against 26.36). On new plants, the degree 1 is better (0.370 against 0.398). One sample of 20
  plants is not enough for a small difference.
- **Few observations for each parameter.** Then the AIC is too generous. Wagenmakers and Farrell
  recommend a corrected form, the *AICc*, if $n / k$ is below 40 (page 193
  {footcite:p}`wagenmakers-2004`):

$$
\text{AICc} = \text{AIC} + \frac{2 k (k + 1)}{n - k - 1} .
$$

- **$n$ counts independent observations.** If you measure a temperature every second, 1,000 values tell
  you much less than 1,000 different days. With the wrong $n$, the BIC is wrong, and the likelihood too.
- **Many models.** If you compare hundreds of models, one of them will win by luck. Check the winner with
  new data.
- **Models of different kinds.** A straight line is a special case of a curve of degree 2: set $c = 0$.
  In the same way, the fair coin is a special case of model B. All comparisons in this guide are of this
  kind. But you could also compare $a + bx$ with $a + b \ln x$. Neither of these is a special case of
  the other. This is allowed, but the criteria are less reliable then (Brechmann and Schepsmeier, page 14
  {footcite:p}`brechmann-2013`).
- **Models with prior knowledge.** The price per parameter assumes that each parameter can move freely.
  Sometimes it cannot. Suppose that you know from earlier studies that $p$ is close to 0.5, and your
  model pulls $p$ there. Then it cannot follow every accident, and it deserves a lower price than a free
  parameter. Counting parameters no longer works, and other methods are needed (Gelman and others, page
  172 {footcite:p}`gelman-2013`).

**By hand.** For the plants with the degree 7, $k = 9$ and $n = 20$. The correction is $2 \cdot 9 \cdot
10 / (20 - 10) = 18$. So the AICc is $18.43 + 18 = 36.43$: this model is much worse than the AIC says.
For the degree 2, $k = 4$, and the correction is only $2 \cdot 4 \cdot 5 / 15 = 2.67$.

Did we make a mistake in chapter 5, when we used the AIC? There, $n / k = 20 / 4 = 5$ for the degree 2,
far below 40. So the AICc is the better choice. It selects the same curve: 13.23 for the degree 2, and
15.83 for the next best one, the degree 3.

### Exercises

1. Calculate the AICc for the degree 1: the AIC is 26.36 and $k = 3$.
2. Model 1 was fitted to 100 days. Model 2 needs the temperature, which is missing on 10 days, so it was
   fitted to 90 days. Model 2 has the lower AIC. What is wrong?
3. What happens to the correction of the AICc if $n$ becomes very large?

### Solutions

1. $2 \cdot 3 \cdot 4 / (20 - 4) = 1.5$, so the AICc is 27.86.
2. The log-likelihood is a sum with one term for each day. The two sums have a different number of terms,
   so their difference does not only show which model is better. It also shows what the 10 additional
   days contribute, and this can be positive or negative. Fit both models to the same 90 days, and
   compare again.
3. It goes to 0, because $n$ is in the denominator. So with many observations, AICc and AIC are
   practically equal, and you can use the AICc everywhere. There is one exception: it needs $n > k + 1$.
   For $n = k + 1$, you would divide by 0, and for fewer observations, the correction is negative and
   makes no sense.

## 8. From the criteria to Axilentra

**Goal.** You can say how clear a decision is, and find the criteria in two functions of Axilentra.

**You need** chapters 4 to 6.

**How clear is the decision?** The winner can be far ahead, or just by a hair. The function
`akaike_weights` turns the values of a criterion into shares that add up to 1.

*Where do the shares come from?* We undo the steps of chapter 4. The criterion is a log-likelihood with a
price, multiplied by $-2$. So divide it by $-2$, and remove the logarithm with the power of $e$. For the
AIC, this gives

$$
e^{-\text{AIC} / 2} = e^{\ell - k} = L \cdot e^{-k} ,
$$

the likelihood, reduced by a fair discount for each parameter. Each model gets its part of the sum of
these numbers. Suppose that there are two models, and the second value is larger by $\Delta$. Divide the
numerator and the denominator of the fraction by the numerator. Then the share of the first model is

$$
w = \frac{e^{-\text{AIC}_1 / 2}}{e^{-\text{AIC}_1 / 2} + e^{-\text{AIC}_2 / 2}} = \frac{1}{1 + e^{-\Delta / 2}} .
$$

Only the difference $\Delta$ is left, as chapter 7 demands.

*By hand:* for the coin with 60 heads, the AIC values differ by $138.629 - 136.602 = 2.027$. So model B
gets $1 / (1 + e^{-1.0135}) = 1 / (1 + 0.363) = 0.73$.

```python
from axilentra.probability import akaike_weights

print("AIC, A and B:", akaike_weights([aic(fair, 0), aic(fitted, 1)]).round(2))
print("BIC, A and B:", akaike_weights([bic(fair, 0, 100), bic(fitted, 1, 100)]).round(2))
```

```text
AIC, A and B: [0.27 0.73]
BIC, A and B: [0.57 0.43]
```

Each criterion has a winner, but none is sure.

*How to read 0.73.* Divide the shares: $0.73 / 0.27 = 2.7$. After the price, the data speak 2.7 times as
strongly for B as for A. This is a weak preference. Between *these two* models, B has the better chance
of predicting new data best.

*What it is not.* It is not a probability of 73% that the coin is unfair. The AIC never asked which model
is true. The share also depends on your list: with a third model, all shares change. The BIC shares are
closer to such a probability, because the BIC asks for the true model. But they hold only if one of the
listed models is true, and if both were equally plausible before the tosses. The [theory
page](../probability/akaike_weights.md) explains more.

**A function that uses a criterion for you.** The function `vine_copula` describes how several variables
are related. Do not worry if you do not know this method. Here, only one thing matters: for each pair of
variables, it tries seven formulas, and the argument `criterion` decides which one wins. With `"bic"`,
the default, it shows few relations that do not exist. With `"aic"`, it overlooks fewer. This is exactly
the choice of chapter 6.

The call in the next program has these arguments:

- `table` contains the data: one row for each day, and one column for each variable.
- `[[0.5, 0.5, 0.5]]` is a point at which the function calculates a density. This argument cannot be left
  out. We do not use the density here, so a single point in the middle is enough.
- `[0, 1, 2]` is the order in which the function connects the columns. It counts from 0.
- `criterion` is the rule for the choice.

The result contains $\ell$ and $k$ of the whole model, so you can calculate both criteria yourself. It
also contains a list of all pairs. A pair without a relation has no parameters. So the condition `if
pair.parameters` keeps only the pairs for which the function has found a relation.

```python
from axilentra.probability import vine_copula

generator = np.random.default_rng(3)
temperature = generator.normal(size=200)
visitors = temperature + generator.normal(size=200)
noise = generator.normal(size=200)
table = np.column_stack([temperature, visitors, noise])
for criterion in ("bic", "aic"):
    model = vine_copula(table, [[0.5, 0.5, 0.5]], [0, 1, 2], criterion=criterion)
    log_likelihood, parameters = model.log_likelihood, model.parameter_count
    values = aic(log_likelihood, parameters), bic(log_likelihood, parameters, 200)
    print(f"{criterion}: parameters {parameters}, AIC {values[0]:.1f}, BIC {values[1]:.1f}")
    print("    related:", [pair.variables for pair in model.pairs if pair.parameters])
```

```text
bic: parameters 1, AIC -151.2, BIC -147.9
    related: [(0, 1)]
aic: parameters 2, AIC -152.4, BIC -145.8
    related: [(0, 1), (1, 2)]
```

The temperature (column 0) influences the visitors (column 1). The noise (column 2) has nothing to do
with either of them. With both criteria, the function finds the real relation. With `"aic"`, it also
shows one between the visitors and the noise, which does not exist. This is the mistake from chapter 6,
and it does not happen in every sample. You also see that each model is the better one by its own
criterion.

The [theory page of the vine copula](../probability/vine_copula.md) shows when to choose which criterion
there. If you want to learn the method itself, read the guide [Vine copulas, step by
step](vine_copulas.md). The advanced notebook of the tutorial [Risks that come
together](../../tutorials/tutorial-20-dependent-risks.md) uses it with real questions.

### Exercises

1. Two models have the BIC values 300 and 306. Which share does the better one get? Use $e^{-3} =
   0.0498$.
2. You pass the log-likelihoods $-100$ and $-95$ to `akaike_weights` by mistake. Which model gets the
   larger share, and why is this wrong?

### Solutions

1. $\Delta = 6$, so $w = 1 / (1 + 0.0498) = 0.953$.
2. The function prefers *lower* values, so $-100$ gets the larger share. But for a log-likelihood, larger
   is better. The worse model wins, and there is no error message.

## 9. A complete problem

**Goal.** You can do all steps alone.

**You need** all chapters.

**The problem.** In a board game, a die seems to show the six too often. You roll it 100 times and get 25
sixes. Is the die fair?

### Exercises

1. Write down two models, with their parameters.
2. Calculate both log-likelihoods. Use $\ln(1/6) = -1.79176$, $\ln(5/6) = -0.18232$, $\ln 0.25 =
   -1.38629$, and $\ln 0.75 = -0.28768$.
3. Calculate AIC and BIC. What does each one choose?
4. Calculate the shares of both models for each criterion.
5. Write a conclusion of two or three sentences.

### Solutions

1. Model A: a six has the probability $1/6$, with no parameter. Model B: a six has an unknown probability
   $p$, with one parameter. The best value is $25/100 = 0.25$.
2. There are 25 sixes and 75 other results. A: $25 \cdot (-1.79176) + 75 \cdot (-0.18232) = -44.794 -
   13.674 = -58.468$. B: $25 \cdot (-1.38629) + 75 \cdot (-0.28768) = -34.6573 - 21.5760 = -56.233$; with
   more digits, it is $-56.234$.
3. AIC: A 116.94, B $112.47 + 2 = 114.47$. It chooses B. BIC: A 116.94, B $112.47 + 4.61 = 117.07$. It
   chooses A, by a hair.
4. AIC: the difference is 2.47, so B gets $1 / (1 + e^{-1.235}) = 0.77$ and A 0.23. BIC: the difference
   is 0.14, so A gets 0.52 and B 0.48.
5. For example: "The die shows more sixes than expected, 25 instead of about 17. The AIC prefers an
   unfair die, and the BIC cannot decide. This is a reason for suspicion, but not enough to accuse
   anybody. We should roll it 1,000 times."

This program checks the calculation:

```python
fair, fitted = coin_log_likelihood(25, 100, 1 / 6), coin_log_likelihood(25, 100, 0.25)
print(f"log-likelihood: {fair:.3f} {fitted:.3f}")
for name, values in (
    ("AIC", [aic(fair, 0), aic(fitted, 1)]),
    ("BIC", [bic(fair, 0, 100), bic(fitted, 1, 100)]),
):
    print(name, np.round(values, 2), "shares", akaike_weights(values).round(2))
```

```text
log-likelihood: -58.468 -56.234
AIC [116.94 114.47] shares [0.23 0.77]
BIC [116.94 117.07] shares [0.52 0.48]
```

## References and Further Reading

The figures in this guide are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/guides/assets/model_selection_criteria.py).

- Wagenmakers and Farrell explain AIC, BIC, and the shares on five pages. This is a good next text after
  this guide.
- Hoeting and others give the formula with $\ln n$ as an approximation of the average likelihood on page
  388 {footcite:p}`hoeting-1999`. Their formula (13) lacks the
  factor 1/2, so do not be surprised if you compare.
- Gelman and others discuss in chapter 7 how to judge predictions, and criticize simple criteria. It is a
  book for readers with knowledge of Bayesian statistics.
- Brechmann and Schepsmeier use both criteria for choosing copulas.

```{footbibliography}
```
