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
