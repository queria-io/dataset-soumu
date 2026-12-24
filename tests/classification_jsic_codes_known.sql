-- 令和 5 年改定の対応表には、平成 25 年改定の全項目がある（対応の無くなった 3311・3312 を除く）。
-- ほかの対応表に出る平成 25 年改定のコードが、そこに無ければ読み違い
SELECT DISTINCT jsic_code
FROM {{ ref('classification_industry_correspondences') }}
WHERE jsic_code NOT IN ('3311', '3312')
    AND jsic_code NOT IN (
        SELECT jsic_code
        FROM {{ ref('classification_industry_correspondences') }}
        WHERE target_classification = 'jsic_2023'
    )
