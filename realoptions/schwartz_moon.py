"""Schwartz & Moon (2000) "Rational Pricing of Internet Companies": Monte Carlo implementation.

Three stochastic factors, simulated quarterly under the risk-neutral measure:
  revenue      dR/R = (mu - lambda1*sigma) dt + sigma dz1
  growth rate  dmu  = kappa(mu_bar - mu) dt - lambda2*eta dt + eta dz2      (mean-reverting)
  volatilities sigma(t) -> sigma_bar and eta(t) -> 0 deterministically
Costs = F + alpha*R. Capex and working-capital investment = beta*R. Losses are carried forward for tax.
Firm value = E[ cash balance at T + terminal multiple x annualised EBITDA at T ] discounted at r.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np


@dataclass(frozen=True)
class Params:
    R0: float = 17.74        # quarterly revenue at Q1 2020, $bn
    mu0: float = 0.11 / 4    # initial expected revenue growth: 11% a year (analyst consensus to 2022), per quarter
    sigma0: float = 0.03     # initial revenue volatility per quarter
    eta0: float = 0.0117     # initial volatility of the expected growth rate
    mu_bar: float = 0.0125 / 4  # long-run growth: 1.25% a year, per quarter
    sigma_bar: float = 0.015 # long-run revenue volatility
    kappa: float = 0.07      # mean reversion of the growth rate, per quarter
    kappa1: float = 0.07     # convergence speed of revenue volatility
    kappa2: float = 0.07     # decay speed of growth-rate volatility
    rho: float = 0.0         # correlation between revenue and growth-rate shocks
    lambda1: float = 0.01    # market price of revenue risk
    lambda2: float = 0.0     # market price of growth-rate risk
    alpha: float = 0.17      # variable cost, share of revenue
    F: float = 11.0          # fixed cost per quarter, $bn
    beta: float = 0.24       # capex + working-capital investment, share of revenue
    tax: float = 0.21        # corporate tax rate
    r: float = 0.0175        # annual risk-free rate
    X0: float = 60.3         # initial cash and marketable securities, $bn
    T: float = 25.0          # horizon, years
    multiple: float = 18.0   # terminal EV/EBITDA multiple
    shares: float = 2.85     # diluted shares outstanding, bn


def simulate(p: Params = Params(), n_paths: int = 10_000, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    dt = 1.0                       # one quarter
    steps = int(round(p.T * 4))
    rq = p.r / 4                   # quarterly risk-free rate

    R = np.full(n_paths, p.R0)
    mu = np.full(n_paths, p.mu0)
    X = np.full(n_paths, p.X0)     # cash balance
    L = np.zeros(n_paths)          # loss carry-forward
    ebitda = np.zeros(n_paths)

    for k in range(steps):
        t = k * dt
        sigma = p.sigma0 * np.exp(-p.kappa1 * t) + p.sigma_bar * (1 - np.exp(-p.kappa1 * t))
        eta = p.eta0 * np.exp(-p.kappa2 * t)
        z1 = rng.standard_normal(n_paths)
        z2 = p.rho * z1 + np.sqrt(1 - p.rho**2) * rng.standard_normal(n_paths)

        R = R * np.exp((mu - p.lambda1 * sigma - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z1)
        decay = np.exp(-p.kappa * dt)
        mu = (decay * mu + (1 - decay) * (p.mu_bar - p.lambda2 * eta / p.kappa)
              + np.sqrt((1 - np.exp(-2 * p.kappa * dt)) / (2 * p.kappa)) * eta * z2)

        ebitda = R - (p.F + p.alpha * R)
        # taxes only once accumulated losses are used up
        taxable = np.maximum(ebitda - L, 0.0)
        L = np.maximum(L - ebitda, 0.0)
        Y = ebitda - p.tax * taxable - p.beta * R
        X = X * (1 + rq) + Y

    terminal = X + p.multiple * np.maximum(ebitda, 0.0) * 4
    values = terminal * np.exp(-p.r * p.T)
    firm = float(values.mean())
    return {
        "firm_value_bn": firm,
        "share_price": firm / p.shares,
        "bankrupt_share": float((X < 0).mean()),
        "values": values,
    }


SENSITIVITY = ["mu0", "sigma0", "eta0", "mu_bar", "sigma_bar", "kappa", "kappa1", "kappa2",
               "alpha", "F", "beta", "lambda1", "lambda2", "T"]


def sensitivity(p: Params = Params(), bump: float = 0.10, n_paths: int = 10_000, seed: int = 42) -> list[dict]:
    """Re-run the model with each parameter 10% higher (same random numbers), as in the thesis."""
    base = simulate(p, n_paths, seed)
    rows = [{"parameter": "base", "value": None, "firm_value_bn": base["firm_value_bn"],
             "share_price": base["share_price"], "change_pct": 0.0}]
    for name in SENSITIVITY:
        v = getattr(p, name)
        if v == 0:
            continue
        q = replace(p, **{name: v * (1 + bump)})
        out = simulate(q, n_paths, seed)
        rows.append({"parameter": name, "value": v * (1 + bump), "firm_value_bn": out["firm_value_bn"],
                     "share_price": out["share_price"],
                     "change_pct": (out["firm_value_bn"] / base["firm_value_bn"] - 1) * 100})
    return rows
