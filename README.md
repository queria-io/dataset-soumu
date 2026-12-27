# 総務省

総務省のウェブサイト（www.soumu.go.jp）が公開する資料を収録した Queria のデータセット（`queria/soumu`）です。

## 収録内容

総務省のウェブサイト（www.soumu.go.jp）が公開する資料のデータセットです。

- plans: 行政事業レビューのシートが関係する計画・通知等として挙げる総務省のサイトの PDF を、ページごとの本文で持ちます。毎月、シートの URL を取り直します
- local_finance: 市町村別決算状況調の Excel（2002 年度から）を、市区町村・年度・項目ごとの縦持ちと、表ごとの横持ちで持ちます
- code: 統計に用いる標準地域コードの一覧と、コードの変更（廃置分合）の履歴を持ちます
- similar_municipality: 類似団体別市町村財政指数表の、類型の定義と、市区町村ごとの類型（2005 年度から）を持ちます
- classification: 日本標準産業分類（平成 25 年改定）と、令和 5 年改定・国際標準産業分類・産業連関表の部門の対応表を持ちます
- election: 第 50・51 回衆議院議員総選挙と第 27 回参議院議員通常選挙の、開票区ごと・候補者（政党）ごとの得票数を持ちます

## 白書（white_papers）

2021 年（令和3年版）からの情報通信白書・地方財政白書・公害紛争処理白書・消防白書の PDF を収録しています。

| テーブル | 内容 |
| --- | --- |
| `white_papers.documents` | 1 行が 1 つの PDF の URL。白書の名前・年版・題名・原本 |
| `white_papers.pages` | 1 行が 1 ページの文字起こし |

