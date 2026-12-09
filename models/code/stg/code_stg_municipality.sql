-- district_name が NULL の行（郡に属さない市と特別区）は LIKE が NULL になり、
-- 階層区分の CASE では最後の municipality に入る。
WITH renamed AS (
    SELECT
        source_sha256,
        source_row,
        "tiiki-code" AS area_code,
        "ken-code" AS prefecture_code,
        "ken-name" AS prefecture,
        -- sityouson-name1 は郡・振興局・政令市、sityouson-name3 は市区町村。sityouson-name2 は使われていない
        {{ clean_text('"sityouson-name1"') }} AS district_name,
        {{ clean_text('"sityouson-name3"') }} AS city_and_county,
        {{ clean_text('yomigana') }} AS name_kana,
        "sityouson-code" = '000' AS is_prefecture
    FROM {{ ref('code_raw_municipality') }}
)

SELECT
    source_sha256,
    source_row,
    area_code,
    prefecture_code,
    prefecture,
    district_name,
    city_and_county,
    name_kana,
    is_prefecture,
    CASE
        WHEN is_prefecture THEN 'prefecture'
        WHEN city_and_county IS NULL AND district_name LIKE '%市' THEN 'designated_city'
        WHEN city_and_county IS NULL THEN 'district'
        WHEN district_name LIKE '%市' THEN 'ward'
        ELSE 'municipality'
    END AS area_kind,
    -- district_name には郡名・振興局名・支庁名・政令市名・「特別区部」が同居している
    CASE WHEN district_name LIKE '%郡' THEN district_name END AS county,
    CASE
        WHEN district_name LIKE '%振興局' OR district_name LIKE '%支庁'
            THEN district_name
    END AS subprefecture_name,
    CASE WHEN district_name LIKE '%市' THEN district_name END AS designated_city
FROM renamed
