# Digital Readiness and AI Adoption in the EU: Are Small Firms Catching Up with Medium-Sized Firms?

Andisile Best (University of the Free State, South Africa, ORCID 0000-0002-2793-1820)
Shakir Tewogbade (University of Huddersfield, United Kingdom)
Kaan Koçali (Istanbul Gelisim University, Turkey, ORCID 0000-0002-1329-6176)

## Completed abstract

The rapid diffusion of artificial intelligence (AI) among European enterprises raises an
important question about whether small firms are catching up with their medium-sized
counterparts. Although digital readiness is widely regarded as an enabler of AI adoption, its
contribution to reducing disparities within the small and medium-sized enterprise (SME) sector
remains less understood. This study examines how differences in AI adoption between small and
medium-sized enterprises have evolved across the 27 European Union member states and whether
prior digital readiness is associated with a narrowing of these differences. Drawing on
innovation diffusion theory and the dynamic capabilities perspective, the study analyses 216
country and enterprise-size observations from four Eurostat survey waves between 2021 and 2025.
Absolute and relative measures of adoption disparities are examined alongside cross-country
regression estimates using an earlier measure of digital intensity. The findings reveal that AI
adoption among small enterprises rose from 6.1% in 2021 to 17.7% in 2025, a 189% increase, while
adoption among medium-sized enterprises rose from 12.5% to 30.5%, a 143% increase. The absolute
adoption gap widened, from 6.4 to 12.7 percentage points, in all 27 member states (paired
t = 9.21, p < 0.001), while the relative gap — small enterprises' adoption rate as a share of the
medium-enterprise rate — narrowed, from 0.48 to 0.57, in 22 of 27 member states (p = 0.002).
Cross-country regressions show that higher baseline (2021) digital intensity among small
enterprises predicts both faster subsequent growth in small-firm AI adoption and a larger
narrowing of the relative gap, net of each country's initial gap, although the same baseline
readiness is associated with a larger widening of the absolute gap, since medium-sized
enterprises convert equivalent readiness into larger percentage-point gains. The study
contributes to debates on inclusive digital transformation by showing that absolute and relative
catch-up can move in opposite directions, and that prior digital readiness — not enterprise size
alone — conditions which small firms close the gap with their medium-sized peers. It also
highlights the importance of enterprise size-specific targets in evaluating European
digitalisation policies.

**Keywords:** artificial intelligence, digital readiness, technology diffusion, digital
inequality, small and medium-sized enterprises, digital intensity, European Union.

## Data and method

- **Source.** `data/panel_analysis.csv` (216 rows = 27 EU member states x {small, medium} x
  {2021, 2023, 2024, 2025}), built in `AI_SME_Study_Data_Pull_v2_RUN.ipynb` from Eurostat
  `isoc_eb_ai` (share of enterprises using at least one AI technology, E_AI_TANY), Eurostat
  `isoc_e_dii` (share of enterprises with at least a basic level of digital intensity, DII
  version 3), and World Bank WDI country controls. `dii_basic_pct` is deliberately lagged to the
  most recent available DII wave at or before the AI-use observation, avoiding simultaneity
  between the readiness measure and the outcome.
- **Enterprise-size classes.** "Small" = 10-49 employees; "medium" = 50-249 employees
  (Eurostat `size_emp` codes `10-49` and `50-249`).
- **Analysis.** `analysis/run_analysis.py` (also executed, with narrative, in
  `AI_SME_Study_Analysis_RUN.ipynb`):
  1. Descriptive trend of AI adoption by size class, 2021-2025.
  2. Absolute gap (medium % - small %) and relative gap (small % / medium %, a catch-up ratio
     where 1 = parity).
  3. Sigma-convergence: cross-country dispersion (SD, coefficient of variation) of the gap by
     wave.
  4. Paired within-country tests (t-test and Wilcoxon signed-rank) of the 2021-to-2025 change in
     the gap.
  5. Beta-convergence cross-sectional regressions (n = 27, HC3 robust SE) of the change in the
     gap on the 2021 gap, 2021 baseline digital intensity of small firms, and macro controls
     (GDP growth, internet users per 100 people).
  6. A country- and wave-fixed-effects panel regression (n = 213, cluster-robust SE by country)
     of AI use on the small-firm dummy, digital intensity, and their interaction, testing whether
     a given level of digital intensity converts into AI adoption at a different rate for small
     vs. medium firms.
  7. Robustness: VIF diagnostics, an alternative control set, and country-level sensitivity
     (which member states deviate from the average pattern).

