-- 07_segments: best and worst occupation x specialization pairs, with a minimum group size.
-- RANK() within the result lets us read off the top and bottom without sorting twice.
WITH seg AS (
    SELECT occupation, specialization,
           COUNT(*) AS leads,
           ROUND(100.0 * AVG(converted), 1) AS conversion_pct
    FROM leads
    WHERE occupation IS NOT NULL AND specialization IS NOT NULL
    GROUP BY occupation, specialization
    HAVING COUNT(*) >= 50
),
ranked AS (
    SELECT *, RANK() OVER (ORDER BY conversion_pct DESC) AS rnk_best,
              RANK() OVER (ORDER BY conversion_pct ASC)  AS rnk_worst
    FROM seg
)
SELECT occupation, specialization, leads, conversion_pct,
       CASE WHEN rnk_best <= 5 THEN 'top 5' ELSE 'bottom 5' END AS group_label
FROM ranked
WHERE rnk_best <= 5 OR rnk_worst <= 5
ORDER BY conversion_pct DESC;
