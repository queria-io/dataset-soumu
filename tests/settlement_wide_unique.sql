-- 横持ちのテーブルで 1 団体・1 年度・1 表が 1 行になる（区分・団体コード・年度のページが 1 つ）
SELECT section, fiscal_year, prefecture, entity_name
FROM {{ ref('local_finance_settlement_items_by_city_annual') }}
GROUP BY ALL
HAVING count(DISTINCT (entity_group, local_government_code, page_url)) > 1
