---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: classification.industry_correspondences
title:
  ja: 産業分類の対応表
  en: Industry Classification Correspondences
description:
  ja: |-
    日本標準産業分類（平成 25 年改定）の細分類と、ほかの産業の分類の項目の対応表です。1 行が 1 組の対応で、国が公表する対応表から作っています。違う産業分類を使うデータどうしを結合するときに使います。

    - 相手の分類は target_classification で 1 つに絞ります。`jsic_2023` は日本標準産業分類の令和 5 年改定、`isic_rev4` は国際標準産業分類（ISIC Rev.4）、`io_2020` は令和 2 年産業連関表の基本分類です
    - 平成 25 年改定と令和 5 年改定では、同じコードが違う産業を指すことがあります（6031 はドラッグストアから医薬品小売業に変わりました）。違う改定のコードをそのまま結合せず、この表を通します
    - 1 つの項目が複数の項目に対応することがあります。is_jsic_partial が真の行で金額や事業所数を結合して合計すると、同じ値を何度も数えます。分ける割合は原典に無く、この表にもありません

    そのほかの注意は、このテーブルのガイドにあります。
  en: |-
    Correspondences between the detailed classes of the Japan Standard Industrial Classification (JSIC, 2013 revision) and the items of other industry classifications. Each row is one pair, taken from correspondence tables published by the government. Use it to join data that use different industry classifications.

    - Filter `target_classification` to one classification. `jsic_2023` is the 2023 revision of the JSIC, `isic_rev4` is Revision 4 of the International Standard Industrial Classification (ISIC), and `io_2020` is the basic sector classification of the 2020 Input-Output Tables
    - The same code can mean different industries in the 2013 and 2023 revisions (6031 changed from drug stores to medicine stores). Go through this table instead of joining codes of different revisions directly
    - One item can correspond to several items. Joining amounts or counts on rows where `is_jsic_partial` is true and summing them counts the same value more than once. The source gives no shares for splitting, so this table has none

    Other notes are in the guide for this table.
topics:
  - 日本標準産業分類
  - 国際標準産業分類
  - ISIC
  - 産業連関表
  - 産業分類
  - 対応表
primary_key: [target_classification, jsic_code, target_code]
sources: [sangyo, io, estat-terms-10]
columns:
  - name: target_classification
    title:
      ja: 相手の分類（jsic_2023・isic_rev4・io_2020）
      en: Counterpart classification (jsic_2023, isic_rev4, io_2020)
    description:
      ja: jsic_2023=日本標準産業分類（令和 5 年改定）、isic_rev4=国際標準産業分類（ISIC Rev.4）、io_2020=令和 2 年産業連関表の基本分類。結合の前に 1 つに絞る
      en: jsic_2023=Japan Standard Industrial Classification (revised in Reiwa 5), isic_rev4=International Standard Industrial Classification (ISIC Rev.4), io_2020=basic classification of the Reiwa 2 input-output tables. Narrow to one before joining
    dimension: categorical
  - name: jsic_code
    title:
      ja: 日本標準産業分類（平成25年改定）の細分類コード（4桁）
      en: Japan Standard Industrial Classification (2013 revision) detailed class code (4 digits)
    description:
      ja: 先頭のゼロを保つ 4 桁の文字列。e_stat.code.industries の revision が 2013、level が detail の code と同じ
      en: 4-character string that keeps leading zeros. Same as code in e_stat.code.industries where revision is 2013 and level is detail
  - name: jsic_name
    title:
      ja: 日本標準産業分類（平成25年改定）の細分類の名称
      en: Name of the Japan Standard Industrial Classification (2013 revision) detailed class
    description:
      ja: 原典の対応表に書かれた名称。中黒などの表記は対応表によって少し違う
      en: Name written in the correspondence table of the source. Notation such as the middle dot differs slightly between correspondence tables
  - name: target_code
    title:
      ja: 相手の分類のコード
      en: Code of the counterpart classification
    description:
      ja: jsic_2023 は細分類の 4 桁、isic_rev4 はクラスの 4 桁、io_2020 は基本分類の列コードの 6 桁
      en: 4 digits of the detailed class for jsic_2023, 4 digits of the class for isic_rev4, 6 digits of the basic classification column code for io_2020
  - name: target_name
    title:
      ja: 相手の分類の項目名
      en: Item name of the counterpart classification
    description:
      ja: isic_rev4 は総務省の仮訳
      en: isic_rev4 is a provisional translation by the Ministry of Internal Affairs and Communications
  - name: is_jsic_partial
    title:
      ja: 日本標準産業分類の項目の一部だけが対応するか
      en: Whether only part of the Japan Standard Industrial Classification item corresponds
    description:
      ja: 同じ jsic_code が、相手の分類の 2 つ以上の項目に対応するとき真
      en: True when the same jsic_code corresponds to 2 or more items of the other classification
  - name: is_target_partial
    title:
      ja: 相手の分類の項目の一部だけが対応するか
      en: Whether only part of the counterpart classification item corresponds
    description:
      ja: 同じ target_code が、日本標準産業分類の 2 つ以上の項目に対応するとき真
      en: True when the same target_code corresponds to 2 or more items of the Japan Standard Industrial Classification
  - name: note
    title:
      ja: 原典の備考
      en: Source remarks
    description:
      ja: jsic_2023 は変更の内容（項目移動・名称変更など）、isic_rev4 は対応する部分の例示、io_2020 は対応する部分の説明
      en: For jsic_2023, the content of changes (item moves, name changes, etc.); for isic_rev4, examples of the corresponding part; for io_2020, a description of the corresponding part
  - name: source_url
    title:
      ja: 出典のファイルの URL
      en: URL of the source file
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
    description:
      ja: jsic_2023 は PDF なので NULL
      en: NULL because jsic_2023 is a PDF
---
# 産業分類の対応表

日本標準産業分類（平成 25 年改定）の細分類と、ほかの産業の分類の項目の対応表です。1 行が 1 組の対応で、国が公表する対応表から作っています。違う産業分類を使うデータどうしを結合するときに使います。

- 相手の分類は target_classification で 1 つに絞ります。`jsic_2023` は日本標準産業分類の令和 5 年改定、`isic_rev4` は国際標準産業分類（ISIC Rev.4）、`io_2020` は令和 2 年産業連関表の基本分類です
- 平成 25 年改定と令和 5 年改定では、同じコードが違う産業を指すことがあります（6031 はドラッグストアから医薬品小売業に変わりました）。違う改定のコードをそのまま結合せず、この表を通します
- 1 つの項目が複数の項目に対応することがあります。is_jsic_partial が真の行で金額や事業所数を結合して合計すると、同じ値を何度も数えます。分ける割合は原典に無く、この表にもありません
- 令和 5 年改定で変わっていない項目は、原典の新旧対応表には出てこないので、同じコードどうしの行を足しています（note は NULL）
- 原典に対応の無い項目は行がありません。平成 25 年改定の 3311 発電所・3312 変電所と、令和 5 年改定の 3311・3312・3314（電気業）・5661（均一価格店）・8132（義務教育学校）・8543（介護医療院）は、改定の間の対応がありません。産業連関表は、管理事務を行う本社等や土地賃貸業などに対応する部門がありません
- ISIC との対応は、項目の概念や定義が必ずしも一致せず、対応が明確でない項目もあると総務省が注記しています
