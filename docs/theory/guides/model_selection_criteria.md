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
def coin_likelihood(heads, tosses, p):
    return heads * np.log(p) + (tosses - heads) * np.log(1 - p)


print(f"A: {coin_likelihood(60, 100, 0.5):.3f}, B: {coin_likelihood(60, 100, 0.6):.3f}")
```

```text
A: -69.315, B: -67.301
```

**Measured values.** The growth of a plant is not heads or tails. It can be any number, and a single
exact number has the probability 0. For such data, we use the *density* instead: a curve that says where
values are frequent. The most common one is the *normal distribution*, the bell curve. Its top is at the
value that the model predicts, and its width is one more parameter, the *spread*. The best spread is the
typical error of chapter 1.

If we insert this into the logarithm of the product of all densities, much cancels, and only the errors
remain. Let RSS be the sum of the squared differences between data and model. Then

$$
\ell = -\frac{n}{2} \left( \ln \frac{2 \pi \cdot \text{RSS}}{n} + 1 \right) .
$$

You do not need to derive this formula. Two facts matter. A smaller error gives a larger $\ell$. And the
spread is a parameter too, so a straight line has 3 parameters: two for the line, and the spread. A
density can be larger than 1, so $\ell$ can be positive here.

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
    gain = coin_likelihood(heads, tosses, fitted) - coin_likelihood(heads, tosses, p)
    new_heads = tosses * p  # the average number in new tosses
    loss = coin_likelihood(new_heads, tosses, p) - coin_likelihood(new_heads, tosses, fitted)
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
forecast worse by about 1/2. So the fit flatters the model by about $1/2 + 1/2 = 1$.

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
3. Yes, it is four times the average of 0.5. But averages hide the large accidents. In chapter 6, we
   calculate how often chance gives such a gain.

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

```python
def aic(likelihood, parameters):
    return -2 * likelihood + 2 * parameters


fair, fitted = coin_likelihood(60, 100, 0.5), coin_likelihood(60, 100, 0.6)
print(f"A: {aic(fair, 0):.3f}, B: {aic(fitted, 1):.3f}")
```

```text
A: 138.629, B: 136.602
```

**What it estimates.** Look at the two numbers that we compare: the AIC does not ask which model is
*true*. It asks which one will describe new data better. A model that is a little wrong, but simple, can
win this competition.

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

**You need** chapters 2 and 4.

**The idea.** The price of the AIC is always the same, for 20 observations and for a million. But with a
million observations, a real effect shows itself very clearly. So we can demand stronger evidence when we
have more data. The BIC does this: its price for a parameter grows with the number of observations.

**The formula.** For $n$ observations,

$$
\text{BIC} = -2 \ell + k \ln n .
$$

Again, **lower is better**. BIC stands for *Bayesian information criterion*. The price of one parameter
is:

| $n$ | 8 | 50 | 100 | 1,000 | 1,000,000 |
| --- | --- | --- | --- | --- | --- |
| AIC | 2 | 2 | 2 | 2 | 2 |
| BIC | 2.08 | 3.91 | 4.61 | 6.91 | 13.82 |

From 8 observations on, the BIC is stricter than the AIC.

**What it estimates.** The BIC belongs to another question: *if one of these models is the true one,
which one is it?* It is an approximation, and its derivation needs more mathematics than this guide uses.
Wagenmakers and Farrell compare the two questions on pages 194 and 195 {footcite:p}`wagenmakers-2004`.
Gelman and others call the name misleading, and stress that the BIC is not made for judging predictions
(page 175 {footcite:p}`gelman-2013`).

**By hand.** For 60 heads in 100 tosses, $\ln 100 = 4.605$:

- A: 138.629, as before, because A has no parameters.
- B: $134.6023 + 4.6052 = 139.208$.

**The BIC chooses A. The AIC chose B, for the same data.** Nobody has made a mistake. 60 heads are a
hint, but not a strong one. The AIC accepts it, and the BIC wants more.

**Back to the plants.** Now we can answer the question of chapter 1, without any new plants:

```python
def bic(likelihood, parameters, observations):
    return -2 * likelihood + parameters * np.log(observations)


print(f"coin: A {bic(fair, 0, 100):.3f}, B {bic(fitted, 1, 100):.3f}")
print("degree  parameters  likelihood    AIC    BIC")
for degree, curve in curves.items():
    square = typical_error(curve, water, growth) ** 2  # RSS / n
    likelihood = -20 / 2 * (np.log(2 * np.pi * square) + 1)
    parameters = degree + 2  # the coefficients and the spread
    values = aic(likelihood, parameters), bic(likelihood, parameters, 20)
    print(f"{degree:6} {parameters:11} {likelihood:11.2f} {values[0]:6.2f} {values[1]:6.2f}")
