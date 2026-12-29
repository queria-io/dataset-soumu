---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: local_finance.expenditure_breakdown_by_city_annual
title:
  ja: 市町村別決算状況調 町村の歳出（2006 年度まで）（市区町村別・年度別）
  en: Survey of Settlement of Accounts of Municipalities, Expenditures of Towns and
    Villages up to Fiscal 2006 (by City and Fiscal Year)
description:
  ja: '総務省「市町村別決算状況調」の Excel の「歳出内訳」の表を、1 行が 1 団体・1 年度、列が項目の横持ちにしたテーブルです。2006 年度までの町村の
    Excel にある、目的別・性質別の歳出と地方債現在高などをまとめた表を持ちます。


    - 値は settlement_items_by_city_annual の value と同じです。列名は settlement_items_by_city_annual
    の item で、見出しを親から順に「/」で連結した名前です

    - 列は最新の年度の Excel の並びで、最新の年度に無い項目はその後ろにあります。項目は年度によって追加・廃止・改称されるので、その年度の Excel
    に無い項目は NULL です

    - 2006 年度までの Excel には団体コードが無いので、local_government_code と city_code はすべて NULL です。その年度のコードは
    codh.city.municipalities（歴史的行政区域）と都道府県名・団体名・有効期間で結合すると取得できます


    そのほかの注意は、このテーブルのガイドにあります。'
  en: 'The "Expenditure Breakdown" table of the Excel files of the Survey of Settlement
    of Accounts of Municipalities (Ministry of Internal Affairs and Communications),
    in wide form: one row per entity and fiscal year, one column per item. It has
    the combined table of expenditures by purpose and by nature, outstanding local
    bonds, and other items in the Excel files for towns and villages up to fiscal
    2006.


    - Values are the same as `value` in `settlement_items_by_city_annual`. The column
    names are the `item` of `settlement_items_by_city_annual`, which are the headings
    joined with "/" starting from the parent

    - The columns follow the order of the Excel file of the latest fiscal year, and
    items that are not in the latest year come after them. Items are added, discontinued,
    and renamed over the years, so an item that is not in the Excel file of a given
    year is NULL

    - The Excel files up to fiscal 2006 have no entity codes, so `local_government_code`
    and `city_code` are all NULL. The code for those years can be obtained by joining
    `codh.city.municipalities` (historical administrative areas) on prefecture name,
    entity name, and validity period


    Other notes are in the guide for this table.'
topics:
- 総務省
- 市町村別決算状況調
- 地方財政
- 決算
- 歳出
- 町村
- 市区町村
primary_key:
- fiscal_year
- prefecture
- entity_name
sources:
- kessan_jokyo_2
columns:
- name: fiscal_year
  title:
    ja: 決算年度（西暦）
    en: Settlement fiscal year (Western calendar)
- name: entity_group
  title:
    ja: 区分（都市・町村）
    en: Category (city or town/village)
  description:
    ja: Excel の区分。都市 は市と特別区、町村 は町と村
    en: Excel category. "都市" (cities) is cities and special wards, "町村" (towns and
      villages) is towns and villages
  dimension: categorical
- name: city_code
  title:
    ja: 標準地域コード（5桁）
    en: Standard area code (5 digits)
  description:
    ja: local_government_code の先頭 5 桁。2010 年度までは NULL
    en: First 5 digits of local_government_code. NULL up to fiscal 2010
  entity: jp.city
- name: local_government_code
  title:
    ja: 全国地方公共団体コード（6桁）
    en: Local government code (6 digits)
  description:
    ja: Excel の団体コード（6 桁・チェックデジット付き）。2010 年度までは Excel に団体コードが無いので NULL
    en: Organization code in Excel (6 digits, with check digit). NULL up to fiscal
      2010 because Excel has no organization code
  entity: jp.city
- name: prefecture
  title:
    ja: 都道府県名
    en: Prefecture name
- name: entity_name
  title:
    ja: 団体名
    en: Organization name
  description:
    ja: その年度の Excel の団体名。同じ都道府県に同じ名前の町村があった年度は「一宮町・宍粟」のように郡名が付いています
    en: Organization name in the Excel file of that fiscal year. In fiscal years when
      the same prefecture had towns or villages with the same name, the district name
      is appended, as in "一宮町・宍粟" (Ichinomiya Town, Shiso)
- name: page_url
  title:
    ja: 出典の年度のページの URL
    en: URL of the source's fiscal year page
---
# 市町村別決算状況調 町村の歳出（2006 年度まで）（市区町村別・年度別）

総務省「市町村別決算状況調」の Excel の「歳出内訳」の表を、1 行が 1 団体・1 年度、列が項目の横持ちにしたテーブルです。2006 年度までの町村の Excel にある、目的別・性質別の歳出と地方債現在高などをまとめた表を持ちます。

- 値は settlement_items_by_city_annual の value と同じです。列名は settlement_items_by_city_annual の item で、見出しを親から順に「/」で連結した名前です
- 列は最新の年度の Excel の並びで、最新の年度に無い項目はその後ろにあります。項目は年度によって追加・廃止・改称されるので、その年度の Excel に無い項目は NULL です
- 「-」などの数値でないセルは NULL です。数値でない値と単位は settlement_items_by_city_annual にあります
- 2006 年度までの Excel には団体コードが無いので、local_government_code と city_code はすべて NULL です。その年度のコードは codh.city.municipalities（歴史的行政区域）と都道府県名・団体名・有効期間で結合すると取得できます
- 2007 年度からは、目的別歳出内訳・性質別歳出内訳・地方債現在高等の 3 つのテーブルに分かれています（purpose_expenditure_by_city_annual・nature_expenditure_by_city_annual・debt_by_city_annual）
