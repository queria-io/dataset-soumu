-- 産業連関表の対応表の「1/3」の分母は、日本標準産業分類の項目が分かれる部門の数と同じ
SELECT jsic_code, count(*) AS sectors, max(split_part(part, '/', 2)::INTEGER) AS parts
FROM {{ ref('classification_raw_correspondence') }}
WHERE target = 'io_2020'
GROUP BY jsic_code
HAVING count(*) <> coalesce(max(split_part(part, '/', 2)::INTEGER), 1)
