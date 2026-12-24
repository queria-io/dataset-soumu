SELECT
    target AS target_classification,
    jsic_code,
    jsic_name,
    code AS target_code,
    name AS target_name,
    -- 相手の分類の 2 つ以上の項目に分かれる・2 つ以上の項目から集まるときは、項目の一部どうしの対応
    count(*) OVER (PARTITION BY target, jsic_code) > 1 AS is_jsic_partial,
    count(*) OVER (PARTITION BY target, code) > 1 AS is_target_partial,
    note,
    source_sha256,
    source_row
FROM {{ ref('classification_raw_correspondence') }}
