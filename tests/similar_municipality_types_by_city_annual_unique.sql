-- 1 年度の 1 つの団体に 1 行。類型は必ず入る
SELECT fiscal_year, local_government_code
FROM {{ ref('similar_municipality_types_by_city_annual') }}
GROUP BY ALL
HAVING count(*) > 1 OR count(municipality_type) = 0
