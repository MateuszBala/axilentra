# Glossary

Terms used in the user guide, theory pages, roadmap, and implementation checklist:

```{glossary}
:sorted:

adapter
    An Axilentra wrapper that delegates a method to an external library and
    translates between the external interface and Axilentra's interface.

ADAPTER?
    A catalog label identifying an unverified candidate external library.
    It does not mean that an adapter exists.

AUDIT
    A catalog label used when no implementation candidate was assigned or the
    entry needs to be reconstructed before a decision can be made.

backend
    The implementation used to execute a method. In Axilentra's design, this
    can be a native implementation or a route through an adapter.

belief
    In the Dempster–Shafer theory, the part of the evidence that points to a set of outcomes and to
    nothing outside it. See
    [Dempster–Shafer combination](theory/probability/dempster_shafer_combination.md) and
    {term}`plausibility`.

catalog entry
    A planned method, variant, or item to audit in the implementation
    checklist. `C` IDs identify entries from the original catalog and `E`
    IDs identify extensions. An entry is not necessarily a distinct or
    implemented algorithm.

characteristic function
    A function that contains the same information about a distribution as its density. It can have a
    simple formula when the density has none. See
    [stable distribution](theory/probability/stable_distribution.md).

confidence interval
    A range computed from data by a procedure that contains the true value in a chosen share
    of all repetitions, for example 95%. See
    [interval intersection](theory/probability/interval_intersection.md).

conflict
    In the Dempster–Shafer theory, the part of the evidence that is removed because the sources
    contradict each other. It does not measure how much they disagree. See
    [Dempster–Shafer combination](theory/probability/dempster_shafer_combination.md).

copula
    The function that describes how several variables belong together, without saying anything about
    each variable alone. It uses the position of a value within its variable instead of the value.
    Compare the [empirical copula](theory/probability/empirical_copula.md), which counts, and the
    [vine copula](theory/probability/vine_copula.md), which is a model.

cumulant
    A number that describes a distribution, like a moment. The first two are the
    mean and the variance. The cumulants of independent quantities add up.
    See [cumulants](theory/statistics/cumulant.md).

degrees of freedom
    A number that sets how heavy the tails of Student's t-distribution are: fewer degrees mean
    heavier tails. It does not have to be a whole number. See
    [Student's t-distribution](theory/probability/student_t_distribution.md).

density
    A curve that shows where the values of a quantity are frequent. The area below it
    between two numbers is the probability of a value between them. See
    [kernel density estimation](theory/statistics/kernel_density.md).

discounting
    In the Dempster–Shafer theory, moving a part of the mass of a source to the set of all
    outcomes, because the source could be useless. See
    [Dempster–Shafer combination](theory/probability/dempster_shafer_combination.md).

divergent draw
divergent step
    In a sampler that moves with the slope of the density, a step whose calculation failed. Even a few
    of them can mean that a part of the distribution is missing in the draws. See
    [Bayesian sampling, step by step](theory/guides/bayesian_sampling.md#divergent-steps-and-the-funnel).

dtype
    The data type of the elements in an array, such as `float32` or
    `float64`. It is separate from the shape of the array.

effective sample size
    The number of independent draws that would give the same accuracy as the dependent draws of a
    {term}`Markov chain`. It is usually smaller than the number of draws. See
    [Bayesian sampling, step by step](theory/guides/bayesian_sampling.md#markov-chains).

empirical distribution function
    For each number, the share of the values of a sample that are at most as large. See
    [Kolmogorov–Smirnov distance](theory/statistics/kolmogorov_smirnov_distance.md).

evidence
    In the Dempster–Shafer theory and in ordinary language, information that supports one or
    several answers. In Bayesian statistics, the probability of the data under a model, averaged
    over all values of its parameters. It is not the largest likelihood. See
    [Bayesian model averaging](theory/probability/bayesian_model_averaging.md).

evidence lower bound
    A score for an approximation of a {term}`posterior distribution`. It can be calculated without the
    exact answer, and the best approximation has the largest one. See
    [Variational inference, step by step](theory/guides/variational_inference.md#a-score-without-the-unknown-constant).

expected value
    The average of the values of all possible outcomes, weighted by their probabilities. See
    [interval probability expectation](theory/probability/interval_probability_expectation.md).

heavy tails
    Values far from the center are more common than for a normal distribution with the same
    standard deviation. See
    [Student's t-distribution](theory/probability/student_t_distribution.md).

Hermite polynomials
    A sequence of polynomials that belongs to the normal distribution. Two forms are
    common, usually written $He_n$ and $H_n$. See
    [Edgeworth expansion](theory/probability/edgeworth_expansion.md) and
    [Gauss–Hermite series](theory/probability/gauss_hermite_series.md).

hierarchical model
    A model of several similar groups. Each group has its own unknown value, and all these values come
    from one common distribution, which is also unknown. See
    [Hierarchical models, step by step](theory/guides/hierarchical_models.md#pulling-estimates-to-the-mean).

information criterion
    A number that judges a fitted model by its fit and by the number of its parameters, such as
    AIC and BIC. Lower is better. See [AIC and BIC, step by
    step](theory/guides/model_selection_criteria.md) and
    [Akaike weights](theory/probability/akaike_weights.md).

Kendall's tau
    A number from -1 to 1 that says how often two variables agree about the order of two observations.
    It does not depend on units. See
    [vine copulas, step by step](theory/guides/vine_copulas.md#two-variables-do-they-move-together).

Kullback–Leibler divergence
    A number that says how badly one distribution fits another one. It is 0 if both are equal, and
    it changes if you swap them. See
    [Variational inference, step by step](theory/guides/variational_inference.md#how-far-apart-are-two-distributions).

kurtosis
    A measure of heavy tails. Axilentra gives the *excess* kurtosis, which is 0
    for a normal distribution. See [kurtosis](theory/statistics/kurtosis.md).

likelihood
    The probability, or the density, of the observed data for a given value of an unknown number. It
    says how well this value predicts the data. See
    [Bayesian sampling, step by step](theory/guides/bayesian_sampling.md#prior-likelihood-and-posterior).

location
    A parameter that shifts a distribution without changing its form. It is the mean or the
    median only in some distributions. See {term}`scale`.

Markov chain
    A random sequence in which the next value depends only on the present one. Samplers use such
    chains to draw from a {term}`posterior distribution`. See
    [Bayesian sampling, step by step](theory/guides/bayesian_sampling.md#markov-chains).

Markov chain Monte Carlo
    MCMC, a family of methods that draw values from a distribution. Each draw starts from the previous
    one. See [no-U-turn sampling](theory/probability/no_u_turn_sampling.md).

mass
    In the Dempster–Shafer theory, the part of the evidence that points to a set of outcomes and
    to nothing more precise. See
    [Dempster–Shafer combination](theory/probability/dempster_shafer_combination.md).

mean square error
    The average of the squared errors of predictions. An error is the prediction minus the
    observed value. See
    [inverse error weighting](theory/probability/inverse_error_weighting.md).

moment
    The average of a power of the values. A *central* moment uses the deviations
    from the mean instead.

Monte Carlo error
    The error of a result that was calculated from a limited number of random draws. More draws make
    it smaller, but they add no information about the unknown number. See
    [Bayesian sampling, step by step](theory/guides/bayesian_sampling.md#averages-of-random-draws).

native implementation
    A method implemented within Axilentra rather than delegated to another
    library through an adapter. Here, *native* describes where the algorithm
    is implemented, not whether it uses compiled code.

NATIVE?
    A catalog label indicating that the audit did not identify an external
    package candidate. It is not proof that none exists or that the method
    has been implemented natively.

numerical tolerance
    An allowed difference when comparing computed and reference values.
    Absolute tolerances use the units of the values being compared; relative
    tolerances scale with their magnitude.

plausibility
    In the Dempster–Shafer theory, the part of the evidence that does not exclude a set of
    outcomes. It is never smaller than the {term}`belief`. See
    [Dempster–Shafer combination](theory/probability/dempster_shafer_combination.md).

polynomial chaos expansion
    A description of an uncertain result by a sum of polynomials of its uncertain inputs. See
    [polynomial chaos basis](theory/probability/polynomial_chaos_basis.md).

posterior distribution
    In Bayesian statistics, how plausible each value of an unknown number is after the data are known.
    It combines the {term}`prior distribution` with the {term}`likelihood`. See
    [Bayesian sampling, step by step](theory/guides/bayesian_sampling.md#prior-likelihood-and-posterior).

prior distribution
    In Bayesian statistics, how plausible each value of an unknown number is before the data are known. See
    [Bayesian sampling, step by step](theory/guides/bayesian_sampling.md#prior-likelihood-and-posterior).

quantile
    The point below which a given share of the values lies. The 0.5 quantile is the median. See
    [quantile](theory/statistics/quantile.md).

R-hat
    A number that compares several chains of a sampler with each other. It is close to 1 if they
    agree. See [Bayesian sampling, step by step](theory/guides/bayesian_sampling.md#do-the-chains-agree).

scale
    A parameter that sets the width of a distribution. It is usually not the standard deviation.
    See [Student's t-distribution](theory/probability/student_t_distribution.md).

shrinkage
    The pull of the estimate of a single group toward the mean of all groups. Inaccurate estimates
    are pulled more. See
    [Hierarchical models, step by step](theory/guides/hierarchical_models.md#pulling-estimates-to-the-mean).

skewness
    A measure of asymmetry. It is 0 for symmetric distributions and usually
    positive if the longer tail is on the right. See [skewness](theory/statistics/skewness.md).

standard error
    The standard deviation of an estimate, which says how accurate it is. For the mean of $n$ values,
    it is their standard deviation divided by $\sqrt{n}$. See
    [hierarchical normal model](theory/probability/hierarchical_normal_model.md).

tail dependence
    Extreme values of two variables that occur together, however extreme they are. See
    [vine copulas, step by step](theory/guides/vine_copulas.md#families-of-copulas).

variational inference
    A way to approximate a {term}`posterior distribution`: choose a family of simple distributions, and
    search for the closest one. See
    [Variational inference, step by step](theory/guides/variational_inference.md#approximating-instead-of-sampling).
```
