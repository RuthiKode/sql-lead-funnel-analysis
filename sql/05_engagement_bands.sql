-- 05_engagement_bands: conversion by time spent on the website, in fixed bands.
-- Fixed bands (not NTILE) because about 1,100 leads have exactly 0 seconds: NTILE would split those
-- ties arbitrarily and give a misleading pattern.
SELECT
    CASE
        WHEN time_on_site_sec = 0    THEN '1) 0 sec (no site visit logged)'
        WHEN time_on_site_sec <= 300 THEN '2) 1-300 sec'
        WHEN time_on_site_sec <= 700 THEN '3) 301-700 sec'
        WHEN time_on_site_sec <= 1100 THEN '4) 701-1100 sec'
        ELSE                              '5) over 1100 sec'
    END                                    AS time_band,
    COUNT(*)                               AS leads,
    SUM(converted)                         AS enrolled,
    ROUND(100.0 * AVG(converted), 1)       AS conversion_pct
FROM leads
GROUP BY time_band
ORDER BY time_band;
