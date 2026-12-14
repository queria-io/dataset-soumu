select * from {{ ref('stg_election_elections') }}
order by election_date