- PDF の原本をアセットとして保存しています（`asset_sha256`）。図表には総務省以外の著作物が含まれることがあります
- 文字の入っていないページは、国立国会図書館の [NDLOCR-Lite](https://github.com/ndl-lab/ndlocr-lite)（CC BY 4.0）で読んでいます（`transcription` が `ocr`）
- 府省のサイトに PDF が載っている年版だけを収録しています。国立国会図書館のアーカイブに移った年版は含みません
- 取り込みは dataset-shared の `white_papers.py` で行います。1 秒に 1 回の頻度で、新しい年版から取得します

## 計画・通知等（plans）


[行政事業レビュー見える化サイト](https://rssystem.go.jp)のレビューシート（政策・施策、法令等、2024 年度から）が「関係する計画・通知等」に挙げる URL のうち、総務省のサイト（www.soumu.go.jp）の PDF を取得し、ページごとの本文にしています。

| テーブル | 内容 |
| --- | --- |
| `plans.documents` | 1 行が 1 つの計画・通知等の PDF の URL。名前・sha256・ページ数・取得日時 |
| `plans.pages` | 1 行が 1 ページ。PDF から取り出して NFKC で正規化した本文 |

- 文字コードの対応表が無いフォントの文字は、Adobe-Japan1 の CID とみなして文字に戻しています（`cid_repaired_chars`）
- ほかのサイトの文書と HTML のページは入っていません。シートの URL のうち、取得できなかったもの（リンク切れなど）と開けない PDF も入っていません
- 全文検索の索引は持っていません。`plans.pages` の `text` を検索してください
- 取得と Parquet 化は dataset-shared の `review_plans.py` で行います。PDF は 1 秒に 1 回の頻度で取得します

## 地方財政（local_finance）

総務省の[市町村別決算状況調](https://www.soumu.go.jp/iken/kessan_jokyo_2.html)の Excel（2002 年度から最新の年度まで、都市別・町村別の概況・歳入内訳・目的別歳出内訳・性質別歳出内訳・地方債現在高等）を取り込んでいます。Excel のセルをそのまま持つテーブルから、見出しと団体の行を読み、縦持ちと表ごとの横持ちのテーブルを作ります。

| テーブル | 内容 |
| --- | --- |
| `local_finance.settlement_items_by_city_annual` | 1 行が 1 団体・1 年度・1 項目の縦持ち。項目名・単位・値・出典の Excel の URL・sha256 とセルの位置 |
| `local_finance.overview_by_city_annual` | 概況の横持ち（人口・財政力指数・経常収支比率・実質収支など） |
| `local_finance.revenue_by_city_annual` | 歳入内訳の横持ち |
| `local_finance.purpose_expenditure_by_city_annual` | 目的別歳出内訳の横持ち |
| `local_finance.nature_expenditure_by_city_annual` | 性質別歳出内訳の横持ち |
| `local_finance.debt_by_city_annual` | 地方債現在高等の横持ち |
| `local_finance.expenditure_breakdown_by_city_annual` | 2006 年度までの町村の歳出内訳の横持ち |
| `local_finance.source_files` | 取得した Excel の一覧。URL・掲載ページ・sha256・バイト数・取得日時 |

- 年度によって Excel の列の並びと見出しが違うので、見出しを親から順に「/」でつないだ項目名（`item`）にしています。見出しの番号（一・1・(1)・(ア)）と「内訳」は除いています。国勢調査人口と産業構造は見出しの国勢調査の年を外して `census_year` に置き（`国勢調査人口/令2.10.1` → `国勢調査人口`、2020）、「補てん」は「補塡」に統一しています。元の見出しは取得した Excel にあります。横持ちのテーブルでは、この項目名が列名です
- 項目は年度によって追加・廃止・改称されます。横持ちのテーブルでは、その年度の Excel に無い項目は NULL です
- `settlement_items_by_city_annual` の `source_sha256`・`source_sheet`・`row_no`・`col_no` は元の Excel のファイル・シート・セルの位置です。ファイルは `source_files` の `sha256` で引けます
- 団体コード（`local_government_code`）は Excel に団体コードがある 2011 年度から入っています。2010 年度までは都道府県名と団体名で団体を特定してください。その年度のコードが要るときは、下の例のように `codh.city.municipalities`（歴史的行政区域）と有効期間で結合します
- 都道府県計・全国計などの合計の行は、縦持ちと横持ちのテーブルには入っていません
- 取得は `pipelines/municipal_settlement.py` で行います。Excel は 1 秒に 1 回の頻度で取得し、前回の取得から変わっていない（`ETag`・`Last-Modified` が同じ）ファイルは取得し直しません。セルと結合セルの範囲はそのまま raw にします。あわせて `pipelines/settlement_layout.py` が見出しから列ごとの項目名を作り、団体の行を見つけ、raw_sheets・raw_columns・raw_rows にします。raw と stg は公開しません

2026-12-27 に、広島県加計町の 2002・2003 年度の決算が欠けていた問題を修正しました。団体名に「計」を含む行をすべて除いていたため、空白を除いた団体名が「合計」「全国計」と一致する行だけを集計行として除くようにしました。原典 229 ファイルで修正前後を比較したところ、加計町の概況・歳入内訳・歳出内訳が各 2 行（横持ちで計 6 行、項目別で 112 行）増えました。減った団体の行はありませんでした。

```sql
-- 札幌市の地方税と地方債（千円）
SELECT fiscal_year, "地方税", "地方債"
FROM soumu.local_finance.revenue_by_city_annual
WHERE prefecture = '北海道' AND entity_name = '札幌市'
ORDER BY fiscal_year;
```

```sql
-- 2010 年度までの行に、その年度末（3 月 31 日）に有効だった団体コードを付ける
SELECT s.fiscal_year, s.prefecture, s.entity_name, coalesce(s.local_government_code, m.local_government_code) AS local_government_code, s."歳入総額"
FROM soumu.local_finance.overview_by_city_annual AS s
LEFT JOIN codh.city.municipalities AS m
  ON s.local_government_code IS NULL
 AND m.prefecture = s.prefecture
 AND m.full_name = s.entity_name
 AND NOT (m.suffix = '区' AND m.county_or_city IS NOT NULL)  -- 政令指定都市の区を除く
 AND m.valid_from <= make_date(s.fiscal_year + 1, 3, 31)
 AND coalesce(m.valid_to > make_date(s.fiscal_year + 1, 3, 31), true);
```

同じ都道府県に同じ名前の町村があった年度は、Excel の団体名に郡名が付いている（「一宮町・宍粟」）ので、この結合では当たりません。

## 統計に用いる標準地域コード（code）

総務省の「[統計に用いる標準地域コード](https://www.soumu.go.jp/toukei_toukatsu/index/seido/9-5.htm)」のページに載る CSV と Excel を取得しています。

| テーブル | 内容 |
| --- | --- |
| `code.municipalities` | 1 行が 1 つの標準地域コード（5 桁）。現行の都道府県・郡・政令指定都市・行政区・市区町村 |
| `code.municipality_changes` | 1 行が 1 件のコードの変更（合併・編入・区の再編など）。2007 年 4 月 2 日以降 |
| `code.source_files` | 取得した CSV と Excel の一覧。URL・掲載ページ・sha256・バイト数・取得日時 |

- 市区町村を数えるときは `is_municipality` で絞ります（政令指定都市は 1 団体、東京 23 区は 23 団体）
- 行政区の行の `city_code` は所属する政令指定都市のコードです。区ごとのデータを市にまとめるときに使います
- 全国地方公共団体コード（6 桁）の先頭 5 桁が標準地域コードです
- 取得は `pipelines/area_code.py` で行い、CSV の行と Excel の行をそのまま raw にします。列名の付け替えと、Excel の改正の先頭行にだけある都道府県・改正事由・施行年月日を下の行へ送る処理は dbt の stg で行います

```sql
SELECT area_code, prefecture, city_and_county
FROM soumu.code.municipalities
WHERE is_municipality AND prefecture = '東京都'
```

## 類似団体の類型（similar_municipality）

総務省の「[類似団体別市町村財政指数表](https://www.soumu.go.jp/iken/ruiji/index.html)」の、類型の定義と、市区町村ごとの類型です。類似団体は、人口と産業構造が近い市区町村のグループで、財政の指標を比べる相手を決めるのに使います。

| テーブル | 内容 |
| --- | --- |
| `similar_municipality.types_by_city_annual` | 1 行が 1 年度・1 団体。市区町村コードと類型の対応表。2005 年度から（2007 年度を除く） |
| `similar_municipality.types` | 1 行が 1 年度・1 類型。人口と産業構造の範囲を数値の列で持つ類型の定義。2009 年度から |
| `similar_municipality.source_files` | 取得した Excel と PDF の一覧。URL・掲載ページ・sha256・バイト数・取得日時 |

- 財政の表と結合するときは、市区町村コードと年度の両方を使います。類型は、国勢調査の結果や中核市への移行などで年度によって変わります
- 範囲は「min 以上・max 未満」で、限りが無い側は NULL です。割合の分母は「分類不能の産業」を含む就業者の総数です。`local_finance.overview_by_city_annual` の産業構造の割合は「分類不能の産業」を除いているので、類型の判定には使えません
- 総務省の平均は `is_selected` が真の団体だけの平均です
- 2007 年度は、総務省のページの一覧表へのリンクが 2005 年度のファイルを指しているので入れていません
- 2018・2020・2021 年度の定義の PDF は文字を取り出せないので、区切りの値を読み取って `pipelines/similar_municipality.py` に書いています。ファイルが差し替わると取り込みが止まります
- テストで、類型ごとの団体数が総務省の表の該当団体数と一致することと、国勢調査人口を定義に当てはめると一覧表の人口の類型になることを確かめます

```sql
-- 札幌市と同じ類型の団体の経常収支比率
SELECT o.entity_name, o."経常収支比率"
FROM soumu.similar_municipality.types_by_city_annual AS t
JOIN soumu.local_finance.overview_by_city_annual AS o USING (fiscal_year, local_government_code)
WHERE t.fiscal_year = 2024
  AND t.municipality_type = (
    SELECT municipality_type
    FROM soumu.similar_municipality.types_by_city_annual
    WHERE fiscal_year = 2024 AND city_code = '01100'
  )
ORDER BY o."経常収支比率";
```

```sql
-- 人口 12 万人、第 2 次・第 3 次産業 95%、第 3 次産業 70% の市の類型を、定義から求める
SELECT municipality_type
FROM soumu.similar_municipality.types
WHERE fiscal_year = 2024 AND municipality_group = '都市'
  AND 120000 >= coalesce(population_min, 0) AND 120000 < coalesce(population_max, 'infinity'::DOUBLE)
  AND 95 >= coalesce(secondary_tertiary_ratio_min, 0) AND 95 < coalesce(secondary_tertiary_ratio_max, 101)
  AND 70 >= coalesce(tertiary_ratio_min, 0) AND 70 < coalesce(tertiary_ratio_max, 101);
```

## 産業分類の対応表（classification）

日本標準産業分類（平成 25 年改定）の細分類と、ほかの産業の分類の対応表です。違う分類を使うデータどうしを結合するときに使います。

| テーブル | 内容 |
| --- | --- |
| `classification.industry_correspondences` | 1 行が 1 組の対応。相手の分類は `target_classification` で絞る |
| `classification.source_files` | 取得した Excel と PDF の一覧。URL・掲載ページ・sha256・バイト数・取得日時 |

| `target_classification` | 相手の分類 | 原典 |
| --- | --- | --- |
| `jsic_2023` | 日本標準産業分類（令和 5 年改定）の細分類 | e-Stat「[新旧対応表](https://www.e-stat.go.jp/classifications/terms/revisions/10/04)」（PDF） |
| `isic_rev4` | 国際標準産業分類（ISIC Rev.4）のクラス | 総務省「[日本標準産業分類と国際標準産業分類の対応関係](https://www.soumu.go.jp/toukei_toukatsu/index/seido/sangyo/index.htm)」（Excel） |
| `io_2020` | 令和 2 年産業連関表の基本分類 | 総務省「[産業連関表 総合解説書](https://www.soumu.go.jp/toukei_toukatsu/data/io/020index.html)」の参考 12（Excel） |

- 平成 25 年改定と令和 5 年改定では、同じコードが違う産業を指すことがあります。改定の違うデータは、コードをそのまま結合せず、この表を通します
- 1 つの項目が複数の項目に対応することがあります（`is_jsic_partial`・`is_target_partial`）。分ける割合は原典に無いので、金額や件数をそのまま結合して合計すると重複して数えます
- 令和 5 年改定で変わっていない項目は原典の表に出てこないので、同じコードどうしの行を足しています
- 原典に対応の無い項目は行がありません

```sql
-- 平成 25 年改定と令和 5 年改定で、コードが変わった産業
SELECT jsic_code, jsic_name, target_code, target_name, note
FROM soumu.classification.industry_correspondences
WHERE target_classification = 'jsic_2023' AND jsic_code <> target_code
ORDER BY jsic_code;
```

## 国政選挙の得票数（election）

総務省の「[選挙関連資料](https://www.soumu.go.jp/senkyo/senkyo_s/data/)」に載る、都道府県の選挙管理委員会の開票結果の Excel から、開票区ごと・候補者（比例代表は政党）ごとの得票数を取り出しています。

| テーブル | 内容 |
| --- | --- |
| `election.votes_by_area` | 1 行が 1 つの開票区の 1 人の候補者（1 つの政党）の得票数 |
| `election.elections` | 取り込んだ選挙の一覧。第 50・51 回衆議院議員総選挙、第 27 回参議院議員通常選挙 |
| `election.source_files` | 取得した Excel の一覧。URL・掲載ページ・sha256・取得日時・読まなかったシート |

- 衆議院は小選挙区と比例代表、参議院は選挙区と比例代表（政党の得票総数）です。参議院の比例代表の候補者別の表は取っていません
- `area_code` は開票区の名前を `code.municipalities` の市区町村・行政区の名前と突き合わせたコードで、合わない開票区は NULL です。「奈良市第1」のように 1 つの市を分けた開票区は同じ `area_code` の別の行です。原典の書き方の違い（「越智郡上島町」のような郡名付き、「四日市市三重県第2」のような都道府県名付き、市の名前の無い「千種区」、旧字・誤字の「鯵ヶ沢町」「梼原町」「佐伯氏」）は、突き合わせのときだけ直します。`counting_area` は原典のままです
- 書式は都道府県ごとに違うので、`pipelines/election_sheet.py` が見出しの言葉と字下げを手がかりに読みます。郡・振興局・政令市のまとめの行と合計の行は除き、残した開票区の和が Excel の合計の行と合うことを確かめます。10 票までのずれは `election.source_files` の `total_mismatches` に記録して通し、それより大きくずれる Excel があれば取り込みを止めます
- 得票数は按分票の小数を含みます

2026-12-27 に、`election.votes_by_area` の `source_row` を Excel の行番号に合わせました。シートの先頭の空行を読み飛ばしていたため、先頭の空行・空列も残して読み取るようにしました。原典 210 ファイルの全 100,285 行を比較したところ、153 ファイルの 73,106 行で `source_row` が 1 増えました。得票数・開票区・候補者・政党など、ほかの列はすべて同じです。

```sql
SELECT party, sum(votes) AS votes
FROM soumu.election.votes_by_area
WHERE election_id = 'shugiin51' AND election_type = '比例代表'
GROUP BY party
ORDER BY votes DESC
```

## 出典と利用条件

- 行政事業レビュー見える化サイト（https://rssystem.go.jp）のレビューシートの URL を使っています
- 市町村別決算状況調は総務省「市町村別決算状況調」（https://www.soumu.go.jp/iken/kessan_jokyo_2.html）を加工して作成しています
- 標準地域コードは総務省「統計に用いる標準地域コード」（https://www.soumu.go.jp/toukei_toukatsu/index/seido/9-5.htm）を加工して作成しています
- 類似団体の類型は総務省「類似団体別市町村財政指数表」（https://www.soumu.go.jp/iken/ruiji/index.html）を加工して作成しています
- 選挙の得票数は総務省「選挙関連資料」（https://www.soumu.go.jp/senkyo/senkyo_s/data/）の各選挙の開票結果を加工して作成しています
- 各資料は総務省のウェブサイト（https://www.soumu.go.jp/）のコンテンツで、ウェブサイトの利用規約（政府標準利用規約）に従います。使うときは出典と加工したことを書いてください
- 図表には総務省以外の著作物が含まれることがあります。計画・通知等は本文の文字だけを持ち、PDF の原本は保存していません

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
