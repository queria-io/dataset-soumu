-- 1 つの組は 1 行。コードの桁数が違う行も出す
SELECT target_classification, jsic_code, target_code
FROM {{ ref('classification_industry_correspondences') }}
GROUP BY ALL
HAVING count(*) > 1
    OR NOT regexp_full_match(jsic_code, '\d{4}')
    OR NOT regexp_full_match(target_code, if(target_classification = 'io_2020', '\d{6}', '\d{4}'))
