"""Beta-binomial credible bound for zero observed failures, by numerical integration."""
import numpy as np
from scipy.special import betaln


def beta_binomial(n, k):
    """95% credible limit, in percent, for the mean failure rate after 0 failures in k histories of about n/k sessions.

    Failures within a history are beta-binomial. Uniform prior on the mean over (0, 1), independent uniform prior on the ICC over (0, 0.5).
    """
    m = round(n / k)
    edges = np.concatenate([[0], np.exp(np.linspace(np.log(1e-7), 0, 4000))])  # fine near zero, where the posterior lies
    mu = np.clip((edges[1:] + edges[:-1]) / 2, 1e-12, 1 - 1e-12)
    icc = (np.arange(200) + .5) / 400
    s = 1 / icc - 1
    a, b = mu[:, None] * s, (1 - mu[:, None]) * s
    weight = np.exp(k * (betaln(a, b + m) - betaln(a, b))).mean(axis=1) * np.diff(edges)
    return float(100 * np.interp(.95, np.cumsum(weight) / weight.sum(), edges[1:]))
