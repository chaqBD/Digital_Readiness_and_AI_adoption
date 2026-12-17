"""
Digital readiness and AI adoption catch-up: small vs. medium EU enterprises, 2021-2025.
Exploratory build of the full analysis pipeline before finalising into the repo.
"""
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 30)

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "data" / "panel_analysis.csv")

WAVES = [2021, 2023, 2024, 2025]
EU27 = df["iso3"].unique()
assert len(EU27) == 27
assert df.shape[0] == 216

core = df[["iso3", "size_class", "wave", "ai_use_pct", "dii_basic_pct",
           "gdp_growth_pct", "internet_users_pct", "private_credit_gdp", "rnd_gdp_pct"]].copy()

# ---------------------------------------------------------------------
# 1. Wide panel: one row per country x wave, small/medium side by side
# ---------------------------------------------------------------------
wide = core.pivot_table(index=["iso3", "wave"], columns="size_class",
                         values=["ai_use_pct", "dii_basic_pct"])
wide.columns = [f"{v}_{s}" for v, s in wide.columns]
wide = wide.reset_index()

controls = core[core["size_class"] == "medium"][
    ["iso3", "wave", "gdp_growth_pct", "internet_users_pct", "private_credit_gdp", "rnd_gdp_pct"]
]
wide = wide.merge(controls, on=["iso3", "wave"], how="left")

wide["gap_abs"] = wide["ai_use_pct_medium"] - wide["ai_use_pct_small"]
wide["gap_rel"] = wide["ai_use_pct_small"] / wide["ai_use_pct_medium"]          # catch-up ratio, 1 = parity
wide["log_gap"] = np.log(wide["ai_use_pct_medium"]) - np.log(wide["ai_use_pct_small"])
wide["dii_gap"] = wide["dii_basic_pct_medium"] - wide["dii_basic_pct_small"]

print("=" * 70)
print("1. EU27 average AI adoption by size class and wave")
print("=" * 70)
trend = core.groupby(["size_class", "wave"])["ai_use_pct"].mean().unstack(0)
print(trend.round(2))

print()
print("EU27 mean absolute gap (medium - small, pp) and relative gap (small/medium):")
gap_trend = wide.groupby("wave")[["gap_abs", "gap_rel", "log_gap"]].mean()
print(gap_trend.round(3))

pct_change_small = (trend.loc[2025, "small"] / trend.loc[2021, "small"] - 1) * 100
pct_change_medium = (trend.loc[2025, "medium"] / trend.loc[2021, "medium"] - 1) * 100
print(f"\nSmall-firm adoption grew {pct_change_small:.0f}% (2021-2025); medium-firm grew {pct_change_medium:.0f}%.")

# ---------------------------------------------------------------------
# 2. Sigma-convergence: cross-country dispersion of the gap over time
# ---------------------------------------------------------------------
print()
print("=" * 70)
print("2. Sigma-convergence: cross-country dispersion of gap_abs / gap_rel")
print("=" * 70)
sigma = wide.groupby("wave").agg(
    sd_abs=("gap_abs", "std"), cv_abs=("gap_abs", lambda x: x.std() / x.mean()),
    sd_rel=("gap_rel", "std"), cv_rel=("gap_rel", lambda x: x.std() / x.mean()),
)
print(sigma.round(3))

# ---------------------------------------------------------------------
# 3. Paired comparison 2021 vs 2025 (within-country change in the gap)
# ---------------------------------------------------------------------
print()
print("=" * 70)
print("3. 2021 vs 2025 within-country change in the gap (n=27 countries)")
print("=" * 70)
w21 = wide[wide["wave"] == 2021].set_index("iso3")
w25 = wide[wide["wave"] == 2025].set_index("iso3")
common = w21.index.intersection(w25.index)
d_abs = (w25.loc[common, "gap_abs"] - w21.loc[common, "gap_abs"])
d_rel = (w25.loc[common, "gap_rel"] - w21.loc[common, "gap_rel"])

t_abs = stats.ttest_rel(w25.loc[common, "gap_abs"], w21.loc[common, "gap_abs"])
w_abs = stats.wilcoxon(w25.loc[common, "gap_abs"], w21.loc[common, "gap_abs"])
t_rel = stats.ttest_rel(w25.loc[common, "gap_rel"], w21.loc[common, "gap_rel"])
w_rel = stats.wilcoxon(w25.loc[common, "gap_rel"], w21.loc[common, "gap_rel"])

