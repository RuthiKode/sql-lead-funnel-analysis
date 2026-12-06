# SQL Lead Funnel Analysis

A SQL-first analysis of an edtech lead funnel: where do enrolments come from, which signals separate buyers
from browsers, and which columns should never be used to predict conversion.

**Data:** the public Kaggle "Lead Scoring" dataset (X Education): 9,240 leads, 3,561 enrolled (38.5%).
The CSV is not included here; download it from Kaggle and pass its path to `build_db.py`.
This is the same dataset as my [Counsellor Copilot](https://github.com/RuthiKode/counsellor-copilot) project, which
builds a calibrated model on it. This repo is the SQL side: the questions are answered with queries only.

**Tools:** SQLite (via Python's standard library) and plain SQL for the analysis; Excel (built with openpyxl) for the dashboard. No pandas.

## Run it
```
python build_db.py path/to/Leads.csv     # loads the raw CSV into leads.db
python run_queries.py                    # runs sql/*.sql, writes results/*.csv and results/all_results.md
python build_dashboard.py                # needs openpyxl (pip install openpyxl); writes dashboard/Lead_Funnel_Dashboard.xlsx
```

## Excel dashboard
`dashboard/Lead_Funnel_Dashboard.xlsx` turns the query results into a one-page Excel dashboard: KPI tiles (leads,
enrolled, conversion rate) and five native Excel charts (conversion by source, origin, time on site and counsellor
tag, plus cumulative gains against random order). Rebuild it with `python build_dashboard.py` after `run_queries.py`.
It is an Excel dashboard, not a Power BI or Tableau one.

![Conversion by lead source](dashboard/chart_source.png)
![Cumulative gains](dashboard/chart_cumulative_gains.png)

## What each query does
| File | Question | SQL used |
|---|---|---|
| `01_clean.sql` | One clean view: "Select" and blanks become NULL | VIEW, NULLIF, CAST |
| `02_data_quality.sql` | Duplicates? How much is missing? | UNION ALL, conditional SUM |
| `03_conversion_by_source.sql` | Volume share vs conversion by lead source | GROUP BY, HAVING, `SUM() OVER ()` |
| `04_conversion_by_origin.sql` | How does the way a lead arrived affect conversion? | CTE, lift vs overall rate |
| `05_engagement_bands.sql` | Does time on the website matter? | CASE bands |
| `06_cumulative_gains.sql` | If we call only the most engaged X% of leads, what share of enrolments do we reach? | NTILE, running `SUM() OVER` |
| `07_segments_occupation_specialization.sql` | Best and worst occupation x specialization groups | CTE, RANK, minimum group size |
| `08_leakage_check_tags.sql` | Which column almost "knows" the answer? | GROUP BY, HAVING |
| `09_zero_time_confound.sql` | Why do leads with no site time convert so well? | WHERE + GROUP BY |

## Findings (all numbers are from `results/all_results.md`)
1. **Two small sources drive a big share of enrolments.** Welingak Website (142 leads, 98.6% enrolled) and Reference
   (534 leads, 91.8%) are only 7.3% of leads but 630 of the 3,561 enrolments (17.7%). Google is the biggest source
   (31.4% of leads) and converts at 40.0%; Olark Chat is 19.2% of leads and converts at 25.5%.
2. **Leads added through the add-form convert at 92.5%** but are only 7.8% of volume. Landing-page leads
   (52.9% of volume) convert at 36.2%, API leads (38.7%) at 31.1%.
3. **Time on site separates buyers from browsers, with a twist.** Over 700 seconds on site converts at about 69%.
   1 to 300 seconds converts at only 14.0%. But the 2,193 leads with 0 seconds convert at 41.8%. Splitting them by
   origin (query 09) shows why: the 557 zero-time leads from the add-form convert at 93.2%, while the 1,603 zero-time
   API leads convert at 24.2%. Zero time means "never browsed the site", not "not interested".
4. **A single simple signal already helps prioritise calls.** Ordering by time on site, the top 30% of leads reach
   54.1% of enrolments and the top 50% reach 65.2%. (One raw signal on the full dataset; this is not the model's
   held-out result.)
5. **Working professionals in management specialisations convert at 88.9% to 98.8%** (groups of 80 to 115 leads).
   The lowest groups, all unemployed, convert at 34.7% to 37.9%.
6. **Some columns must not be used for prediction.** The `Tags` column holds counsellor notes written after contact.
   "Closed by Horizzon" converts at 99.4%, "Will revert after reading the email" at 96.9%, while "Already a student"
   is at 0.6%. A model fed this column would look brilliant and be useless on new leads. This is the same kind of
   leakage I audited in the Counsellor Copilot project.
7. **Missing data is large.** Lead quality is missing for 51.6% of leads, city 39.7%, specialisation 36.6%,
   tags 36.3%, occupation 29.1%. The dataset has no duplicate lead IDs.

## Limits
- Observational data: these are patterns, not causes. A high-converting source may simply attract better-fit leads.
- Segment results use groups of at least 50 leads (100 for sources and tags); small groups are excluded as noise.
- Single dataset from one company, so the numbers will not transfer to other funnels.