```

```text
coin: A 138.629, B 139.208
degree  parameters  likelihood    AIC    BIC
     0           2      -10.99  25.99  27.98
     1           3      -10.18  26.36  29.34
     2           4       -1.28  10.56  14.55
     3           5       -0.77  11.55  16.53
     4           6       -0.77  13.55  19.52
     5           7       -0.61  15.22  22.19
     6           8       -0.50  17.00  24.97
     7           9       -0.21  18.43  27.39
```

Both criteria have their lowest value at the degree 2, the true one, and the best one on new plants.

```{figure} assets/model_selection_plants.svg
:alt: AIC and BIC against the degree from 0 to 7. Both start near 26 and 28, stay there for the degree 1, and fall steeply to the lowest values at the degree 2, 10.6 and 14.5. Then both rise, the BIC faster, to 18.4 and 27.4 at the degree 7.

AIC and BIC of the curves for the plants. Both are lowest at the degree 2.
```

### Exercises

1. Model 1 has $\ell = 50$ and 1 parameter, model 2 has $\ell = 51.5$ and 2 parameters. There are 100
   observations. Calculate AIC and BIC. Who chooses what?
2. By how much must an additional parameter improve $\ell$, so that the BIC accepts it for $n = 100$? And
   the AIC?
3. From how many heads in 100 tosses on does each criterion choose the unfair coin? Use the program, or
   try a few numbers.

### Solutions

1. AIC: $-100 + 2 = -98$ and $-103 + 4 = -99$. It chooses model 2. BIC: $-100 + 4.6 = -95.4$ and $-103 +
   9.2 = -93.8$. It chooses model 1. Negative values are nothing special: lower is still better, and
   $-99$ is lower than $-98$.
2. The gain times 2 must be larger than the price. So BIC needs more than $4.605 / 2 = 2.30$, and AIC
   more than 1.
3. AIC from 58 heads on, BIC from 61 on. For 57 heads, the gain is 0.983, just below 1. For 58, it is
   1.286. For 60, it is 2.014, below 2.30, and for 61, it is 2.440.

## 6. Which one should you use?

**Goal.** You can choose a criterion for your problem and give a reason.

**You need** chapters 3, 4, and 5.

**The idea.** There are two ways to be wrong. You can *invent* an effect that does not exist, or you can
*overlook* one that does. No rule avoids both. A strict rule overlooks more, and a generous rule invents
more. The BIC is the strict one.

**The example.** We calculate for several coins how often each criterion chooses the fitted model B. And
we calculate the price of both mistakes together: the average loss of the chosen model on one new toss,
compared with a model that knows the true $p$. As in chapter 3, all possible numbers of heads are
weighted with their probability, so there is no randomness in the table. The loss is multiplied by 1,000.
Lower is better.

```python
def judge(p, tosses):
    heads = np.arange(tosses + 1)
    chance = stats.binom.pmf(heads, tosses, p)
    fitted = np.clip(heads / tosses, 0.5 / tosses, 1 - 0.5 / tosses)
    gain = coin_likelihood(heads, tosses, fitted) - coin_likelihood(heads, tosses, 0.5)
    truth = coin_likelihood(p, 1, p)  # the average of one new toss
    loss_fair = truth - coin_likelihood(p, 1, 0.5)
    loss_fitted = truth - coin_likelihood(p, 1, fitted)
    for price in (1, np.log(tosses) / 2):  # AIC and BIC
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
  cases, and more data do not help. The BIC makes it less often, and ever more rarely with more data. The
  BIC is better.
- **The effect is small, but real** ($p = 0.52$ or 0.55 with 1,000 tosses, or 0.6 with 100). Choosing A
  is a mistake. The AIC finds the effect much more often, and predicts better.
- **Small effect, few data** ($p = 0.55$, 100 tosses). Both often overlook it, and their losses are
  almost equal.
- **The effect is large** ($p = 0.7$). Both always find it. The criterion does not matter.

