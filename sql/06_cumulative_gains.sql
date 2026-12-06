-- 06_cumulative_gains: if a team can only call the top X% of leads ordered by time on site,
-- what share of all enrolments does it reach? Running SUM() window over deciles.
-- Ties (many leads share the same time) are broken by lead_number so the result is repeatable.
-- This orders by ONE simple signal; the Counsellor Copilot model orders by a calibrated score.
WITH ranked AS (
    SELECT converted,
           NTILE(10) OVER (ORDER BY time_on_site_sec DESC, lead_number) AS decile   -- 1 = most engaged
    FROM leads
),
per_decile AS (
    SELECT decile, COUNT(*) AS leads, SUM(converted) AS enrolled
    FROM ranked GROUP BY decile
)
SELECT
    decile,
    SUM(leads)    OVER (ORDER BY decile)                                           AS cum_leads,
    SUM(enrolled) OVER (ORDER BY decile)                                           AS cum_enrolled,
    ROUND(100.0 * SUM(leads)    OVER (ORDER BY decile) / SUM(leads)    OVER (), 0) AS pct_of_leads_called,
    ROUND(100.0 * SUM(enrolled) OVER (ORDER BY decile) / SUM(enrolled) OVER (), 1) AS pct_of_enrolments_reached
FROM per_decile
ORDER BY decile;
