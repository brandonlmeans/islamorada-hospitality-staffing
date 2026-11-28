# Who Can Afford to Work in the Keys?
### Hospitality staffing problems and solutions in Islamorada and Monroe County, FL

**Tools:** Python (pandas, matplotlib) · Tableau Public · public data from BLS, HUD and FRED

**[View the interactive dashboard on Tableau Public](https://public.tableau.com/app/profile/brandon.means/viz/IslamoradaHospitalityStaffingWhoCanAffordtoWorkintheKeys/WhoCanAffordtoWorkintheKeysIslamoradaHospitalityStaffing)**

## The question
Hotels and restaurants in Islamorada say they can't find or keep staff. Is that because there's more work than ever, because workers are leaving in the slow season, or because workers can't afford to live here? How does the Keys labor market move with Miami-Dade, the big market next door that it competes with for workers? And what can employers actually do about it?

## Data
| Source | What it gives | Years |
|---|---|---|
| BLS Quarterly Census of Employment & Wages (QCEW), Monroe County | Jobs and average weekly wages for hotels (NAICS 7211), restaurants (7225) and all leisure & hospitality | 2014–2025 annual, 2023–Q1 2026 monthly |
| HUD Fair Market Rents, Monroe County | Typical rent for studio to 4-bedroom units | FY2010–FY2027 |
| BLS LAUS via FRED (FLMONR5URN, FLURN, FLMONR5LFN) | Unemployment rate and labor force, Monroe vs Florida | 2014–2026 |
| Florida Keys bed tax collections (from Project 1) | Tourism demand | 2015–2025 |
| BLS CPI-U | Inflation adjustment | 2015–2025 |
| Same BLS QCEW, HUD and FRED series for Miami-Dade County (FLMIAM6URN, FLMIAM6LFN) | Comparison market | 2014–2026 |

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

## Keys vs. Miami-Dade
Many Keys workers live in south Miami-Dade, and Keys employers compete with Miami hotels and restaurants for the same people. So I compared the two counties.

**How closely they move together (correlation, r)**
| Measure | r | What it means |
|---|---|---|
| Hotel job growth (year-over-year, COVID period excluded) | **0.83** | When Miami hotels add or cut jobs, Keys hotels usually do too. Regional tourism drives both |
| Restaurant job growth (same method) | 0.44 | Much weaker. Keys restaurants follow local conditions more than Miami's |
| Seasonal shape, hotels | **0.97** | Same calendar: busy January–April, slow September–October |
| Unemployment rate (monthly, COVID excluded) | **0.79** | One regional labor market. When Miami is tight, the Keys are too |

**6. The Keys have the same seasons as Miami, but much deeper.** From the spring peak to September, Keys hotel jobs swing 8.7 points and restaurant jobs 13.2 points. In Miami the swings are 5.1 and 3.8. A Keys worker is far more likely to lose hours in the fall than a Miami worker doing the same job.

![Seasonality Keys vs Miami](charts/5_seasonality_keys_vs_miami.png)

**7. Hotel hiring rises and falls together.** Outside the COVID period, year-over-year hotel job growth in the two counties has a correlation of 0.83. Since 2019, though, Keys hotel jobs grew 29% while Miami's are still 10% below 2019.

![Hotel job growth](charts/6_hotel_job_growth_keys_vs_miami.png)

**8. The Keys pay premium has disappeared for hotel workers.** In 2019, average hotel pay was the same in both counties (about $745 a week). By 2025, Miami paid **$1,091** and the Keys **$1,028**. Restaurant pay in the Keys is still higher ($792 vs $745), but the gap shrank from $77 to $47 a week. Miami raised pay faster, but its 1-bedroom rent rose even faster (+65% vs +53%). In FY2025 the two counties had nearly the same 1-bedroom rent (about $1,900).

![Pay and rent growth](charts/7_pay_and_rent_growth_keys_vs_miami.png)

**What this means:** a worker can now earn about the same or more in a Miami hotel, pay about the same rent, and skip a commute of an hour or more down US-1. And with Miami unemployment also around 2–3%, Miami doesn't have a pool of unemployed workers for the Keys to draw from. Keys employers have to offer a reason to make the drive, and housing is the strongest one.

## Solutions for Islamorada employers
1. **Workforce housing.** Housing is the biggest gap in the data. Master-lease or buy units for staff, partner with other employers on shared housing, and use Monroe County's affordable/workforce housing programs and deed-restricted units.
2. **Pay that tracks rent and Miami, not just inflation.** Review wages each year against local rent and against Miami-Dade hotel and restaurant pay, since Miami now pays hotel workers more. Housing stipends or rent assistance can be targeted at the workers you most need to keep.
3. **Keep people through September.** Offer guaranteed minimum hours, cross-train staff between front desk, F&B and housekeeping so they can move where the work is, and schedule renovation and training work for the slow season.
4. **Make the commute worth it.** Many workers live in Homestead/Florida City or Key Largo. Because Miami jobs pay about the same without the drive, shuttles, carpools, gas stipends, paid drive time and shift times that match the drive matter more.
5. **Seasonal visa programs.** H-2B and J-1 workers can cover the winter peak, but they only work if housing is in place.
6. **Track turnover.** Measure 90-day retention, rehire rate after September, and cost per hire so solutions can be judged on results.

## Limitations
- County-level data; Islamorada-specific wages and rents may differ.
- QCEW wages are averages and include reported tips, so they mix part-time and full-time workers. Real hourly pay for a full-time server or front desk agent may be higher or lower.
- HUD Fair Market Rent is roughly the 40th-percentile rent and FY years don't line up exactly with calendar years. Actual Keys rents for available units are often higher.
- QCEW counts jobs where people work; LAUS counts residents. Commuters from Miami-Dade aren't in the Monroe labor force.
- Correlation is not causation. The Keys and Miami move together mostly because they share tourists, weather and the regional economy, not because one causes the other.
- Miami-Dade's Fair Market Rent covers the whole metro area. Homestead and Florida City, where many Keys workers live, are usually cheaper than the Miami average.
- The 2021 pay jump is partly because many lower-paid jobs disappeared during COVID, which raised the average.

## Repository structure
```
raw/      original downloads (BLS, HUD, FRED, bed tax) for Monroe and Miami-Dade
clean/    tidy tables produced by the script
charts/   PNG charts
tableau/  data file behind the Tableau dashboard
scripts/  analysis.py (analysis + charts), build_summary_docx.js (Word summary)
```
Run with `python scripts/analysis.py`.