print(f"Absolute gap: mean change = {d_abs.mean():+.2f} pp, "
      f"widened in {(d_abs > 0).sum()}/{len(common)} states, "
      f"paired t={t_abs.statistic:.2f} (p={t_abs.pvalue:.4f}), Wilcoxon p={w_abs.pvalue:.4f}")
print(f"Relative gap (small/medium): mean change = {d_rel.mean():+.3f}, "
      f"narrowed (ratio rose) in {(d_rel > 0).sum()}/{len(common)} states, "
      f"paired t={t_rel.statistic:.2f} (p={t_rel.pvalue:.4f}), Wilcoxon p={w_rel.pvalue:.4f}")

# ---------------------------------------------------------------------
# 4. Beta-convergence: does prior digital readiness predict narrowing?
# ---------------------------------------------------------------------
print()
print("=" * 70)
print("4. Beta-convergence regressions (n=27, cross-section 2021 -> 2025)")
print("=" * 70)
conv = pd.DataFrame({
    "d_gap_abs": (w25.loc[common, "gap_abs"] - w21.loc[common, "gap_abs"]).values,
    "d_gap_rel": (w25.loc[common, "gap_rel"] - w21.loc[common, "gap_rel"]).values,
    "d_log_small": (np.log(w25.loc[common, "ai_use_pct_small"]) - np.log(w21.loc[common, "ai_use_pct_small"])).values,
    "gap_abs_2021": w21.loc[common, "gap_abs"].values,
    "ai_small_2021": w21.loc[common, "ai_use_pct_small"].values,
    "dii_small_2021": w21.loc[common, "dii_basic_pct_small"].values,
    "dii_gap_2021": w21.loc[common, "dii_gap"].values,
    "gdp_growth_2021": w21.loc[common, "gdp_growth_pct"].values,
    "internet_2021": w21.loc[common, "internet_users_pct"].values,
}, index=common)
conv = conv.dropna(subset=["dii_small_2021"])
print(f"n = {len(conv)} countries with non-missing baseline DII")

m1 = smf.ols("d_gap_abs ~ gap_abs_2021", data=conv).fit(cov_type="HC3")
print("\n[M1] Unconditional beta-convergence (absolute gap):")
print(m1.summary().tables[1])

m2 = smf.ols("d_gap_abs ~ gap_abs_2021 + dii_small_2021", data=conv).fit(cov_type="HC3")
print("\n[M2] + baseline digital readiness (small firms):")
print(m2.summary().tables[1])

m3 = smf.ols("d_gap_abs ~ gap_abs_2021 + dii_small_2021 + gdp_growth_2021 + internet_2021", data=conv).fit(cov_type="HC3")
print("\n[M3] + macro controls:")
print(m3.summary().tables[1])
print(f"R2: M1={m1.rsquared:.3f} M2={m2.rsquared:.3f} M3={m3.rsquared:.3f}")

m4 = smf.ols("d_log_small ~ ai_small_2021 + dii_small_2021", data=conv.assign(ai_small_2021=np.log(conv["ai_small_2021"]))).fit(cov_type="HC3")
print("\n[M4] Growth-rate convergence of small-firm adoption itself (log-log):")
print(m4.summary().tables[1])

conv["gap_rel_2021"] = w21.loc[conv.index, "gap_rel"]
m5a = smf.ols("d_gap_rel ~ gap_rel_2021 + dii_small_2021", data=conv).fit(cov_type="HC3")
print("\n[M5a] Beta-convergence of the RELATIVE gap (does baseline readiness predict relative catch-up?):")
print(m5a.summary().tables[1])
m5b = smf.ols("d_gap_rel ~ gap_rel_2021 + dii_small_2021 + gdp_growth_2021 + internet_2021", data=conv).fit(cov_type="HC3")
print("\n[M5b] + macro controls:")
print(m5b.summary().tables[1])
print(f"R2: M5a={m5a.rsquared:.3f} M5b={m5b.rsquared:.3f}")

# ---------------------------------------------------------------------
# 5. Panel fixed-effects model (full 216-obs panel)
# ---------------------------------------------------------------------
print()
print("=" * 70)
print("5. Panel FE regression (country + wave FE, cluster-robust SE by country)")
print("=" * 70)
panel = core.copy()
panel["small"] = (panel["size_class"] == "small").astype(int)
panel["wave_c"] = panel["wave"].astype("category")
panel = panel.dropna(subset=["dii_basic_pct"])
print(f"n = {len(panel)} country-size-wave observations")

