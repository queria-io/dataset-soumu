{# pipelines/election.py が書いた、取り込む選挙の一覧を、そのまま読む。 #}

select *
from read_json(
    'data/election/elections.ndjson',
    columns = {
        election_id: 'VARCHAR',
        election_name: 'VARCHAR',
        chamber: 'VARCHAR',
        election_date: 'DATE',
        page_url: 'VARCHAR'
    },
    format = 'newline_delimited'
)
