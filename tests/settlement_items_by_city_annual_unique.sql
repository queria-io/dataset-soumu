-- 1 団体・1 年度・1 項目に 1 行
SELECT fiscal_year, prefecture, entity_name, section, item
FROM {{ ref('local_finance_settlement_items_by_city_annual') }}
GROUP BY ALL
HAVING count(*) > 1
