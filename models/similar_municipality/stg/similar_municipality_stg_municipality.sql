-- 年度によって、類型は 1 つの列（「都市Ⅳ－３」「Ⅳ - ３」）か、人口類型と産業構造類型の 2 つの列にある。
-- 政令指定都市・中核市などの印は、類型の列か、行政区分の列（文字か 1〜6 の番号）にある。
WITH cleaned AS (
    SELECT
        fiscal_year,
        source_sha256,
        source_row,
        lpad(translate(code, '０１２３４５６７８９', '0123456789'), 6, '0') AS local_government_code,
        {{ clean_text('prefecture') }} AS prefecture,
        {{ clean_text('entity_name') }} AS entity_name,
        not_selected IS NOT NULL OR coalesce(remark = '※', false) AS is_not_selected,
        translate(city_kind, '１２３４５６', '123456') AS city_kind,
        -- 2016 年度の北九州市は、原典の類型の欄が「c」になっている
        CASE
            WHEN fiscal_year = 2016 AND code = '401005' AND municipality_type = 'c' THEN '政令指定都市'
            ELSE translate(
                regexp_replace(
                    coalesce(municipality_type, concat(population_class, industry_class)),
                    '[\s　－-]', '', 'g'
                ),
                '０１２３', '0123'
            )
        END AS type_text
    FROM {{ ref('similar_municipality_raw_municipality') }}
),

grouped AS (
    SELECT
        *,
        CASE
            WHEN city_kind IN ('1', '政', '政令指定都市') OR type_text IN ('大都市', '政令指定都市') THEN '政令指定都市'
            WHEN city_kind IN ('2', '区', '特別区') OR type_text = '特別区' THEN '特別区'
            WHEN city_kind IN ('3', '中', '中核市') OR type_text = '中核市' THEN '中核市'
            WHEN type_text = '施行時特例市' THEN '施行時特例市'
            WHEN city_kind IN ('4', '特', '特例市') OR type_text = '特例市' THEN '特例市'
            WHEN entity_name LIKE '%市' THEN '都市'
            ELSE '町村'
        END AS municipality_group
    FROM cleaned
)

-- 2016 年度の宮城県は、富谷市が町から市になった年で、原典の富谷市から大郷町までの 15 団体の
-- 団体コードが 1 行ずつずれている。団体名は正しいので、翌年度の同じ名前の団体のコードを使う。
SELECT
    fiscal_year,
    source_sha256,
    source_row,
    CASE
        WHEN fiscal_year = 2016 AND prefecture = '宮城県' THEN (
            SELECT n.local_government_code
            FROM grouped AS n
            WHERE n.fiscal_year = 2017 AND n.prefecture = g.prefecture AND n.entity_name = g.entity_name
        )
        ELSE local_government_code
    END AS local_government_code,
    prefecture,
    entity_name,
    is_not_selected,
    municipality_group,
    CASE WHEN municipality_group IN ('都市', '町村') THEN regexp_extract(type_text, '([Ⅰ-Ⅴ])[0-3]$', 1) END AS population_class,
    CASE WHEN municipality_group IN ('都市', '町村') THEN regexp_extract(type_text, '[Ⅰ-Ⅴ]([0-3])$', 1)::INTEGER END AS industry_class
FROM grouped AS g