## Headline results

| Measure | 2021 | 2025 | Change | Test |
|---|---|---|---|---|
| Small-firm AI use (EU27 mean) | 6.13% | 17.74% | +189% | — |
| Medium-firm AI use (EU27 mean) | 12.53% | 30.46% | +143% | — |
| Absolute gap (medium - small, pp) | 6.39 | 12.72 | +6.33pp, widened in 27/27 states | paired t = 9.21, p < 0.001 |
| Relative gap (small / medium) | 0.484 | 0.565 | +0.080, narrowed in 22/27 states | paired t = 3.51, p = 0.002 |
| Sigma-convergence, CV of absolute gap | 0.633 | 0.394 | falling every wave | descriptive |
| Sigma-convergence, CV of relative gap | 0.261 | 0.129 | falling every wave | descriptive |

**Does baseline digital readiness predict catch-up?** (cross-section, n = 27 countries)

- Absolute gap: initial gap and 2021 small-firm digital intensity jointly explain 23-31% of the
  variance in the 2021-2025 change; baseline readiness is associated with a *larger* increase in
  the absolute gap (coef. +0.17, p = 0.005, with macro controls) — medium firms turn the same
  readiness into bigger percentage-point gains.
- Relative gap: baseline readiness is associated with a *larger narrowing* of the relative gap
  (coef. +0.0022, p < 0.001 unconditionally; attenuates to p = 0.14 once internet penetration is
  added, R² = 0.83), consistent with small firms converting prior digital capability into
  proportionally faster catch-up.
- Small-firm growth: baseline readiness predicts faster subsequent growth in small-firm AI
  adoption itself (log-log convergence regression, coef. +0.015, p = 0.031).
- Panel evidence (full 216-row panel, country + wave fixed effects): the interaction between the
  small-firm dummy and contemporaneous digital intensity is negative and significant
  (coef. -0.23, p < 0.001) — at a given point in time, the same digital-intensity level converts
  into less AI adoption for small firms than for medium firms, consistent with resource
  constraints (skills, capital) blunting the within-period payoff to readiness even as readiness
  itself rises over time.

**Interpretation.** Absolute and relative catch-up diverge: in percentage-point terms small firms
fall further behind, while in relative terms (as a share of the medium-firm rate) they close
ground. Both the trend data and the convergence regressions are consistent with an innovation
diffusion / dynamic-capabilities account in which digital readiness built up before the AI wave is
the capability that lets resource-constrained small firms exploit a new general-purpose
technology, but is not sufficient to close the absolute gap while medium firms retain greater
complementary capacity to convert the same readiness into adoption.

## Caveats and limitations

- n = 27 in the cross-sectional convergence regressions is small; coefficients should be read as
  associational, not causal, and are sensitive to the control set (see M5b).
- `rnd_gdp_pct` and the SAFE survey variables (`safe_fin_gap`, `safe_turnover_net`,
  `safe_profit_net`) are too sparse (missing for 2024-2025, or euro-area-only) to use as controls
  in the main specifications; they are retained in the panel for future robustness work if
  coverage improves.
- Portugal is missing 2021-2024 DII values for medium-sized enterprises and is dropped from models
  that require baseline DII.
- The DII series is Eurostat's "at least basic" digital-intensity indicator (version 3); version 4
  (`dii_basic_v4_pct`, 2022/2024) is not comparable and is excluded from these models.

## Reproducing the analysis

```
python analysis/run_analysis.py
```

or run `AI_SME_Study_Analysis_RUN.ipynb` top to bottom. Both read `data/panel_analysis.csv` and
write tables to `outputs/tables/` and figures to `outputs/figures/`.
