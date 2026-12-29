---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: local_finance.settlement_items_by_city_annual
title:
  ja: 市町村別決算状況調（市区町村別・年度別・項目別）
  en: Survey of Settlement of Accounts of Municipalities (by City, Fiscal Year, and
    Item)
description:
  ja: '総務省「市町村別決算状況調」の Excel のセルを、1 行が 1 団体・1 年度・1 項目の縦持ちにしたテーブルです。2002 年度（平成 14 年度）から最新の年度まで、市区町村（特別区を含む）の普通会計の決算を持ちます。


    - section は元の Excel の表で、概況・歳入内訳・目的別歳出内訳・性質別歳出内訳・地方債現在高等の 5 つです。2006 年度までの町村は、概況・歳入内訳と、歳出・収支・地方債現在高等をまとめた歳出内訳の
    3 つです

    - 金額は千円です。単位は unit にあります

    - local_government_code は Excel に団体コードがある 2011 年度から入っています。2010 年度までは NULL です。その年度のコードは、codh.city.municipalities（歴史的行政区域）と都道府県名・団体名・有効期間で結合すると取得できます


    そのほかの注意は、このテーブルのガイドにあります。'
  en: 'The cells of the Excel files of the Survey of Settlement of Accounts of Municipalities
    (Ministry of Internal Affairs and Communications), in long form: one row per entity,
    fiscal year, and item. It has the settlement of the general account of cities
    and wards (including the special wards of Tokyo) from fiscal 2002 (Heisei 14)
    to the latest fiscal year.


    - `section` is the table in the original Excel file: overview, revenue breakdown,
    expenditure breakdown by purpose, expenditure breakdown by nature, and local bonds
    outstanding and others. For towns and villages up to fiscal 2006, there are three:
    overview, revenue breakdown, and the expenditure breakdown, which combines expenditures,
    balance, and local bonds outstanding and others

    - Amounts are in thousands of yen. The unit is in `unit`

    - `local_government_code` is filled from fiscal 2011, for which the Excel files
    have entity codes. For fiscal 2010 and earlier it is NULL. The code for those
    years can be obtained by joining `codh.city.municipalities` (historical administrative
    areas) on prefecture name, entity name, and validity period


    Other notes are in the guide for this table.'
topics:
- 総務省
- 市町村別決算状況調
- 地方財政状況調査
- 地方財政
- 決算
- 歳入
- 歳出
- 地方債
- 財政力指数
- 経常収支比率
- 市区町村
primary_key:
- fiscal_year
- prefecture
- entity_name
- section
- item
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
- name: section
  title:
    ja: 表
    en: Table
  description:
    ja: Excel の表の名前（概況・歳入内訳・目的別歳出内訳・性質別歳出内訳・地方債現在高等・歳出内訳）
    en: Name of the Excel table (overview, revenue breakdown, expenditure by purpose,
      expenditure by nature, outstanding local bonds, etc., expenditure breakdown)
  dimension: categorical
- name: item
  title:
    ja: 項目
    en: Item
  description:
    ja: Excel の見出しを親から順に「/」で連結した項目名。「うち」で始まる項目は、左の項目の内数
    en: Item name of the Excel headings joined from the parent with '/'. Items starting
      with "うち" (of which) are included within the item to the left
  dimension: categorical
- name: unit
  title:
    ja: 単位
    en: Unit
  description:
    ja: 千円・人・%・km2。財政力指数は NULL
    en: Thousand yen, persons, %, km2. The financial capability index is NULL
- name: census_year
  title:
    ja: 国勢調査の年
    en: Population Census year
  description:
    ja: 国勢調査人口・産業構造の値の元になった国勢調査の年（西暦）。それ以外の項目は NULL
    en: Year (Western calendar) of the Population Census that the census population
      and industrial structure values come from. NULL for other items
- name: value
  title:
    ja: 値
    en: Value
  description:
    ja: 全角の数字と「,」を正規化し、「△」「▲」を負の符号として読んだ数値
    en: Number obtained by normalizing full-width digits and "," and reading "△" and
      "▲" as a negative sign
- name: value_text
  title:
    ja: 数値でない値
    en: Non-numeric value
  description:
    ja: Excel のセルが数値でないときの値（「-」など）。数値のときは NULL
    en: Value when the Excel cell is not numeric (such as "-"). NULL when numeric
- name: source_url
  title:
    ja: 出典の Excel の URL
    en: URL of the source Excel
- name: page_url
  title:
    ja: 出典の年度のページの URL
    en: URL of the source's fiscal year page
- name: source_sha256
  title:
    ja: 元の Excel の sha256
    en: sha256 of the source Excel
  description:
    ja: source_files の sha256
    en: sha256 in source_files
- name: source_sheet
  title:
    ja: 元の Excel のシート名
    en: Sheet name in the source Excel
- name: row_no
  title:
    ja: Excel の行番号
    en: Excel row number
  description:
    ja: 1 から数えた元の Excel の行番号
    en: Row number in the original Excel file counted from 1
- name: col_no
  title:
    ja: Excel の列番号
    en: Excel column number
  description:
    ja: 1 から数えた元の Excel の列番号（A 列が 1）
    en: Column number in the original Excel file counted from 1 (column A is 1)
---
# 市町村別決算状況調（市区町村別・年度別・項目別）

総務省「市町村別決算状況調」の Excel のセルを、1 行が 1 団体・1 年度・1 項目の縦持ちにしたテーブルです。2002 年度（平成 14 年度）から最新の年度まで、市区町村（特別区を含む）の普通会計の決算を持ちます。

- section は元の Excel の表で、概況・歳入内訳・目的別歳出内訳・性質別歳出内訳・地方債現在高等の 5 つです。2006 年度までの町村は、概況・歳入内訳と、歳出・収支・地方債現在高等をまとめた歳出内訳の 3 つです
- item は Excel の見出しを親から順に「/」で連結した項目名です（例: 地方税/うち固定資産税、民生費/児童福祉費）。見出しの番号（一・1・(1)・(ア)）と「内訳」は除いています。国勢調査人口と産業構造は見出しの国勢調査の年を外して census_year に置き（例: 国勢調査人口/令2.10.1 → 国勢調査人口、2020）、「補てん」は「補塡」に統一しています。元の見出しは stg_columns の heading にあります。項目は年度によって追加・廃止・改称されます
- 金額は千円です。単位は unit にあります
- 値が「-」の項目は value が NULL で、value_text に「-」が入ります
- local_government_code は Excel に団体コードがある 2011 年度から入っています。2010 年度までは NULL です。その年度のコードは、codh.city.municipalities（歴史的行政区域）と都道府県名・団体名・有効期間で結合すると取得できます
- 都道府県計・全国計などの合計の行と、空のセルは入っていません
- row_no・col_no は元の Excel のセルの位置で、取得したファイルは source_files の sha256 で特定できます
