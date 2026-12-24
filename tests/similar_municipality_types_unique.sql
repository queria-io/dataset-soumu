-- 1 年度の 1 つの類型に 1 行
SELECT fiscal_year, municipality_type
FROM {{ ref('similar_municipality_types') }}
GROUP BY ALL
HAVING count(*) > 1
