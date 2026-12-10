SELECT
    s.area_code,
    s.prefecture_code,
    s.prefecture,
    s.district_name,
    s.city_and_county,
    s.name_kana,
    s.is_prefecture,
    s.area_kind,
    -- 市区町村として数えるのは市区町村と政令指定都市。行政区と集計行は数えない
    s.area_kind IN ('municipality', 'designated_city') AS is_municipality,
    s.county,
    s.subprefecture_name,
    s.designated_city,
    -- 行政区はその市のコード、市区町村と政令指定都市は自分自身（特別区も自分自身）
    CASE
        WHEN s.area_kind = 'ward' THEN p.area_code
        WHEN s.area_kind IN ('municipality', 'designated_city') THEN s.area_code
    END AS city_code,
    s.source_sha256
FROM {{ ref('code_stg_municipality') }} s
LEFT JOIN {{ ref('code_stg_municipality') }} p
    ON s.area_kind = 'ward'
    AND p.area_kind = 'designated_city'
    AND p.prefecture_code = s.prefecture_code
    AND p.district_name = s.district_name
