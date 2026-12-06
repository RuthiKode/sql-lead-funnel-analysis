-- 09_zero_time_confound: leads with 0 seconds on site convert at a surprisingly high rate.
-- Split them by how they arrived to see why (leads added by staff or references never browse the site).
SELECT
    lead_origin,
    COUNT(*)                           AS zero_time_leads,
    ROUND(100.0 * AVG(converted), 1)   AS conversion_pct
FROM leads
WHERE time_on_site_sec = 0
GROUP BY lead_origin
ORDER BY zero_time_leads DESC;
