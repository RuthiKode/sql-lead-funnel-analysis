-- 02_data_quality: row count, duplicate IDs, and how much of each column is missing.
SELECT 'rows' AS check_name, COUNT(*) AS value FROM leads
UNION ALL SELECT 'distinct prospect_id', COUNT(DISTINCT prospect_id) FROM leads
UNION ALL SELECT 'distinct lead_number', COUNT(DISTINCT lead_number) FROM leads
UNION ALL SELECT 'overall converted (count)', SUM(converted) FROM leads
UNION ALL SELECT 'missing lead_source', SUM(lead_source IS NULL) FROM leads
UNION ALL SELECT 'missing specialization', SUM(specialization IS NULL) FROM leads
UNION ALL SELECT 'missing occupation', SUM(occupation IS NULL) FROM leads
UNION ALL SELECT 'missing city', SUM(city IS NULL) FROM leads
UNION ALL SELECT 'missing lead_quality', SUM(lead_quality IS NULL) FROM leads
UNION ALL SELECT 'missing tags', SUM(tags IS NULL) FROM leads;
