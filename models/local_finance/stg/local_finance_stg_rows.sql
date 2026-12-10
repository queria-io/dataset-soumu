SELECT
    source_sha256,
    source_row,
    pref_name AS prefecture,
    entity_name,
    lg_code AS local_government_code
FROM {{ ref('local_finance_raw_rows') }}
