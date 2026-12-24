SELECT
    m.fiscal_year,
    m.local_government_code,
    left(m.local_government_code, 5) AS city_code,
    m.prefecture,
    m.entity_name,
    CASE
        WHEN m.population_class IS NULL THEN m.municipality_group
        ELSE concat(m.municipality_group, m.population_class, '-', m.industry_class)
    END AS municipality_type,
    m.municipality_group,
    m.population_class,
    m.industry_class,
    NOT m.is_not_selected AS is_selected,
    f.source_url,
    m.source_sha256,
    m.source_row
FROM {{ ref('similar_municipality_stg_municipality') }} AS m
INNER JOIN {{ ref('similar_municipality_stg_source_file') }} AS f
    ON f.fiscal_year = m.fiscal_year AND f.sha256 = m.source_sha256
ORDER BY m.fiscal_year, m.local_government_code
