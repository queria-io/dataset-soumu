-- 市町村別決算状況調の国勢調査人口を定義の区切りに当てはめると、一覧表の人口の類型になる。
-- 団体名も合わせる（原典の団体コードと団体名の行がずれていれば見つかる）
SELECT m.fiscal_year, m.local_government_code, m.entity_name, o.entity_name AS overview_name, m.municipality_type, o."国勢調査人口"
FROM {{ ref('similar_municipality_types_by_city_annual') }} AS m
INNER JOIN {{ ref('similar_municipality_types') }} AS t USING (fiscal_year, municipality_type)
INNER JOIN {{ ref('local_finance_overview_by_city_annual') }} AS o USING (fiscal_year, local_government_code)
WHERE translate(m.entity_name, 'ヶ檜', 'ケ桧') <> translate(o.entity_name, 'ヶ檜', 'ケ桧')
    OR (t.population_class IS NOT NULL AND NOT (
        o."国勢調査人口" >= coalesce(t.population_min, 0)
        AND o."国勢調査人口" < coalesce(t.population_max, 'infinity'::DOUBLE)
    ))
