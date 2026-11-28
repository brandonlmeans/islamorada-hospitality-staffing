# Who Can Afford to Work in the Keys?
### Hospitality staffing problems and solutions in Islamorada and Monroe County, FL

**Tools:** Python (pandas, matplotlib) · public data from BLS, HUD and FRED · SQL-ready tidy tables

## The question
Hotels and restaurants in Islamorada say they can't find or keep staff. Is that because there's more work than ever, because workers are leaving in the slow season, or because workers can't afford to live here? And what can employers actually do about it?

## Data
| Source | What it gives | Years |
|---|---|---|
| BLS Quarterly Census of Employment & Wages (QCEW), Monroe County | Jobs and average weekly wages for hotels (NAICS 7211), restaurants (7225) and all leisure & hospitality | 2014–2025 annual, 2023–Q1 2026 monthly |
| HUD Fair Market Rents, Monroe County | Typical rent for studio to 4-bedroom units | FY2010–FY2027 |
| BLS LAUS via FRED (FLMONR5URN, FLURN, FLMONR5LFN) | Unemployment rate and labor force, Monroe vs Florida | 2014–2026 |
| Florida Keys bed tax collections (from Project 1) | Tourism demand | 2015–2025 |
| BLS CPI-U | Inflation adjustment | 2015–2025 |

Islamorada isn't published separately in these sources, so the analysis uses Monroe County figures. Islamorada's employers hire from the same labor and rental market.

## Findings
**1. Rent has outrun pay since 2019.** From 2019 to 2025, the HUD 1-bedroom rent rose **53%** while restaurant pay rose **40%** and inflation **26%**. Pay did beat inflation, but not rent.

![Rent vs pay](charts/1_rent_vs_pay.png)

**2. A 1-bedroom takes 55% of an average restaurant worker's pay.** The affordable threshold is 30%. For hotel workers it's 43%, up from 38% in 2019. To afford a 1-bedroom alone at 30% of income, a full-time worker would need **$36.60 an hour** in FY2025, almost double the $19.80 an average restaurant worker earns.

![Rent share of pay](charts/2_rent_share_of_pay.png)

**3. There's almost no one left to hire.** Leisure & hospitality jobs reached a record **18,336** in 2025, up 22% from 2019. Monroe County unemployment was **2.8%**, below Florida's 3.9%, and it has stayed between about 2% and 3% since 2022. Employers are competing for the same small pool of workers.

![Jobs vs unemployment](charts/3_jobs_vs_unemployment.png)

**4. Staffing has caught up with tourism.** Inflation-adjusted bed tax per hospitality job peaked in 2021 ($5,220), when visitors returned faster than workers. By 2025 it was back to $3,372, close to the 2016–2019 level. The problem now is less about too many guests per worker and more about keeping the workers who are here.

**5. Every September the workforce shrinks.** Restaurant jobs fall 12–15% from spring peak to September each year (8,527 down to 7,244 in 2025). Hotels drop about 8–9%. Workers who are laid off or lose hours in the off-season may not come back, and the hiring cycle starts over every fall.

![Seasonality](charts/4_seasonality.png)

## Solutions for Islamorada employers
1. **Workforce housing.** Housing is the biggest gap in the data. Master-lease or buy units for staff, partner with other employers on shared housing, and use Monroe County's affordable/workforce housing programs and deed-restricted units.
2. **Pay that tracks rent, not just inflation.** Review wages against the local rent each year. Housing stipends or rent assistance can be targeted at the workers you most need to keep.
3. **Keep people through September.** Offer guaranteed minimum hours, cross-train staff between front desk, F&B and housekeeping so they can move where the work is, and schedule renovation and training work for the slow season.
4. **Make the commute workable.** Many workers live in Homestead/Florida City or Key Largo. Shuttles, carpools, gas or toll stipends and shift times that match the drive widen the hiring pool.
5. **Seasonal visa programs.** H-2B and J-1 workers can cover the winter peak, but they only work if housing is in place.
6. **Track turnover.** Measure 90-day retention, rehire rate after September, and cost per hire so solutions can be judged on results.

## Limitations
- County-level data; Islamorada-specific wages and rents may differ.
- QCEW wages are averages and include reported tips, so they mix part-time and full-time workers. Real hourly pay for a full-time server or front desk agent may be higher or lower.
- HUD Fair Market Rent is roughly the 40th-percentile rent and FY years don't line up exactly with calendar years. Actual Keys rents for available units are often higher.
- QCEW counts jobs where people work; LAUS counts residents. Commuters from Miami-Dade aren't in the Monroe labor force.
- The 2021 pay jump is partly because many lower-paid jobs disappeared during COVID, which raised the average.

## Repository structure
```
raw/      original downloads (BLS, HUD, FRED, bed tax)
clean/    tidy tables produced by the script
charts/   PNG charts
scripts/  analysis.py
```
Run with `python scripts/analysis.py`.
