# Digital Readiness and AI Adoption in the EU

### Are Small Firms Catching Up with Medium-Sized Firms?

[![Data: Eurostat](https://img.shields.io/badge/data-Eurostat-003399?style=flat-square)](https://ec.europa.eu/eurostat)
[![Python](https://img.shields.io/badge/analysis-Python%20%2F%20statsmodels-3776AB?style=flat-square&logo=python&logoColor=white)](analysis/run_analysis.py)
[![Status](https://img.shields.io/badge/status-active%20research-brightgreen?style=flat-square)]()

**Andisile Best** · **Shakir Tewogbade** · **Kaan Koçali** · **Rhythm Akesh**
University of the Free State · University of Huddersfield · Istanbul Gelisim University · IIIT Allahabad

---

### 📄 [Read the full results report](reports/AI_SME_Study_Skeleton_Analysis_Report.docx) · 📓 [Open the analysis notebook](AI_SME_Study_Skeleton_Analysis_RUN.ipynb) · 📊 [Browse the data](data/skeleton_analysis/)

---

## The question

The EU could hit its 2030 target for basic digital intensity among SMEs even as small and
medium-sized firms grow further apart in **AI adoption**. This study asks: across the 27 EU
member states, is greater **digital readiness** among small firms associated with a subsequent
**narrowing** of their AI-adoption gap with medium-sized firms?

## Headline findings

| | 2021 | 2025 | Change |
|---|---:|---:|---:|
| **Small-firm AI use** | 6.1% | 17.7% | **+189%** |
| **Medium-firm AI use** | 12.5% | 30.5% | **+143%** |
| **Absolute gap** (medium − small, pp) | 6.4 | 12.7 | widened in **27/27** states |
| **Relative gap** (small ÷ medium) | 0.48 | 0.57 | narrowed in **22/27** states |

> Small firms are **not** closing the percentage-point gap with medium firms — it doubled over
> four years — but they **are** closing the proportional gap. 2022 digital readiness helps
> explain which countries closed it fastest, once each country's starting position is accounted
> for (see [Results](#results) below).

<p align="center">
  <img src="outputs/skeleton_figs/fig1_trend_eu_vs_country_mean.png" width="95%" alt="AI adoption trend by firm size">
</p>

## Method

- **Design.** 27 EU member states × 2 firm sizes (small: 10–49 employees; medium: 50–249) × 4
  Eurostat survey waves (2021, 2023, 2024, 2025) = 216 country-size-wave observations.
- **Readiness measure.** Share of **small** firms with at least basic digital intensity in
  **2022** (Eurostat DII, version 4) — the latest reading that still predates the outcome window.
- **Hypothesis test.** OLS regression of the **2023→2025 change** in each gap measure on 2022
  readiness, HC3-robust SE, slopes reported per 10 points of readiness (n = 27 countries).
- **Robustness.** Five checks: initial-level control, 2021 paid-cloud-use control, exclusion of
  countries with a flagged Eurostat questionnaire break, Cook's-distance influence diagnostics,
  and an alternative readiness indicator (DII version 3, 2021).
- **Data.** Pulled live from the [Eurostat API](https://ec.europa.eu/eurostat/web/main/data/web-services)
  (`isoc_eb_ai`, `isoc_e_dii`, `isoc_cicce_use`) — fully reproducible, no manual download required.

## Results

<p align="center">
  <img src="outputs/skeleton_figs/fig3_coef_forest.png" width="95%" alt="Coefficient forest plot across model specifications">
</p>

| Outcome (Δ, 2023→2025) | Coef. per 10pp readiness | 95% CI | p | n | R² |
|---|---:|---|---:|---:|---:|
| Absolute gap (bivariate) | +0.79 | [−0.46, +2.05] | 0.215 | 27 | 0.06 |
| Absolute gap, + initial level | **+2.43** | [+1.38, +3.48] | **<0.001** | 27 | 0.33 |
| Relative gap (bivariate) | +0.030 | [−0.003, +0.063] | 0.071 | 27 | 0.14 |
| Relative gap, + initial level | **+0.028** | [+0.014, +0.042] | **<0.001** | 27 | 0.70 |

The relative-gap result survives 3 of 5 robustness checks (initial level, excluding
questionnaire-break countries, cloud-use control); the absolute-gap result is fragile and only
emerges once conditioned on each country's starting point. Full detail, all 12 model
specifications, and the theoretical interpretation are in the
[full report](reports/AI_SME_Study_Skeleton_Analysis_Report.docx) and [RESULTS.md](RESULTS.md).

<p align="center">
  <img src="outputs/skeleton_figs/fig2_readiness_vs_change.png" width="95%" alt="Baseline readiness vs change in the gap, by country">
</p>

## Independent replication

**Replication check by Andisile Best.** The regression results above were independently
re-derived from a second, self-contained codebase (`replication/`) — no shared code with the
analysis notebook, a different numerical method (manual QR-decomposition least squares with
hand-computed HC3 standard errors instead of `statsmodels`), and no network access (fixed local
Eurostat extracts only). It also re-verifies the raw data against an earlier release held by the
team and reruns the full leave-one-country-out diagnostics.

All 12 regression specifications matched the notebook's exported results to floating-point
tolerance (`rtol=1e-9`), and the trend and convergence tables matched exactly. See
[`replication/Read Me First.txt`](replication/Read%20Me%20First.txt) for the full methodology and
output guide, and [`replication/Results/`](replication/Results/) for the re-derived tables and
figure.

## Repository structure

```
├── AI_SME_Study_Skeleton_Analysis_RUN.ipynb   # ← main, executed analysis notebook (current)
├── AI_SME_Study_Analysis_RUN.ipynb            # earlier analysis (2021-2025 window, superseded)
├── AI_SME_Study_Data_Pull_RUN.ipynb           # Eurostat/ECB/World Bank data-pull notebooks
├── AI_SME_Study_Data_Pull_v2_RUN.ipynb
├── analysis/run_analysis.py                   # reproducible script (earlier pipeline)
├── data/
│   ├── skeleton_analysis/                     # ← data behind the current analysis
│   │   ├── raw_isoc_eb_ai.csv                 #   AI use, all 27 states + EU27 aggregate
│   │   ├── raw_isoc_e_dii.csv                 #   digital intensity, DII v3 & v4
│   │   ├── raw_isoc_cicce_use.csv             #   paid cloud computing use
│   │   ├── country_wave_panel.csv             #   assembled 216-obs panel
│   │   ├── regression_sample.csv              #   n=27 cross-section used for H1 tests
│   │   └── all_model_results.csv              #   all 12 model specifications, coefficients
│   └── panel_analysis.csv                     # earlier panel (superseded)
├── outputs/
│   ├── skeleton_figs/                         # figures from the current analysis
│   └── figures/, tables/                      # earlier analysis outputs
├── reports/
│   └── AI_SME_Study_Skeleton_Analysis_Report.docx   # full written report
├── replication/                               # ← independent replication (Andisile Best)
│   ├── Read Me First.txt                      #   methodology and output guide
│   ├── Check SME analysis.py                  #   independent re-estimation (QR least squares)
│   ├── Plot country estimates.py              #   regenerates the readiness/disparity figure
│   └── Results/                               #   re-derived tables, matched to notebook exports
├── RESULTS.md                                 # results summary (earlier analysis)
└── AI-SME Study concise proposal.docx         # original study proposal
```

## Reproduce it

```bash
pip install pandas numpy requests statsmodels scipy matplotlib
jupyter nbconvert --to notebook --execute AI_SME_Study_Skeleton_Analysis_RUN.ipynb
```

The notebook pulls fresh data from Eurostat on every run — no local data files are required to
reproduce the headline results, though the exact snapshot used for this report is committed under
`data/skeleton_analysis/`.

## Limitations

n = 27 in every cross-sectional regression; the absolute-gap result is sensitive to the control
set and to individual countries (Cook's distance flags Sweden and Greece); results are
associational, not causal. See the full report for details.

---

*Keywords: artificial intelligence, digital readiness, SMEs, technology diffusion, digital
inequality, European Union.*
