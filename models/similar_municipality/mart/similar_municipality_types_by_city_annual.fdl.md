---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: similar_municipality.types_by_city_annual
title:
  ja: 市区町村の類似団体の類型（年度別）
  en: Similar Municipality Type of Each Municipality (by Fiscal Year)
description:
  ja: '市区町村がどの類似団体の類型に入るかの対応表です。1 行が 1 年度・1 団体で、総務省「類似団体別市町村財政指数表」の「都道府県別団体名一覧表」から作っています。財政の指標を同じ類型の団体と比べるときに、city_code
    か local_government_code と年度で結合します。


    - 類型の人口と産業構造の範囲は types にあります。fiscal_year と municipality_type で結合できます

    - is_selected が偽の団体は、大きな合併・赤字・災害などのために、総務省が指数の平均を計算するときに除いた団体です。総務省の平均に合わせるときは
    is_selected が真の団体だけで平均します

    - 2005 年度からの分があります。2007 年度は、総務省のページの一覧表へのリンクが 2005 年度のファイルを指しているので、入っていません


    そのほかの注意は、このテーブルのガイドにあります。'
  en: 'A lookup table from municipality to similar municipality type. Each row is
    one municipality in one fiscal year, taken from the list of municipalities by
    prefecture in the Ministry of Internal Affairs and Communications'' "Financial
    Index Tables of Municipalities by Similar Type". Join on `city_code` or `local_government_code`
    and the fiscal year to compare financial indicators with municipalities of the
    same type.


    - The population and industry ranges of each type are in `types`. Join on `fiscal_year`
    and `municipality_type`

    - Municipalities where `is_selected` is false were left out of the ministry''s
    averages because of a large merger, a deficit, a disaster, or similar reasons.
    To match the ministry''s averages, use only rows where `is_selected` is true

    - Data starts in fiscal 2005. Fiscal 2007 is missing because the link on the ministry''s
    page points to the fiscal 2005 file


    Other notes are in the guide for this table.'
topics:
- 総務省
- 類似団体
- 地方財政
- 市区町村
primary_key:
- fiscal_year
- local_government_code
sources:
- ruiji
columns:
- name: fiscal_year
  title:
    ja: 決算年度（西暦）
    en: Settlement fiscal year (Western calendar)
- name: local_government_code
  title:
    ja: 全国地方公共団体コード（6桁）
    en: Local government code (6 digits)
  entity: jp.city
- name: city_code
  title:
    ja: 標準地域コード（5桁）
    en: Standard area code (5 digits)
  description:
    ja: local_government_code の先頭 5 桁
    en: First 5 digits of local_government_code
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
    ja: その年度の Excel の団体名。「ヶ」と「ケ」などの表記は年度によって違う
    en: Organization name in the Excel file of that fiscal year. Notation such as
      "ヶ" and "ケ" differs by fiscal year
- name: municipality_type
  title:
    ja: 類型（都市Ⅳ-3 など）
    en: Type (e.g. city Ⅳ-3)
  description:
    ja: 団体の区分・人口の類型・産業構造の類型をつないだ名前。types の municipality_type と結合できる
    en: Name joining the body category, population type, and industrial structure
      type. Joins to municipality_type in types
  dimension: categorical
- name: municipality_group
  title:
    ja: 団体の区分（政令指定都市・特別区・中核市・特例市・施行時特例市・都市・町村）
    en: Organization category (designated city, special ward, core city, special case
      city, special case city at the time of enforcement, city, town/village)
  dimension: categorical
- name: population_class
  title:
    ja: 人口の類型（都市は Ⅰ〜Ⅳ、町村は Ⅰ〜Ⅴ）
    en: 'Population typology (cities: Ⅰ-Ⅳ; towns and villages: Ⅰ-Ⅴ)'
  description:
    ja: 人口の類型。都市と町村のほかは NULL
    en: Population type. NULL for entries other than cities and towns/villages
  dimension: categorical
- name: industry_class
  title:
    ja: 産業構造の類型（都市は 0〜3、町村は 0〜2）
    en: Industrial structure type (0-3 for cities, 0-2 for towns and villages)
  description:
    ja: 産業構造の類型。都市と町村のほかは NULL
    en: Industrial structure type. NULL except for cities and towns/villages
- name: is_selected
  title:
    ja: 指数の計算に使われた団体（選定団体）か
    en: Whether the body (selected body) was used to calculate the index
  description:
    ja: 総務省が類型の平均を計算するときに使った団体（選定団体）かどうか
    en: Whether the organization was one used by the Ministry of Internal Affairs
      and Communications to calculate the average of the type (selected organization)
- name: source_url
  title:
    ja: 出典の Excel の URL
    en: URL of the source Excel
- name: source_sha256
  title:
    ja: 元のファイルの sha256
    en: sha256 of the source file
  description:
    ja: source_files の sha256
    en: sha256 in source_files
- name: source_row
  title:
    ja: 元の Excel の行番号
    en: Row number in the source Excel
---
# 市区町村の類似団体の類型（年度別）

市区町村がどの類似団体の類型に入るかの対応表です。1 行が 1 年度・1 団体で、総務省「類似団体別市町村財政指数表」の「都道府県別団体名一覧表」から作っています。財政の指標を同じ類型の団体と比べるときに、city_code か local_government_code と年度で結合します。

- 類型の人口と産業構造の範囲は types にあります。fiscal_year と municipality_type で結合できます
- is_selected が偽の団体は、大きな合併・赤字・災害などのために、総務省が指数の平均を計算するときに除いた団体です。総務省の平均に合わせるときは is_selected が真の団体だけで平均します
- 2005 年度からの分があります。2007 年度は、総務省のページの一覧表へのリンクが 2005 年度のファイルを指しているので、入っていません
- 団体は各年度の末日（3 月 31 日）の市区町村です。合併などでコードが変わった団体は、年度によって別のコードになります
- 2016 年度の宮城県の 15 団体は、原典の団体コードが 1 行ずつずれているので、団体名からコードを直しています
- 大都市と書かれている 2005・2006 年度の政令指定都市も、政令指定都市にそろえています