fe = smf.ols("ai_use_pct ~ small * dii_basic_pct + C(iso3) + C(wave)", data=panel).fit(
    cov_type="cluster", cov_kwds={"groups": panel["iso3"]})
keep = [k for k in fe.params.index if not k.startswith("C(iso3)")]
print(fe.summary2().tables[1].loc[keep].round(4))
print(f"R2 (within country/wave FE): {fe.rsquared:.3f}, n={fe.nobs:.0f}")

# ---------------------------------------------------------------------
# 6. Robustness: additional macro controls, VIF, which states deviate
# ---------------------------------------------------------------------
print()
print("=" * 70)
print("6. Robustness checks")
print("=" * 70)

m6 = smf.ols("d_gap_abs ~ gap_abs_2021 + dii_small_2021 + gdp_growth_2021", data=conv).fit(cov_type="HC3")
print("[M6] M2 controls + GDP growth only (drop internet_2021, VIF-flagged):")
print(m6.summary().tables[1])

from statsmodels.stats.outliers_influence import variance_inflation_factor
X = sm.add_constant(conv[["gap_abs_2021", "dii_small_2021", "gdp_growth_2021", "internet_2021"]])
vif = pd.Series([variance_inflation_factor(X.values, i) for i in range(X.shape[1])], index=X.columns)
print("\nVIF (M3 regressors):")
print(vif.round(2))

print("\nCountries where the RELATIVE gap did NOT narrow, 2021->2025:")
not_narrowed = d_rel[d_rel <= 0].sort_values()
print(not_narrowed.round(3))

print("\nTop-5 largest absolute-gap increases:")
print(d_abs.sort_values(ascending=False).head(5).round(2))
print("\nBottom-5 (smallest absolute-gap increases):")
print(d_abs.sort_values().head(5).round(2))

# ---------------------------------------------------------------------
# Save tidy outputs for the repo
# ---------------------------------------------------------------------
OUT = ROOT / "outputs"
(OUT / "tables").mkdir(parents=True, exist_ok=True)
(OUT / "figures").mkdir(parents=True, exist_ok=True)

trend.round(3).to_csv(OUT / "tables" / "trend_by_size_wave.csv")
gap_trend.round(4).to_csv(OUT / "tables" / "gap_trend.csv")
sigma.round(4).to_csv(OUT / "tables" / "sigma_convergence.csv")
wide.round(4).to_csv(OUT / "tables" / "country_wave_panel.csv", index=False)
conv.round(4).to_csv(OUT / "tables" / "convergence_cross_section.csv")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
trend.plot(ax=axes[0], marker="o")
axes[0].set_title("AI adoption by firm size, EU27 mean")
axes[0].set_ylabel("% of enterprises")
axes[0].set_xlabel("Wave")

gap_trend[["gap_abs"]].plot(ax=axes[1], marker="o", color="firebrick", legend=False)
axes[1].set_title("Absolute gap (medium - small, pp)")
axes[1].set_xlabel("Wave")

gap_trend[["gap_rel"]].plot(ax=axes[2], marker="o", color="seagreen", legend=False)
axes[2].set_title("Relative gap (small / medium ratio)")
axes[2].set_xlabel("Wave")
axes[2].set_ylim(0, 1)

plt.tight_layout()
plt.savefig(OUT / "figures" / "fig1_trends.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(6, 4.5))
sigma[["cv_abs", "cv_rel"]].plot(ax=ax, marker="o")
ax.set_title("Sigma-convergence: cross-country CV of the size gap")
ax.set_xlabel("Wave")
ax.set_ylabel("Coefficient of variation")
plt.tight_layout()
plt.savefig(OUT / "figures" / "fig2_sigma_convergence.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(6, 4.5))
ax.scatter(conv["dii_small_2021"], conv["d_gap_abs"])
for i, iso in enumerate(conv.index):
    ax.annotate(iso, (conv["dii_small_2021"].iloc[i], conv["d_gap_abs"].iloc[i]), fontsize=7)
ax.set_xlabel("Baseline digital intensity, small firms, 2021 (%)")
ax.set_ylabel("Change in absolute gap, 2021-2025 (pp)")
ax.set_title("Baseline digital readiness vs. change in the AI adoption gap")
plt.tight_layout()
plt.savefig(OUT / "figures" / "fig3_dii_vs_gap_change.png", dpi=150)
plt.close()

print(f"\nSaved tables and figures to {OUT}")

