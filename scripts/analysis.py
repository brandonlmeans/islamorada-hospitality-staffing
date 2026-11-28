"""Who can afford to work in the Keys? Hospitality staffing analysis for Monroe County, FL.

Reads the raw files in raw/, writes tidy tables to clean/ and charts to charts/,
and prints the headline numbers used in the README.

Run from the project folder:  python scripts/analysis.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, CHARTS = ROOT / "raw", ROOT / "clean", ROOT / "charts"
CLEAN.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

GREY, BLUE, LIGHT = "#9E9E9E", "#1F4E79", "#C9D6E3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 13})

# ---------------------------------------------------------------- load
qcew = pd.read_csv(RAW / "bls_qcew_monroe_annual_2014_2025.csv", dtype={"industry_code": str})
emp = qcew.pivot(index="year", columns="industry_code", values="annual_avg_employment")
wage = qcew.pivot(index="year", columns="industry_code", values="avg_weekly_wage_usd")
fmr = pd.read_csv(RAW / "hud_fmr_monroe_county_fy2010_2027.csv").set_index("fiscal_year")
labor = pd.read_csv(RAW / "fred_monroe_labor_force_monthly.csv", parse_dates=["month_date"])
monthly = pd.read_csv(RAW / "bls_qcew_monroe_monthly_2023_2026q1.csv", parse_dates=["month_date"],
                      dtype={"industry_code": str})
econ = pd.read_csv(RAW / "economic_indicators_monthly.csv", parse_dates=["month_date"])
bed = pd.read_csv(RAW / "bed_tax_monthly.csv", parse_dates=["month_date"])

cpi = econ.groupby(econ.month_date.dt.year).cpi_all_items.mean()
years = range(2015, 2026)

# ---------------------------------------------------------------- 1. affordability
# Monthly earnings = average weekly wage x 52 / 12 (QCEW wages include reported tips).
# A unit is "affordable" when rent is no more than 30% of income (HUD standard).
afford = pd.DataFrame(index=pd.Index(years, name="year"))
afford["restaurant_weekly_wage"] = wage["7225"].reindex(years)
afford["hotel_weekly_wage"] = wage["7211"].reindex(years)
afford["fmr_1br"] = fmr.fmr_1br.reindex(years)
afford["fmr_2br"] = fmr.fmr_2br.reindex(years)
for col, src in [("restaurant", "restaurant_weekly_wage"), ("hotel", "hotel_weekly_wage")]:
    monthly_pay = afford[src] * 52 / 12
    afford[f"{col}_monthly_pay"] = monthly_pay.round(0)
    afford[f"{col}_rent_share_1br_pct"] = (afford.fmr_1br / monthly_pay * 100).round(1)
afford["income_needed_1br_annual"] = (afford.fmr_1br * 12 / 0.30).round(0)
afford["hourly_needed_1br_fulltime"] = (afford.income_needed_1br_annual / 2080).round(2)
afford["cpi_annual_avg"] = cpi.reindex(years).round(3)
afford.to_csv(CLEAN / "affordability_annual.csv")

# ---------------------------------------------------------------- 2. jobs vs labor force vs unemployment
lab_year = labor.groupby(labor.month_date.dt.year).agg(
    monroe_unemployment_rate_pct=("monroe_unemployment_rate_pct", "mean"),
    florida_unemployment_rate_pct=("florida_unemployment_rate_pct", "mean"),
    monroe_labor_force=("monroe_labor_force", "mean"))
jobs = pd.DataFrame({"all_jobs": emp["all"], "leisure_hospitality_jobs": emp["1026"],
                     "hotel_jobs": emp["7211"], "restaurant_jobs": emp["7225"]})
market = jobs.join(lab_year.round(2), how="left")
market.index.name = "year"
market.to_csv(CLEAN / "jobs_and_labor_market_annual.csv")

# ---------------------------------------------------------------- 3. workload: tourism demand per worker
b = bed[bed.district_code == "ALL"].copy()
b["year"] = b.month_date.dt.year
bt = b.groupby("year").bed_tax_usd.sum().reindex(range(2016, 2026))        # 2016-2025 are complete calendar years
real_bt = bt * cpi[2025] / cpi.reindex(bt.index)
workload = pd.DataFrame({"bed_tax_usd": bt.round(0), "bed_tax_2025_dollars": real_bt.round(0),
                         "leisure_hospitality_jobs": emp["1026"].reindex(bt.index)})
workload["bed_tax_2025_dollars_per_job"] = (workload.bed_tax_2025_dollars / workload.leisure_hospitality_jobs).round(0)
workload.index.name = "year"
workload.to_csv(CLEAN / "workload_annual.csv")

# ---------------------------------------------------------------- 4. seasonality
season = monthly[monthly.industry_code.isin(["721", "722"])].pivot(index="month_date", columns="industry", values="employment")
season.to_csv(CLEAN / "hospitality_jobs_monthly.csv")

# ---------------------------------------------------------------- charts
def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=160)
    plt.close(fig)

# Chart 1: rent vs restaurant pay, indexed to 2019 (last pre-COVID year)
yrs = list(range(2019, 2026))
a = afford.loc[yrs]
idx = pd.DataFrame({"1-bedroom rent (HUD)": a.fmr_1br / a.fmr_1br[2019] * 100,
                    "Restaurant pay": a.restaurant_weekly_wage / a.restaurant_weekly_wage[2019] * 100,
                    "Inflation (CPI)": a.cpi_annual_avg / a.cpi_annual_avg[2019] * 100})
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(idx.index, idx["Inflation (CPI)"], color=GREY, lw=2, ls="--")
ax.plot(idx.index, idx["Restaurant pay"], color=GREY, lw=2.5)
ax.plot(idx.index, idx["1-bedroom rent (HUD)"], color=BLUE, lw=3)
for col, color in [("1-bedroom rent (HUD)", BLUE), ("Restaurant pay", GREY), ("Inflation (CPI)", GREY)]:
    ax.annotate(f"{col}: +{idx[col][2025] - 100:.0f}%", (2025, idx[col][2025]), xytext=(8, 0),
                textcoords="offset points", va="center", color=color, fontsize=10, fontweight="bold" if color == BLUE else "normal")
ax.axhline(100, color="#DDDDDD", lw=1)
ax.set_xlim(2019, 2027.6)
ax.set_xticks(yrs)
ax.set_title("Since 2019, Keys rent has climbed faster than restaurant pay")
ax.set_ylabel("Index, 2019 = 100")
fig.text(0.01, 0.01, "Sources: HUD Fair Market Rents (Monroe County, 1-bedroom), BLS QCEW (restaurants, NAICS 7225), BLS CPI-U",
         fontsize=8, color="#666666")
save(fig, "1_rent_vs_pay.png")

# Chart 2: share of restaurant pay that a 1-bedroom takes
fig, ax = plt.subplots(figsize=(9, 5))
vals = afford.restaurant_rent_share_1br_pct
ax.bar(vals.index, vals, color=[BLUE if y == 2025 else LIGHT for y in vals.index])
ax.axhline(30, color="#C0392B", lw=1.5, ls="--")
ax.text(2014.6, 31.5, "30% = affordable (HUD standard)", color="#C0392B", fontsize=10)
for y, v in vals.items():
    ax.text(y, v + 1, f"{v:.0f}%", ha="center", fontsize=9)
ax.set_ylim(0, max(vals) + 12)
ax.set_title(f"A 1-bedroom now takes {vals[2025]:.0f}% of an average restaurant worker's pay")
ax.set_ylabel("1-bedroom rent as % of monthly pay")
fig.text(0.01, 0.01, "Pay = average weekly wage x 52 / 12, includes reported tips. Sources: HUD FMR, BLS QCEW",
         fontsize=8, color="#666666")
save(fig, "2_rent_share_of_pay.png")

# Chart 3: hospitality jobs vs unemployment
fig, ax1 = plt.subplots(figsize=(9, 5))
ax1.bar(market.index, market.leisure_hospitality_jobs / 1000, color=LIGHT)
ax1.set_ylabel("Leisure & hospitality jobs (thousands)")
ax2 = ax1.twinx()
ax2.plot(market.index, market.monroe_unemployment_rate_pct, color=BLUE, lw=3, marker="o")
ax2.set_ylabel("Monroe County unemployment rate (%)", color=BLUE)
ax2.spines["top"].set_visible(False)
ax2.set_ylim(0, 12)
ax1.set_title("Hospitality jobs hit a record while unemployment stayed under 3%")
fig.text(0.01, 0.01, "2020 unemployment spike = COVID. Sources: BLS QCEW, BLS LAUS via FRED (FLMONR5URN)",
         fontsize=8, color="#666666")
save(fig, "3_jobs_vs_unemployment.png")

# Chart 4: seasonality
fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(season.index, season["Accommodation"], color=GREY, lw=2.5, label="Hotels & lodging")
ax.plot(season.index, season["Food services and drinking places"], color=BLUE, lw=2.5, label="Restaurants & bars")
ax.legend(frameon=False, loc="lower right")
ax.set_title("Every September, Keys restaurants shed 12-15% of their jobs")
ax.set_ylabel("Jobs")
fig.text(0.01, 0.01, "Source: BLS QCEW monthly employment, Monroe County, private sector", fontsize=8, color="#666666")
save(fig, "4_seasonality.png")

# ---------------------------------------------------------------- 5. Keys vs Miami-Dade
# Miami-Dade is the Keys' nearest big labor market: many Keys workers commute from
# south Dade, and Keys employers compete with Miami hotels and restaurants for staff.
mia_q = pd.read_csv(RAW / "bls_qcew_miami_dade_annual_2014_2025.csv", dtype={"industry_code": str})
mia_wage = mia_q.pivot(index="year", columns="industry_code", values="avg_weekly_wage_usd")
mia_emp = mia_q.pivot(index="year", columns="industry_code", values="annual_avg_employment")
mia_fmr = pd.read_csv(RAW / "hud_fmr_miami_dade_fy2010_2027.csv").set_index("fiscal_year")
both = pd.read_csv(RAW / "bls_qcew_monroe_vs_miami_dade_monthly_2014_2026q1.csv", parse_dates=["month_date"],
                   dtype={"industry_code": str})
both_m = both.pivot_table(index="month_date", columns=["county", "industry_code"], values="employment")
mia_lab = pd.read_csv(RAW / "fred_miami_dade_labor_force_monthly.csv", parse_dates=["month_date"])

yrs_c = range(2014, 2026)
compare = pd.DataFrame(index=pd.Index(yrs_c, name="year"))
for label, w, e, f in [("keys", wage, emp, fmr), ("miami", mia_wage, mia_emp, mia_fmr)]:
    compare[f"{label}_hotel_jobs"] = e["7211"].reindex(yrs_c)
    compare[f"{label}_restaurant_jobs"] = e["7225"].reindex(yrs_c)
    compare[f"{label}_hotel_weekly_wage"] = w["7211"].reindex(yrs_c)
    compare[f"{label}_restaurant_weekly_wage"] = w["7225"].reindex(yrs_c)
    compare[f"{label}_fmr_1br"] = f.fmr_1br.reindex(yrs_c)
    compare[f"{label}_rent_share_restaurant_pct"] = (compare[f"{label}_fmr_1br"] / (compare[f"{label}_restaurant_weekly_wage"] * 52 / 12) * 100).round(1)
    compare[f"{label}_rent_share_hotel_pct"] = (compare[f"{label}_fmr_1br"] / (compare[f"{label}_hotel_weekly_wage"] * 52 / 12) * 100).round(1)
compare.to_csv(CLEAN / "keys_vs_miami_annual.csv")

# Correlations. Raw monthly job counts share trend, seasons and COVID, which inflates r,
# so we compare (a) year-over-year % change, excluding the COVID shock (Mar 2020-Mar 2022),
# and (b) the average seasonal shape, excluding 2017 (Hurricane Irma) and 2020-2021.
SKIP_SEASON = {2017, 2020, 2021}

def yoy(series):
    out = series.pct_change(12) * 100
    return out[(out.index < "2020-03-01") | (out.index >= "2022-04-01")].dropna()

def seasonal_profile(series):
    ratio = series / series.rolling(12, center=True).mean()
    ratio = ratio[~ratio.index.year.isin(SKIP_SEASON)].dropna()
    return (ratio.groupby(ratio.index.month).mean() - 1) * 100

corr_rows, profiles = [], {}
for code, name in [("721", "Hotels & lodging"), ("722", "Restaurants & bars"), ("10", "All private jobs")]:
    keys, mia = both_m[("Monroe", code)], both_m[("Miami-Dade", code)]
    yk, ym = yoy(keys), yoy(mia)
    pk, pm = seasonal_profile(keys), seasonal_profile(mia)
    profiles[code] = (pk, pm)
    corr_rows.append({"industry": name,
                      "r_yoy_job_growth_ex_covid": round(yk.corr(ym), 2),
                      "r_seasonal_shape": round(pk.corr(pm), 2),
                      "keys_peak_to_september_swing_pts": round(pk.max() - pk[9], 1),
                      "miami_peak_to_september_swing_pts": round(pm.max() - pm[9], 1)})
lab = labor.merge(mia_lab, on="month_date").dropna()
lab_ex = lab[(lab.month_date < "2020-03-01") | (lab.month_date >= "2022-01-01")]
corr_rows.append({"industry": "Unemployment rate",
                  "r_monthly_rate_ex_covid": round(lab_ex.monroe_unemployment_rate_pct.corr(lab_ex.miami_dade_unemployment_rate_pct), 2)})
corr = pd.DataFrame(corr_rows)
corr.to_csv(CLEAN / "keys_vs_miami_correlations.csv", index=False)

# Chart 5: seasonal shape, Keys vs Miami
fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), sharey=True)
months = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
for ax, (code, title) in zip(axes, [("721", "Hotels & lodging"), ("722", "Restaurants & bars")]):
    pk, pm = profiles[code]
    ax.plot(range(1, 13), pm.values, color=GREY, lw=2.5, label="Miami-Dade")
    ax.plot(range(1, 13), pk.values, color=BLUE, lw=3, label="Florida Keys")
    ax.axhline(0, color="#DDDDDD", lw=1)
    ax.set_xticks(range(1, 13)); ax.set_xticklabels(months)
    r = corr.set_index("industry").loc["Hotels & lodging" if code == "721" else "Restaurants & bars", "r_seasonal_shape"]
    ax.set_title(f"{title}  (shape r = {r:.2f})", fontsize=11)
axes[0].set_ylabel("Jobs vs. 12-month average (%)")
axes[0].legend(frameon=False, loc="lower left")
fig.suptitle("Same seasons as Miami, but the Keys swing much harder", fontweight="bold", fontsize=13)
fig.text(0.01, 0.01, "Average 2014-2025, excluding 2017 (Irma) and 2020-21 (COVID). Source: BLS QCEW monthly employment, private sector",
         fontsize=8, color="#666666")
save(fig, "5_seasonality_keys_vs_miami.png")

# Chart 6: hotel job growth moves together
yk, ym = yoy(both_m[("Monroe", "721")]), yoy(both_m[("Miami-Dade", "721")])
full_k = both_m[("Monroe", "721")].pct_change(12) * 100
full_m = both_m[("Miami-Dade", "721")].pct_change(12) * 100
fig, ax = plt.subplots(figsize=(9, 5))
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2022-03-31"), color="#F2F2F2")
ax.text(pd.Timestamp("2020-04-01"), -88, "COVID shock (left out of r)", fontsize=9, color="#666666", va="bottom")
ax.plot(full_m.index, full_m, color=GREY, lw=2, label="Miami-Dade")
ax.plot(full_k.index, full_k, color=BLUE, lw=2.5, label="Florida Keys")
ax.axhline(0, color="#BBBBBB", lw=1)
ax.set_ylim(-90, 100)
ax.set_ylabel("Hotel jobs, change vs. same month last year (%)")
r = corr.set_index("industry").loc["Hotels & lodging", "r_yoy_job_growth_ex_covid"]
ax.set_title(f"Keys and Miami hotel hiring rise and fall together (r = {r:.2f})")
ax.legend(frameon=False, loc="lower left")
fig.text(0.01, 0.01, "Source: BLS QCEW monthly employment, NAICS 721 Accommodation, private sector", fontsize=8, color="#666666")
save(fig, "6_hotel_job_growth_keys_vs_miami.png")

# Chart 7: pay growth vs rent, 2019 -> 2025
c = compare
def growth(col):
    return (c.loc[2025, col] / c.loc[2019, col] - 1) * 100
groups = ["Hotel pay", "Restaurant pay", "1-bedroom rent"]
keys_g = [growth("keys_hotel_weekly_wage"), growth("keys_restaurant_weekly_wage"), growth("keys_fmr_1br")]
mia_g = [growth("miami_hotel_weekly_wage"), growth("miami_restaurant_weekly_wage"), growth("miami_fmr_1br")]
fig, ax = plt.subplots(figsize=(9, 5))
x = range(len(groups))
b1 = ax.bar([i - 0.2 for i in x], keys_g, width=0.4, color=BLUE, label="Florida Keys")
b2 = ax.bar([i + 0.2 for i in x], mia_g, width=0.4, color=GREY, label="Miami-Dade")
for bars in (b1, b2):
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1, f"+{bar.get_height():.0f}%", ha="center", fontsize=10)
ax.set_xticks(list(x)); ax.set_xticklabels(groups)
ax.set_ylabel("Change 2019 to 2025 (%)")
ax.set_ylim(0, max(keys_g + mia_g) + 12)
ax.legend(frameon=False, loc="upper left")
ax.set_title("Miami raised hospitality pay faster, but its rent rose even faster")
fig.text(0.01, 0.01, "Sources: BLS QCEW (NAICS 7211 hotels, 7225 restaurants), HUD Fair Market Rents (FY2019, FY2025)",
         fontsize=8, color="#666666")
save(fig, "7_pay_and_rent_growth_keys_vs_miami.png")

# ---------------------------------------------------------------- headline numbers
r = afford
print("Restaurant pay 2015->2025: %+.0f%%, 2019->2025: %+.0f%%" % (
    (r.restaurant_weekly_wage[2025] / r.restaurant_weekly_wage[2015] - 1) * 100,
    (r.restaurant_weekly_wage[2025] / r.restaurant_weekly_wage[2019] - 1) * 100))
print("1BR rent FY2015->FY2025: %+.0f%%, FY2019->FY2025: %+.0f%%" % (
    (r.fmr_1br[2025] / r.fmr_1br[2015] - 1) * 100, (r.fmr_1br[2025] / r.fmr_1br[2019] - 1) * 100))
print("CPI 2015->2025: %+.0f%%, 2019->2025: %+.0f%%" % (
    (cpi[2025] / cpi[2015] - 1) * 100, (cpi[2025] / cpi[2019] - 1) * 100))
print("Rent share of restaurant pay: 2019 %.0f%%, 2025 %.0f%%" % (r.restaurant_rent_share_1br_pct[2019], r.restaurant_rent_share_1br_pct[2025]))
print("Rent share of hotel pay: 2019 %.0f%%, 2025 %.0f%%" % (r.hotel_rent_share_1br_pct[2019], r.hotel_rent_share_1br_pct[2025]))
print("Hourly needed for 1BR (FY2025): $%.2f vs restaurant avg weekly $%d" % (r.hourly_needed_1br_fulltime[2025], r.restaurant_weekly_wage[2025]))
print("L&H jobs 2019->2025: %d -> %d (%+.0f%%)" % (emp['1026'][2019], emp['1026'][2025], (emp['1026'][2025] / emp['1026'][2019] - 1) * 100))
print("Labor force 2019->2025: %.0f -> %.0f" % (market.monroe_labor_force[2019], market.monroe_labor_force[2025]))
print("Unemployment 2025 Monroe %.1f%% vs Florida %.1f%%" % (market.monroe_unemployment_rate_pct[2025], market.florida_unemployment_rate_pct[2025]))
print(workload[["bed_tax_2025_dollars_per_job"]].T.to_string())
s = season["Food services and drinking places"]
for y in (2023, 2024, 2025):
    peak = s[str(y)].max(); low = s[f"{y}-09-01"]
    print(f"{y} restaurants: peak {peak:.0f}, September {low:.0f}, drop {(1 - low / peak) * 100:.0f}%")
h = season["Accommodation"]
for y in (2023, 2024, 2025):
    print(f"{y} hotels: peak {h[str(y)].max():.0f}, September {h[f'{y}-09-01']:.0f}, drop {(1 - h[f'{y}-09-01'] / h[str(y)].max()) * 100:.0f}%")

print()
print(corr.to_string(index=False))
print(compare.loc[[2019, 2025], ["keys_hotel_weekly_wage", "miami_hotel_weekly_wage", "keys_restaurant_weekly_wage",
                                 "miami_restaurant_weekly_wage", "keys_fmr_1br", "miami_fmr_1br", "keys_hotel_jobs", "miami_hotel_jobs"]].T)
print("pay/rent growth 2019-2025  Keys:", [round(v) for v in keys_g], " Miami:", [round(v) for v in mia_g])
