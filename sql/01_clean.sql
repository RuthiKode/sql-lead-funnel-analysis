-- 01_clean.sql: one clean view over the raw table.
-- The raw file uses 'Select' (the dropdown default) and blank strings for "not provided".
-- Treat both as NULL so they are not counted as real categories.
DROP VIEW IF EXISTS leads;
CREATE VIEW leads AS
SELECT
    "Prospect ID"                                         AS prospect_id,
    CAST("Lead Number" AS INTEGER)                        AS lead_number,
    "Lead Origin"                                         AS lead_origin,
    NULLIF("Lead Source", '')                             AS lead_source,
    CAST("Converted" AS INTEGER)                          AS converted,
    CAST("TotalVisits" AS REAL)                           AS total_visits,
    CAST("Total Time Spent on Website" AS INTEGER)        AS time_on_site_sec,
    CAST("Page Views Per Visit" AS REAL)                  AS pages_per_visit,
    NULLIF("Last Activity", '')                           AS last_activity,
    NULLIF(NULLIF("Specialization", ''), 'Select')        AS specialization,
    NULLIF(NULLIF("What is your current occupation", ''), 'Select') AS occupation,
    NULLIF("Tags", '')                                    AS tags,
    NULLIF("Lead Quality", '')                            AS lead_quality,
    NULLIF(NULLIF("City", ''), 'Select')                  AS city,
    "Do Not Email"                                        AS do_not_email,
    "Last Notable Activity"                               AS last_notable_activity
FROM leads_raw;
