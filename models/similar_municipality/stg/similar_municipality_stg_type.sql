-- 区切りの値から、類型ごとの範囲を作る。範囲は「下限以上・上限未満」で、限りが無い側は NULL。
WITH definition AS (
    SELECT * FROM {{ ref('similar_municipality_raw_definition') }}
),

group_definition AS (
    SELECT fiscal_year, '都市' AS municipality_group, city_population AS population, city_ratio AS ratio
    FROM definition
    UNION ALL
    SELECT fiscal_year, '町村', town_population, town_ratio
    FROM definition
),

population AS (
    SELECT
        fiscal_year,
        municipality_group,
        ratio,
        ['Ⅰ', 'Ⅱ', 'Ⅲ', 'Ⅳ', 'Ⅴ'][i] AS population_class,
        population[i - 1] AS population_min,
        population[i] AS population_max
    FROM group_definition, unnest(range(1, len(population) + 2)) AS t (i)
),

-- 都市は 0〜3、町村は 0〜2。ratio は都市が [Ⅱ次・Ⅲ次, 3 と 2 の境のⅢ次, 1 と 0 の境のⅢ次]、町村が [Ⅱ次・Ⅲ次, 2 と 1 の境のⅢ次]
classed AS (
    SELECT
        p.* EXCLUDE (ratio),
        c.industry_class,
        CASE WHEN c.is_high THEN ratio[1] END AS secondary_tertiary_ratio_min,
        CASE WHEN NOT c.is_high THEN ratio[1] END AS secondary_tertiary_ratio_max,
        CASE WHEN c.is_tertiary_high THEN ratio[c.tertiary] END AS tertiary_ratio_min,
        CASE WHEN NOT c.is_tertiary_high THEN ratio[c.tertiary] END AS tertiary_ratio_max
    FROM population AS p
    INNER JOIN (
        VALUES
            ('都市', 3, true, true, 2),
            ('都市', 2, true, false, 2),
            ('都市', 1, false, true, 3),
            ('都市', 0, false, false, 3),
            ('町村', 2, true, true, 2),
            ('町村', 1, true, false, 2),
            ('町村', 0, false, NULL, NULL)
    ) AS c (municipality_group, industry_class, is_high, is_tertiary_high, tertiary)
        USING (municipality_group)
),

-- 政令指定都市・特別区・中核市・特例市（2015 年度から施行時特例市）は、人口と産業構造で分けず 1 類型
single AS (
    SELECT fiscal_year, unnest(['政令指定都市', '特別区', '中核市', if(fiscal_year >= 2015, '施行時特例市', '特例市')]) AS municipality_group
    FROM definition
),

types AS (
    SELECT concat(municipality_group, population_class, '-', industry_class) AS municipality_type, *
    FROM classed
    UNION ALL BY NAME
    SELECT municipality_group AS municipality_type, *
    FROM single
)

SELECT
    t.*,
    if(t.population_class IS NULL, NULL, d.population_census_year) AS population_census_year,
    if(t.population_class IS NULL, NULL, d.industry_census_year) AS industry_census_year,
    d.municipality_counts[t.municipality_type] AS municipality_count,
    d.source_sha256
FROM types AS t
INNER JOIN definition AS d USING (fiscal_year)
