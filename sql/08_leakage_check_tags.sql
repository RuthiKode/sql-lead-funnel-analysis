-- 08_leakage_check: which columns almost "know" the answer? If a column is filled in AFTER the
-- outcome is known, conversion within its values is close to 0% or 100%. Those columns should
-- not be used to predict conversion. Here: the Tags column (values written by counsellors).
SELECT
    tags,
    COUNT(*)                                   AS leads,
    ROUND(100.0 * AVG(converted), 1)           AS conversion_pct
FROM leads
WHERE tags IS NOT NULL
GROUP BY tags
HAVING COUNT(*) >= 100
ORDER BY conversion_pct DESC;