```{figure} assets/model_selection_choice.svg
:alt: Two plots of how often the fitted model is chosen against the number of tosses from 20 to 10,000, on a logarithmic axis. Left, a fair coin: the AIC jumps between about 12 and 20 percent at first and then stays near 16, and the BIC falls from about 12 percent to almost 0. Right, a coin with p = 0.55: both start near 15 percent and rise to 100 percent, the AIC earlier. At 1,000 tosses, the AIC is at 96 and the BIC at 71 percent.

How often each criterion chooses the unfair coin. Left, this is a mistake. Right, it is correct. The
lines are uneven, because the number of heads is a whole number.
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
3. The gain by chance stays at about 1/2 for any number of tosses, as chapter 3 showed, and the price
   stays at 1. So the share of accidents that are larger than the price stays the same too. The price of
   the BIC grows, so fewer and fewer accidents reach it.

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
- **Models of different kinds.** Often, one model is a special case of another one, as a line is a curve
  with $c = 0$. You may also compare models without this property, but then the criteria are less
  reliable (Brechmann and Schepsmeier, page 14 {footcite:p}`brechmann-2013`).
- **Models with prior knowledge.** In some models, the parameters cannot move freely, because knowledge
  from outside limits them. Then the number of parameters is a bad measure of the freedom of the model,
  and other methods are needed (Gelman and others, page 172 {footcite:p}`gelman-2013`).

**By hand.** For the plants with the degree 7, $k = 9$ and $n = 20$. The correction is $2 \cdot 9 \cdot
10 / (20 - 10) = 18$. So the AICc is $18.43 + 18 = 36.43$: this model is much worse than the AIC says.
For the degree 2, $k = 4$, and the correction is only $2 \cdot 4 \cdot 5 / 15 = 2.67$.

### Exercises

1. Calculate the AICc for the degree 1: the AIC is 26.36 and $k = 3$.
2. Model 1 was fitted to 100 days. Model 2 needs the temperature, which is missing on 10 days, so it was
   fitted to 90 days. Model 2 has the lower AIC. What is wrong?
3. What happens to the correction of the AICc if $n$ becomes very large?

### Solutions

1. $2 \cdot 3 \cdot 4 / (20 - 4) = 1.5$, so the AICc is 27.86.
2. The log-likelihood is a sum over the days. With fewer days, it is smaller in size, whatever the model.
   Fit both models to the same 90 days, and compare again.
3. It goes to 0, because $n$ is in the denominator. So you can always use the AICc instead of the AIC.

## 8. From the criteria to Axilentra

**Goal.** You can say how clear a decision is, and find the criteria in two functions of Axilentra.

**You need** chapters 4 to 6.

**How clear is the decision?** The winner can be far ahead, or just by a hair. The function
`akaike_weights` turns the values of a criterion into shares that add up to 1. For two models, the
formula is simple. If the second value is larger by $\Delta$, then the first model gets the share

$$
w = \frac{1}{1 + e^{-\Delta / 2}} .
$$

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

Each criterion has a winner, but none is sure. The [theory page](../probability/akaike_weights.md)
explains what these shares mean, and what they do not mean.

**A function that uses a criterion for you.** The function `vine_copula` describes how several variables
are related. Do not worry if you do not know this method. Here, only one thing matters: for each pair of
variables, it tries seven formulas, and the argument `criterion` decides which one wins. With `"bic"`,
the default, it shows few relations that do not exist. With `"aic"`, it overlooks fewer. This is exactly
the choice of chapter 6.

The result contains $\ell$ and $k$ of the whole model, so you can calculate both criteria yourself:

```python
from axilentra.probability import vine_copula

generator = np.random.default_rng(3)
temperature = generator.normal(size=200)
visitors = temperature + generator.normal(size=200)
noise = generator.normal(size=200)
table = np.column_stack([temperature, visitors, noise])
for criterion in ("bic", "aic"):
    model = vine_copula(table, [[0.5, 0.5, 0.5]], [0, 1, 2], criterion=criterion)
    likelihood, parameters = model.log_likelihood, model.parameter_count
    values = aic(likelihood, parameters), bic(likelihood, parameters, len(table))
    print(f"{criterion}: {parameters} parameters, AIC {values[0]:.1f}, BIC {values[1]:.1f}")
    print("    related:", [pair.variables for pair in model.pairs if pair.parameters])
```

```text
bic: 1 parameters, AIC -151.2, BIC -147.9
    related: [(0, 1)]
aic: 2 parameters, AIC -152.4, BIC -145.8
    related: [(0, 1), (1, 2)]
```

The temperature (column 0) influences the visitors (column 1). The noise (column 2) has nothing to do
with either of them. With both criteria, the function finds the real relation. With `"aic"`, it also
shows one between the visitors and the noise, which does not exist. This is the mistake from chapter 6,
and it does not happen in every sample. You also see that each model is the better one by its own
criterion.

The [theory page of the vine copula](../probability/vine_copula.md) shows when to choose which criterion
there. If you want to learn the method itself, read the guide [Vine copulas, step by
step](vine_copulas.md).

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
fair, fitted = coin_likelihood(25, 100, 1 / 6), coin_likelihood(25, 100, 0.25)
print(f"likelihood: {fair:.3f} {fitted:.3f}")
for name, values in (
    ("AIC", [aic(fair, 0), aic(fitted, 1)]),
    ("BIC", [bic(fair, 0, 100), bic(fitted, 1, 100)]),
):
    print(name, np.round(values, 2), "shares", akaike_weights(values).round(2))
```

```text
likelihood: -58.468 -56.234
AIC [116.94 114.47] shares [0.23 0.77]
BIC [116.94 117.07] shares [0.52 0.48]
```

## References and Further Reading

The figures in this guide are drawn by a [script that draws
them](https://github.com/MateuszBala/axilentra/blob/main/docs/theory/guides/assets/model_selection_criteria.py).

- Wagenmakers and Farrell explain AIC, BIC, and the shares on five pages. This is a good next text after
  this guide.
- Gelman and others discuss in chapter 7 how to judge predictions, and criticize simple criteria. It is a
  book for readers with knowledge of Bayesian statistics.
- Brechmann and Schepsmeier use both criteria for choosing copulas.

```{footbibliography}
```
