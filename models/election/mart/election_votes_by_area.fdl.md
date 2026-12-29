---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: election.votes_by_area
title:
  ja: 国政選挙の開票区別・候補者（政党）別の得票数
  en: Votes in national elections by counting area and candidate (party)
description:
  ja: '総務省が選挙関連資料として載せる、都道府県の選挙管理委員会の開票結果の Excel から、開票区ごと・候補者（比例代表は政党）ごとの得票数を取り出したテーブルです。1
    行が 1 つの開票区の 1 人の候補者（1 つの政党）です。


    - 対象は第 50 回（2024 年 10 月 27 日）・第 51 回（2026 年 2 月 8 日）衆議院議員総選挙の小選挙区と比例代表、第 27 回参議院議員通常選挙（2025
    年 7 月 20 日）の選挙区と比例代表です

    - 開票区は原典の名前のまま `counting_area` に入ります。1 つの市を分けた開票区（「奈良市第1」など）は別の行です

    - `area_code` は開票区の名前を標準地域コードの一覧（code.municipalities）の市区町村・行政区の名前と突き合わせたコードです。郡名・都道府県名の付いた名前、市の名前の無い行政区、旧字・誤字（「鯵ヶ沢町」「梼原町」「佐伯氏」）は突き合わせのときだけ直します。名前が合わない開票区は
    NULL です


    そのほかの注意は、このテーブルのガイドにあります。


    出典：総務省「選挙関連資料」の各選挙の開票結果（都道府県の選挙管理委員会の資料）を加工して作成'
  en: 'Votes by counting area and candidate (party for proportional representation),
    taken from the Excel files of counting results by prefectural election administration
    commissions that the Ministry of Internal Affairs and Communications publishes
    as election materials. Each row is one candidate (or party) in one counting area.


    - Covers the single-member districts and proportional representation of the 50th
    (27 October 2024) and 51st (8 February 2026) general elections of the House of
    Representatives, and the prefectural districts and proportional representation
    of the 27th ordinary election of the House of Councillors (20 July 2025)

    - `counting_area` keeps the source name. Counting areas that split one city (such
    as 奈良市第1) are separate rows

    - `area_code` comes from matching the counting area name with municipality and
    ward names in the Standard Area Codes list (code.municipalities). Names written
    with a county or prefecture name, wards written without their city, and variant
    or mistyped characters (such as 鯵ヶ沢町, 梼原町 and 佐伯氏) are corrected for the match
    only. It is NULL when no name matches


    Other notes are in the guide for this table.


    Source: Created by processing the counting results (materials of prefectural election
    administration commissions) in the Ministry of Internal Affairs and Communications
    "Election materials"'
topics:
- 選挙
- 衆議院議員総選挙
- 参議院議員通常選挙
- 得票数
- 開票区
- 政党
sources:
- senkyo
columns:
- name: election_id
  title:
    ja: 選挙の ID（shugiin51 など）
    en: Election ID (shugiin51, etc.)
  description:
    ja: 選挙の ID。elections テーブルと結合できる
    en: Election ID. Can be joined with the elections table
  dimension: categorical
- name: election_name
  title:
    ja: 選挙の名前
    en: Election name
- name: chamber
  title:
    ja: 院（衆議院・参議院）
    en: House (House of Representatives or House of Councillors)
  dimension: categorical
- name: election_date
  title:
    ja: 投票日
    en: Voting day
- name: election_type
  title:
    ja: 選挙の種類（小選挙区・比例代表・選挙区）
    en: Election type (single-seat district, proportional representation, or electoral
      district)
  description:
    ja: 衆議院は小選挙区・比例代表、参議院は選挙区・比例代表
    en: For the House of Representatives, single-seat constituency or proportional
      representation; for the House of Councillors, electoral district or proportional
      representation
  dimension: categorical
- name: prefecture
  title:
    ja: 都道府県名
    en: Prefecture name
