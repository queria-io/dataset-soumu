{# pipelines/election.py が書いた、取得した Excel の一覧を、そのまま読む。 #}

select *
from read_json(
    'data/election/source_file.ndjson',
    columns = {
        url: 'VARCHAR',
        page_url: 'VARCHAR',
        sha256: 'VARCHAR',
        bytes: 'BIGINT',
        media_type: 'VARCHAR',
        retrieved_at: 'VARCHAR',
        etag: 'VARCHAR',
        last_modified: 'VARCHAR',
        election_id: 'VARCHAR',
        election_type: 'VARCHAR',
        prefecture: 'VARCHAR',
        block: 'VARCHAR',
        rows: 'BIGINT',
        skipped_sheets: 'VARCHAR[]',
        total_mismatches: 'STRUCT(sheet VARCHAR, "column" VARCHAR, areas_sum DOUBLE, total_row DOUBLE)[]'
    },
    format = 'newline_delimited'
)
