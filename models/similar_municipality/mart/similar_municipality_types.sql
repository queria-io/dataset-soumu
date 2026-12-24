SELECT
    t.fiscal_year,
    t.municipality_type,
    t.municipality_group,
    t.population_class,
    t.industry_class,
    t.population_min,
    t.population_max,
    t.secondary_tertiary_ratio_min,
    t.secondary_tertiary_ratio_max,
    t.tertiary_ratio_min,
    t.tertiary_ratio_max,
    t.population_census_year,
    t.industry_census_year,
    t.municipality_count,
    f.source_url,
    t.source_sha256
FROM {{ ref('similar_municipality_stg_type') }} AS t
INNER JOIN {{ ref('similar_municipality_stg_source_file') }} AS f
    ON f.fiscal_year = t.fiscal_year AND f.sha256 = t.source_sha256
ORDER BY t.fiscal_year, t.municipality_group, t.population_class, t.industry_class
