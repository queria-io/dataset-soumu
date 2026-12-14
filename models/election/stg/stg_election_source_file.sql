select
    url as source_url,
    page_url,
    sha256,
    bytes,
    media_type,
    cast(retrieved_at as timestamptz) as retrieved_at,
    etag,
    last_modified,
    election_id,
    election_type,
    prefecture,
    block,
    rows,
    skipped_sheets,
    total_mismatches
from {{ ref('raw_election_source_file') }}
