# Real-Options Valuation of Internet Companies: Facebook, Inc.

**ESCP Business School, Master's thesis in Finance (2020)** · LY Nguyen Phuc · Supervisor: Dr. Jyoti Gupta, Professor of Finance

How do fast-growing Internet companies create value, when their cash flows are small today and their growth is highly uncertain? This thesis uses **real options** to value them and to explain what drives that value. It applies the **Schwartz & Moon (2000) Monte Carlo model** and **compound growth options** to Facebook, Inc.

This repository summarises the thesis and includes a **Python re-implementation of the valuation model**, with a sensitivity analysis and tests.

## Research question

Discounted cash flow struggles with companies whose cash flows are still small and whose growth is highly uncertain. Real options treat management's future choices to expand, delay or abandon as options, so the uncertainty itself has value. The thesis asks:

1. How can real options value an Internet company?
2. Which revenue and cost drivers create that value, and how can managers use them in their investment strategy?

## Method

| Part | Approach |
|---|---|
| 1. Theory | Types of real options (defer, stage, abandon, grow, switch) and valuation techniques (Black-Scholes PDE, binomial trees, Monte Carlo, dynamic programming) |
| 2. Value creation | Total shareholder return (TSR) broken down into revenue growth, margin, multiple and cash returns (BCG framework); four levers that raise option value |
| 3. Illustration | Anheuser-Busch's small equity stakes in Argentina and Chile valued as growth options with Black-Scholes |
| 4. Case study | Facebook, Inc.: (a) its stake in Reliance Jio as a compound growth option, (b) the full firm valued with the Schwartz-Moon model |

### The Schwartz-Moon model

Three variables evolve randomly each quarter:

- **Revenue** follows a random walk whose expected growth rate is itself uncertain.
- **The expected growth rate** reverts toward a long-run level (mean reversion, speed κ).
- **Volatilities** of revenue and of the growth rate converge over time to normal levels.

Costs are a fixed amount plus a share of revenue. Capex and working capital take a share of revenue, and losses are carried forward for tax. After 25 years, the firm is worth its cash plus a terminal multiple of EBITDA. Averaging 10,000 simulated paths gives the firm value.

**Data:** Facebook's Q1 2020 quarterly revenue ($17.7bn), analyst growth forecasts to 2022, a regression of costs on revenue, stock-price volatility, and an 18x EBITDA exit multiple (MarketScreener).

## Key findings (thesis)

- **Model share price $349 vs. market price $227** (2 June 2020), with a median analyst target of $245. The model price is 54% above the market price, which reflects the value of Facebook's growth options.
- **Jio stake:** depending on the horizon (2–6 years) and the project value, the growth option bought with the $5.7bn stake for 10% of Reliance Jio is worth roughly **$9–19bn**.
- **What drives value:** the expected growth rate, how fast that growth reverts to normal, and the cost structure. Revenue volatility barely matters, consistent with the TSR drivers.
- **For managers:** real options complement DCF for firms with early losses and fast, volatile growth, and help identify, value and manage strategic investments.

## Python re-implementation

The thesis model was built in a spreadsheet. `realoptions/schwartz_moon.py` rebuilds it in Python (NumPy, vectorised over 10,000 paths, quarterly steps, risk-neutral). `run_analysis.py` reproduces the sensitivity analysis, raising each parameter 10% with the same random numbers.

```bash
pip install -r requirements.txt
python run_analysis.py      # base case, sensitivity table and charts in results/
python -m pytest -q         # 5 tests, including Black-Scholes vs. Hull and a no-uncertainty closed form
```

### Results of the Python version

![Sensitivity of firm value](results/tornado.png)

| | Thesis (spreadsheet) | Python re-implementation |
|---|---|---|
| Firm value | $1,004bn | $1,332bn |
| Value per share | $349 | $467 |
| Most important drivers | Growth rate, mean reversion, costs | Fixed cost, mean reversion, initial growth rate, variable and capex cost |
| Least important | Volatility of revenue | Volatility of revenue |

Full table: [`results/sensitivity.md`](results/sensitivity.md).

**Why the numbers differ:** the Python version uses the base parameters from the thesis's sensitivity table. Some definitions had to be reconstructed: growth rates are taken as annual figures converted to quarterly, along with the split between variable cost, fixed cost and capex, the tax rate, the starting cash and the risk-free rate. These choices raise the level of the valuation, but the ranking of value drivers matches the thesis: growth and its persistence, then costs, with volatility having little effect. All assumptions are listed in `Params` and can be changed.

## Repository structure

```
├── realoptions/
│   ├── schwartz_moon.py   Monte Carlo model + sensitivity analysis
│   └── black_scholes.py   growth-option value and sensitivity grid
├── run_analysis.py        reproduces the results and charts
├── results/               sensitivity table, tornado chart, value distribution
└── tests/                 model tests
```

## References

- Schwartz, E. & Moon, M. (2000). Rational Pricing of Internet Companies. *Financial Analysts Journal*, 56(3).
- Schwartz, E. & Moon, M. (2001). Rational Pricing of Internet Companies Revisited. *The Financial Review*, 36(4).
- Amram, M. & Kulatilaka, N. (2000). Strategy and Shareholder Value Creation: The Real Options Frontier. *Journal of Applied Corporate Finance*.
- Arnold, T. & Shockley, R. (2004). Value Creation at Anheuser-Busch: A Real Options Example. *Journal of Applied Corporate Finance*.
- Fernandez, P. (2002). *Valuation Methods and Shareholder Value Creation*. Academic Press.
- Dixit, A. & Pindyck, R. (1994). *Investment under Uncertainty*. Princeton University Press.
