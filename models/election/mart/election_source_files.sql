select * from {{ ref('stg_election_source_file') }}
order by election_id, election_type, prefecture, block
