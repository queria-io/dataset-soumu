-- 変更の履歴の都道府県名は、コード一覧の都道府県のどれかに当たる
SELECT prefecture
FROM {{ ref('code_municipality_changes') }}
WHERE prefecture_code IS NULL
