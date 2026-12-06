-- 04_conversion_by_origin: how the lead arrived (form fill, chat/API, import...).
-- lift_vs_overall = this origin's conversion rate divided by the overall rate.
WITH overall AS (SELECT 1.0 * SUM(converted) / COUNT(*) AS rate FROM leads)
SELECT
    l.lead_origin,
    COUNT(*)                                                        AS leads,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM leads), 1)       AS pct_of_all_leads,
    ROUND(100.0 * SUM(l.converted) / COUNT(*), 1)                   AS conversion_pct,
    ROUND(1.0 * SUM(l.converted) / COUNT(*) / o.rate, 2)            AS lift_vs_overall
FROM leads l, overall o
GROUP BY l.lead_origin
ORDER BY conversion_pct DESC;
