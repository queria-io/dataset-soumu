SELECT
    c.target_classification,
    c.jsic_code,
    c.jsic_name,
    c.target_code,
    c.target_name,
    c.is_jsic_partial,
    c.is_target_partial,
    c.note,
    f.source_url,
    c.source_sha256,
    c.source_row
FROM {{ ref('classification_stg_correspondence') }} AS c
INNER JOIN {{ ref('classification_stg_source_file') }} AS f USING (target_classification)
ORDER BY c.target_classification, c.jsic_code, c.target_code
