"""Black-Scholes value of a growth (expansion) option, as used in the compound-options framing."""
from __future__ import annotations

from math import erf, exp, log, sqrt


def _n(x: float) -> float:
    return 0.5 * (1 + erf(x / sqrt(2)))


def growth_option(pv_project: float, investment: float, years: float, vol: float, r: float, div_yield: float = 0.0) -> float:
    """Call option on the project: right (not obligation) to invest `investment` for a project worth `pv_project`."""
    d1 = (log(pv_project / investment) + (r - div_yield + 0.5 * vol**2) * years) / (vol * sqrt(years))
    d2 = d1 - vol * sqrt(years)
    return pv_project * exp(-div_yield * years) * _n(d1) - investment * exp(-r * years) * _n(d2)


def option_grid(pv_values, horizons, investment, vol, r):
    """Option value for several project values and exercise horizons (sensitivity table)."""
    return [[growth_option(v, investment, t, vol, r) for t in horizons] for v in pv_values]
