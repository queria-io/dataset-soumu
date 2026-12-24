-- 都道府県別団体名一覧表の団体の行を、セルの値のまま読む
SELECT *
FROM read_json(
    'data/similar_municipality/municipality.ndjson',
    columns = {
        fiscal_year: 'INTEGER',
        source_sha256: 'VARCHAR',
        source_row: 'INTEGER',
        code: 'VARCHAR',
        prefecture: 'VARCHAR',
        entity_name: 'VARCHAR',
        not_selected: 'VARCHAR',
        remark: 'VARCHAR',
        city_kind: 'VARCHAR',
        municipality_type: 'VARCHAR',
        population_class: 'VARCHAR',
        industry_class: 'VARCHAR'
    },
    format = 'newline_delimited'
)
