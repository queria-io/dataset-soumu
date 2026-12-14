{# pipelines/election.py が Excel から読んだ、開票区・候補者（政党）ごとの得票数を、そのまま読む。 #}

select *
from read_json(
    'data/election/votes.ndjson',
    columns = {
        election_id: 'VARCHAR',
        election_type: 'VARCHAR',
        prefecture: 'VARCHAR',
        district: 'VARCHAR',
        block: 'VARCHAR',
        counting_area: 'VARCHAR',
        counting_area_parent: 'VARCHAR',
        candidate_name: 'VARCHAR',
        candidate_name_source: 'VARCHAR',
        party: 'VARCHAR',
        votes: 'DOUBLE',
        source_sheet: 'VARCHAR',
        source_row: 'INTEGER',
        source_sha256: 'VARCHAR'
    },
    format = 'newline_delimited'
)
