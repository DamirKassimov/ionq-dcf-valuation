# IonQ (IONQ) DCF Valuation Model

A single-notebook equity research project. The notebook pulls live market data for IonQ, grades 11 financial KPIs, builds a five-year discounted cash flow model with scenario and sensitivity analysis, benchmarks the quantum computing peer group, and saves seven charts. Built for Google Colab; runs from the command line too.

**Result on July 5, 2026: optimistic assumptions produce $19.31 per share. The market price is $49.12.**

![DCF sensitivity heatmap](docs/charts/05_dcf_sensitivity_heatmap.png)

## Findings

| Metric | Value (July 5, 2026) |
|---|---|
| Market price | $49.12 |
| DCF value, optimistic case | $19.31 |
| DCF value, neutral case | $3.20 |
| Bear / bull band | $6.29 / $37.36 |
| Rating printed by the model | Strong sell |

The full write-up, including the reverse-DCF math on what a $49 price implies, sits in [ANALYSIS.md](ANALYSIS.md).

## Inside the notebook

- Live data collection from Yahoo Finance, with fallbacks for missing fields
- KPI scorecard: 11 metrics graded strong / neutral / weak, each with a one-line explanation
- Five-year DCF with a margin ramp designed for pre-profit companies
- A disclosed optimistic stance: SECTION 1 lists each assumption with its neutral baseline beside it
- Terminal value two ways: Gordon Growth and exit EV/EBITDA
- Bull, base, and bear scenarios produced by re-running the engine with shifted inputs
- Sensitivity grid: WACC 7% to 12% against terminal growth 2% to 5%
- Peer comparison against Rigetti, D-Wave, and Quantum Computing Inc
- Seven charts, rendered inline; the script version also saves them to docs/charts/

![Price vs intrinsic value](docs/charts/06_price_vs_intrinsic_value.png)

## Run it

**Colab.** Upload `ionq_valuation.ipynb` at [colab.research.google.com](https://colab.research.google.com), then Runtime > Run all. The first cell installs any missing packages.

**Local.**

```
pip install yfinance tabulate seaborn matplotlib scipy
python src/ionq_valuation.py
```

The script downloads fresh data on each run, so numbers shift with the market.

## Layout

```
├── README.md
├── ANALYSIS.md              # full investment write-up
├── ionq_valuation.ipynb     # Colab notebook with executed outputs (start here)
├── docs/
│   └── charts/              # seven PNGs, regenerated on each run
└── src/
    └── ionq_valuation.py    # the same code as a single script
```

## Limits

A five-year DCF cannot price a technology whose commercial payoff may arrive in the 2030s. This project measures the gap between cash-flow value and market price, and the gap itself is the finding. Educational work, not investment advice.
