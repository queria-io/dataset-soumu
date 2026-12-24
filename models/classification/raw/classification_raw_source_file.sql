SELECT *
FROM read_json(
    'data/classification/source_file.ndjson',
    columns = {
        target: 'VARCHAR',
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
