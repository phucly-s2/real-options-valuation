from dataclasses import replace
from math import isclose

from realoptions.black_scholes import growth_option
from realoptions.schwartz_moon import Params, simulate


def test_black_scholes_textbook():
    # Hull Example 15.6: S=42, K=40, r=10%, vol=20%, T=0.5 -> call 4.76
    assert isclose(growth_option(42, 40, 0.5, 0.20, 0.10), 4.76, abs_tol=0.01)


def test_option_worth_more_with_more_volatility():
    assert growth_option(100, 100, 3, 0.5, 0.02) > growth_option(100, 100, 3, 0.2, 0.02)


def test_simulation_is_reproducible():
    a = simulate(Params(), n_paths=500, seed=1)["firm_value_bn"]
    b = simulate(Params(), n_paths=500, seed=1)["firm_value_bn"]
    assert a == b


def test_no_uncertainty_no_growth_matches_closed_form():
    # Flat revenue, no taxes, no capex: value = cash + PV of EBITDA stream accumulated + terminal
    p = replace(Params(), mu0=0.0, mu_bar=0.0, sigma0=0.0, sigma_bar=0.0, eta0=0.0, lambda1=0.0,
                tax=0.0, beta=0.0, r=0.0, T=1.0, X0=0.0)
    out = simulate(p, n_paths=10, seed=0)
    ebitda = p.R0 - (p.F + p.alpha * p.R0)
    assert isclose(out["firm_value_bn"], 4 * ebitda + p.multiple * ebitda * 4, rel_tol=1e-9)


def test_higher_fixed_cost_lowers_value():
    base = simulate(Params(), n_paths=1000, seed=3)["firm_value_bn"]
    higher = simulate(replace(Params(), F=12.1), n_paths=1000, seed=3)["firm_value_bn"]
    assert higher < base
