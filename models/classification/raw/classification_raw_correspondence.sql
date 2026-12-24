-- 対応表の行。part は産業連関表の対応表の「1/3」（日本標準産業分類の項目を分けた何番目か）
SELECT *
FROM read_json(
    'data/classification/correspondence.ndjson',
    columns = {
        target: 'VARCHAR',
        source_sha256: 'VARCHAR',
        source_row: 'INTEGER',
        jsic_code: 'VARCHAR',
        jsic_name: 'VARCHAR',
        code: 'VARCHAR',
        name: 'VARCHAR',
        part: 'VARCHAR',
        note: 'VARCHAR'
    },
    format = 'newline_delimited'
)
