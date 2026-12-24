-- 一覧表の団体を類型ごとに数えると、類型の設定の表の該当団体数と一致する
SELECT t.fiscal_year, t.municipality_type, t.municipality_count, count(m.local_government_code) AS listed
FROM {{ ref('similar_municipality_types') }} AS t
LEFT JOIN {{ ref('similar_municipality_types_by_city_annual') }} AS m USING (fiscal_year, municipality_type)
WHERE t.municipality_count IS NOT NULL
GROUP BY ALL
HAVING listed <> t.municipality_count
