-- 開票区の名前が標準地域コードの一覧と合わない行。合わない開票区は area_code が NULL のまま公開するので、警告にとどめる
{{ config(severity = 'warn') }}
SELECT election_id, prefecture, counting_area, count(*) AS rows
FROM {{ ref('election_votes_by_area') }}
WHERE area_code IS NULL
GROUP BY ALL
