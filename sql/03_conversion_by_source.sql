-- 03_conversion_by_source: volume share vs conversion rate per lead source.
-- Window function SUM() OVER () gives each source's share of all leads without a second query.
SELECT
    COALESCE(lead_source, '(missing)')                         AS lead_source,
    COUNT(*)                                                   AS leads,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)         AS pct_of_all_leads,
    SUM(converted)                                             AS enrolled,
    ROUND(100.0 * SUM(converted) / COUNT(*), 1)                AS conversion_pct
FROM leads
GROUP BY lead_source
HAVING COUNT(*) >= 100              -- ignore tiny sources: rates on a handful of leads are noise
ORDER BY conversion_pct DESC;
