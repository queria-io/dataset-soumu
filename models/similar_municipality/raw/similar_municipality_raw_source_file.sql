SELECT *
FROM read_json(
    'data/similar_municipality/source_file.ndjson',
    columns = {
        fiscal_year: 'INTEGER',
        file_kind: 'VARCHAR',
        url: 'VARCHAR',
        page_url: 'VARCHAR',
        sha256: 'VARCHAR',
        bytes: 'BIGINT',
        media_type: 'VARCHAR',
        retrieved_at: 'VARCHAR',
        etag: 'VARCHAR',
        last_modified: 'VARCHAR'
    },
    format = 'newline_delimited'
)
