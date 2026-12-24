-- 類型の設定の表の、区切りの値と該当団体数
SELECT *
FROM read_json(
    'data/similar_municipality/definition.ndjson',
    columns = {
        fiscal_year: 'INTEGER',
        source_sha256: 'VARCHAR',
        city_population: 'INTEGER[]',
        city_ratio: 'INTEGER[]',
        town_population: 'INTEGER[]',
        town_ratio: 'INTEGER[]',
        population_census_year: 'INTEGER',
        industry_census_year: 'INTEGER',
        municipality_counts: 'MAP(VARCHAR, INTEGER)'
    },
    format = 'newline_delimited'
)