- name: district
  title:
    ja: 選挙区（「北海道第1区」、参議院は都道府県名。比例代表は NULL）
    en: Electoral district ("北海道第1区" (Hokkaido 1st district); prefecture name for
      the House of Councillors; NULL for proportional representation)
- name: block
  title:
    ja: 比例代表のブロック（衆議院は「東北」など、参議院は「全国」。選挙区は NULL）
    en: Proportional representation block (for the House of Representatives, e.g.
      "東北" (Tohoku); for the House of Councillors, "全国" (nationwide); NULL for electoral
      districts)
  dimension: categorical
- name: counting_area
  title:
    ja: 開票区の名前（原典のまま、空白を除く）
    en: Ballot counting district name (as in the original, with spaces removed)
- name: area_code
  title:
    ja: 標準地域コード（5桁。行政区は区のコード。名前が合わない開票区は NULL）
    en: Standard area code (5 digits; ward code for administrative wards; NULL for
      counting districts whose names do not match)
  entity: jp.city
- name: local_government_code
  title:
    ja: 全国地方公共団体コード（6桁）
    en: Local government code (6 digits)
  entity: jp.city
- name: candidate_name
  title:
    ja: 候補者名（空白を除く。比例代表は NULL）
    en: Candidate name (spaces removed; NULL for proportional representation)
- name: candidate_name_source
  title:
    ja: 候補者名（原典の表記のまま）
    en: Candidate name (as in the source)
- name: party
  title:
    ja: 党派名（無所属などで原典に無いときは NULL）
    en: Party or group name (NULL when absent in the source, e.g. independents)
  dimension: categorical
- name: votes
  title:
    ja: 得票数（票。按分票の小数を含む）
    en: Votes received (votes; includes fractions from proportionally divided votes)
- name: source_sha256
  title:
    ja: 元の Excel の sha256
    en: sha256 of the source Excel
  description:
    ja: source_files の sha256 と結合できる
    en: Can be joined with sha256 in source_files
- name: source_sheet
  title:
    ja: 元の Excel のシート名
    en: Sheet name in the source Excel
- name: source_row
  title:
    ja: 元の Excel の行（1 始まり）
    en: Row in the source Excel (starting at 1)
---
# 国政選挙の開票区別・候補者（政党）別の得票数

総務省が選挙関連資料として載せる、都道府県の選挙管理委員会の開票結果の Excel から、開票区ごと・候補者（比例代表は政党）ごとの得票数を取り出したテーブルです。1 行が 1 つの開票区の 1 人の候補者（1 つの政党）です。

- 対象は第 50 回（2024 年 10 月 27 日）・第 51 回（2026 年 2 月 8 日）衆議院議員総選挙の小選挙区と比例代表、第 27 回参議院議員通常選挙（2025 年 7 月 20 日）の選挙区と比例代表です
- 衆議院の比例代表と参議院の比例代表は政党ごとの得票数です。参議院の比例代表は政党の得票総数（政党名の票と名簿登載者の票の合計）で、内訳は持ちません
- 開票区は原典の名前のまま `counting_area` に入ります。1 つの市を分けた開票区（「奈良市第1」など）は別の行です
- `area_code` は開票区の名前を標準地域コードの一覧（code.municipalities）の市区町村・行政区の名前と突き合わせたコードです。郡名・都道府県名の付いた名前、市の名前の無い行政区、旧字・誤字（「鯵ヶ沢町」「梼原町」「佐伯氏」）は突き合わせのときだけ直します。名前が合わない開票区は NULL です
- 郡・振興局・政令市のまとめの行と合計の行は除いています。Excel ごとに、残した開票区の和が合計の行と合うことを確かめています（10 票までのずれは source_files に記録して通します）
- 按分票があるため、得票数に小数があります
- 行は `source_sha256`・`source_sheet`・`source_row`・`candidate_name_source`・`party` の組で 1 つに決まります。`candidate_name_source` と `party` は NULL のことがあります

出典：総務省「選挙関連資料」の各選挙の開票結果（都道府県の選挙管理委員会の資料）を加工して作成
