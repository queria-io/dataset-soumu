-- 定義がある年度の団体の類型は、定義の表にある
SELECT m.fiscal_year, m.local_government_code, m.municipality_type
FROM {{ ref('similar_municipality_types_by_city_annual') }} AS m
LEFT JOIN {{ ref('similar_municipality_types') }} AS t USING (fiscal_year, municipality_type)
WHERE t.municipality_type IS NULL
    AND m.fiscal_year IN (SELECT fiscal_year FROM {{ ref('similar_municipality_types') }})
