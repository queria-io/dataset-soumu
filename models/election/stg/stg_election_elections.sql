select election_id, election_name, chamber, election_date, page_url
from {{ ref('raw_election_elections') }}
