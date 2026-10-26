"""Analysis of the HadCET series: long-run warming, recent acceleration, extremes,
seasonal shift and growing season. Writes charts/ and data/processed/findings.json."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
PROC, CHARTS = ROOT / "data" / "processed", ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
BASE = (1961, 1990)       # WMO reference period used by the Met Office
RECENT = (1996, 2025)     # most recent 30 complete years
plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False})
F = {}

m = pd.read_csv(PROC / "cet_monthly.csv")
full = m[m.complete].copy()
d = pd.read_csv(PROC / "cet_daily.csv", parse_dates=["date"])
d["year"] = d.date.dt.year
last_full = int(full.year.max())

# ---------- 1. long-run annual series ----------
base_mean = full[full.year.between(*BASE)].annual.mean()
full["anom"] = full.annual - base_mean
F["base_mean_1961_1990"] = round(base_mean, 2)
F["first_year"], F["last_full_year"] = int(full.year.min()), last_full
dec = full.assign(decade=full.year // 10 * 10).groupby("decade").annual.mean()
F["mean_1659_1700"] = round(full[full.year <= 1700].annual.mean(), 2)
F["mean_recent_10y"] = round(full[full.year > last_full - 10].annual.mean(), 2)
top10 = full.nlargest(10, "annual")[["year", "annual"]]
F["top10_warmest"] = top10.values.tolist()
F["top10_since_2000"] = int((top10.year >= 2000).sum())
cold10 = full.nsmallest(10, "annual")[["year", "annual"]]
F["top10_coldest"] = cold10.values.tolist()

lo = sm.nonparametric.lowess(full.annual, full.year, frac=0.15)
fig, ax = plt.subplots(figsize=(11, 4.5))
ax.plot(full.year, full.annual, color="#9bb", lw=0.8, label="Annual mean")
ax.plot(lo[:, 0], lo[:, 1], color="#c0392b", lw=2.2, label="LOWESS trend")
ax.axhline(base_mean, color="grey", ls="--", lw=0.8, label=f"1961-1990 mean ({base_mean:.2f}°C)")
for _, r in top10.head(1).iterrows():
    ax.annotate(int(r.year), (r.year, r.annual), xytext=(-40, 6), textcoords="offset points", fontsize=8)
ax.set(title=f"Central England annual mean temperature, {F['first_year']}-{last_full}", ylabel="°C")
ax.legend(frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig(CHARTS / "01_annual_mean.png"); plt.close(fig)

# warming stripes
fig, ax = plt.subplots(figsize=(11, 2))
norm = TwoSlopeNorm(vcenter=base_mean, vmin=full.annual.min(), vmax=full.annual.max())
ax.bar(full.year, 1, width=1, color=plt.cm.RdBu_r(norm(full.annual)))
ax.set(xlim=(full.year.min() - 0.5, last_full + 0.5), yticks=[], title="Warming stripes: each bar is one year (blue colder, red warmer than 1961-1990)")
ax.spines[["left", "bottom"]].set_visible(False)
fig.tight_layout(); fig.savefig(CHARTS / "02_warming_stripes.png"); plt.close(fig)

# ---------- 2. trend rates with autocorrelation-robust errors ----------
def trend(y0, y1):
    s = full[full.year.between(y0, y1)]
    X = sm.add_constant(s.year)
    res = sm.OLS(s.annual, X).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    b, se = res.params.year * 10, res.bse.year * 10
    return {"per_decade": round(b, 3), "ci95": [round(b - 1.96 * se, 3), round(b + 1.96 * se, 3)], "n": len(s)}
F["trend"] = {f"{a}-{b}": trend(a, b) for a, b in [(1659, 1899), (1900, last_full), (1976, last_full), (1659, last_full)]}

fig, ax = plt.subplots(figsize=(7, 3.6))
labels = list(F["trend"]); vals = [F["trend"][k]["per_decade"] for k in labels]
errs = np.array([[v - F["trend"][k]["ci95"][0] for k, v in zip(labels, vals)], [F["trend"][k]["ci95"][1] - v for k, v in zip(labels, vals)]])
ax.bar(labels, vals, yerr=errs, color=["#7fb3d5", "#e59866", "#c0392b", "#aaa"], capsize=4)
for i, v in enumerate(vals):
    ax.text(i, v + 0.02, f"{v:+.2f}", ha="center", fontsize=9)
ax.set(title="Warming rate by period (°C per decade, 95% CI)", ylabel="°C / decade")
fig.tight_layout(); fig.savefig(CHARTS / "03_trend_rates.png"); plt.close(fig)

# ---------- 3. which months warmed most ----------
mbase = full[full.year.between(*BASE)][MONTHS].mean()
mrecent = full[full.year.between(*RECENT)][MONTHS].mean()
mchange = (mrecent - mbase).round(2)
F["month_change_recent_vs_base"] = mchange.to_dict()
F["annual_change_recent_vs_base"] = round(full[full.year.between(*RECENT)].annual.mean() - base_mean, 2)
heat = full[full.year >= 1900].assign(decade=lambda x: x.year // 10 * 10).groupby("decade")[MONTHS].mean() - mbase
fig, ax = plt.subplots(figsize=(9, 4.5))
lim = np.nanmax(np.abs(heat.values))
im = ax.imshow(heat.values, cmap="RdBu_r", vmin=-lim, vmax=lim, aspect="auto")
ax.set_xticks(range(12), MONTHS); ax.set_yticks(range(len(heat)), [f"{x}s" for x in heat.index])
for i in range(heat.shape[0]):
    for j in range(12):
        ax.text(j, i, f"{heat.values[i, j]:+.1f}", ha="center", va="center", fontsize=6.5)
fig.colorbar(im, ax=ax, label="°C vs 1961-1990")
ax.set_title("Monthly anomaly by decade (2020s = 2020-" + str(last_full) + ")")
fig.tight_layout(); fig.savefig(CHARTS / "04_month_decade_heatmap.png"); plt.close(fig)

# ---------- 4. extremes from daily max/min (1878 on) ----------
dm = d[(d.year >= 1878) & (d.year <= last_full)]
ext = dm.groupby("year").agg(frost_days=("min", lambda s: int((s < 0).sum())),
                             hot_days=("max", lambda s: int((s >= 25).sum())),
                             very_hot_days=("max", lambda s: int((s >= 30).sum())),
                             tmax=("max", "max"))
ext.to_csv(PROC / "extremes_by_year.csv")
def per(a, b, col):
    return round(ext.loc[a:b, col].mean(), 1)
F["frost_days"] = {"1961-1990": per(*BASE, "frost_days"), "1996-2025": per(*RECENT, "frost_days")}
F["hot_days_25"] = {"1961-1990": per(*BASE, "hot_days"), "1996-2025": per(*RECENT, "hot_days")}
F["very_hot_days_30"] = {"1961-1990": per(*BASE, "very_hot_days"), "1996-2025": per(*RECENT, "very_hot_days")}
F["hottest_day"] = {"date": str(dm.loc[dm["max"].idxmax(), "date"].date()), "max": float(dm["max"].max())}
F["fewest_frost_years"] = ext.frost_days.nsmallest(5).to_dict()
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for ax, col, colr, t in [(axes[0], "frost_days", "#2e86c1", "Frost days per year (daily min < 0°C)"),
                         (axes[1], "hot_days", "#c0392b", "Hot days per year (daily max ≥ 25°C)")]:
    ax.bar(ext.index, ext[col], color=colr, alpha=0.45, width=1)
    ax.plot(ext.index, ext[col].rolling(11, center=True).mean(), color=colr, lw=2, label="11-year average")
    ax.set_title(t); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(CHARTS / "05_frost_and_hot_days.png"); plt.close(fig)

# ---------- 5. distribution shift of daily mean anomalies ----------
dd = d[d.year <= last_full].copy()
dd["doy"] = dd.date.dt.day_of_year.clip(upper=365)
clim = dd[dd.year.between(*BASE)].groupby("doy")["mean"].mean().rolling(15, center=True, min_periods=1).mean()
dd["anom"] = dd["mean"] - dd.doy.map(clim)
b, r = dd[dd.year.between(*BASE)].anom, dd[dd.year.between(*RECENT)].anom
p90, p10 = b.quantile(0.9), b.quantile(0.1)
F["daily_share_above_base_p90"] = {"1961-1990": round((b > p90).mean() * 100, 1), "1996-2025": round((r > p90).mean() * 100, 1)}
F["daily_share_below_base_p10"] = {"1961-1990": round((b < p10).mean() * 100, 1), "1996-2025": round((r < p10).mean() * 100, 1)}
fig, ax = plt.subplots(figsize=(8, 4))
bins = np.arange(-14, 12, 0.5)
ax.hist(b, bins, density=True, alpha=0.5, label="1961-1990", color="#2e86c1")
ax.hist(r, bins, density=True, alpha=0.5, label="1996-2025", color="#c0392b")
ax.axvline(p90, color="k", ls=":", lw=1); ax.text(p90 + 0.2, ax.get_ylim()[1] * 0.9, "old 'warm' threshold\n(90th percentile)", fontsize=8)
ax.set(title="Daily temperature anomalies have shifted warmer", xlabel="°C vs 1961-1990 average for that day of year", ylabel="density")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(CHARTS / "06_daily_distribution_shift.png"); plt.close(fig)

# ---------- 6. thermal growing season (Met Office definition, 5°C) ----------
def growing_season(s: pd.Series):
    t = s.values; dates = s.index
    run = pd.Series(t > 5).rolling(5).sum().values
    starts = np.where(run == 5)[0]
    if not len(starts):
        return np.nan
    start = starts[0] - 4
    after_july = np.where((dates.month >= 7))[0][0]
    cold = pd.Series(t < 5).rolling(5).sum().values
    ends = [i for i in np.where(cold == 5)[0] if i - 4 >= after_july]
    end = (ends[0] - 4) if ends else len(t)
    return end - start
gs = dd.set_index("date").groupby("year")["mean"].apply(growing_season)
gs.rename("growing_season_days").to_csv(PROC / "growing_season.csv")
F["growing_season"] = {"1961-1990": round(gs.loc[BASE[0]:BASE[1]].mean(), 0), "1996-2025": round(gs.loc[RECENT[0]:RECENT[1]].mean(), 0),
                       "1772-1800": round(gs.loc[1772:1800].mean(), 0)}
fig, ax = plt.subplots(figsize=(10, 3.8))
ax.plot(gs.index, gs, color="#7dcea0", lw=0.8)
ax.plot(gs.index, gs.rolling(21, center=True).mean(), color="#1e8449", lw=2.2, label="21-year average")
ax.set(title="Thermal growing season length (days, 5°C Met Office definition)", ylabel="days"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(CHARTS / "07_growing_season.png"); plt.close(fig)

# ---------- 7. 2026 so far ----------
y26 = m[m.year == last_full + 1]
if len(y26):
    y26 = y26.iloc[0]
    avail = [mo for mo in MONTHS if not np.isnan(y26[mo])]
    F["ytd_months"] = avail
    F["ytd_mean_2026"] = round(float(np.mean([y26[mo] for mo in avail])), 2)
    hist = full.assign(ytd=full[avail].mean(axis=1))
    F["ytd_rank_2026"] = int((hist.ytd > F["ytd_mean_2026"]).sum() + 1)
    F["ytd_prev_best"] = hist.nlargest(1, "ytd")[["year", "ytd"]].round(2).values.tolist()[0]
    rest = [mo for mo in MONTHS if mo not in avail]
    recent10 = full[full.year > last_full - 10]
    # simple scenario: remaining months at their recent-10-year average
    est = (sum(y26[mo] for mo in avail) + sum(recent10[mo].mean() for mo in rest)) / 12
    F["estimate_2026_if_rest_typical_recent"] = round(float(est), 2)
    F["record_year"] = [int(top10.iloc[0].year), round(float(top10.iloc[0].annual), 2)]

json.dump(F, open(PROC / "findings.json", "w"), indent=2, default=float)
print(json.dumps(F, indent=2, default=float))
