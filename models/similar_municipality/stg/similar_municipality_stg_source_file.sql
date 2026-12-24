SELECT
    fiscal_year,
    file_kind,
    url AS source_url,
    page_url,
    sha256,
    bytes,
    media_type,
    retrieved_at::TIMESTAMPTZ AS retrieved_at,
    etag,
    last_modified
FROM {{ ref('similar_municipality_raw_source_file') }}
