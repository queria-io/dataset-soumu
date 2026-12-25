# 市町村別決算状況調 町村の歳出（2006 年度まで）（市区町村別・年度別）

総務省「市町村別決算状況調」の Excel の「歳出内訳」の表を、1 行が 1 団体・1 年度、列が項目の横持ちにしたテーブルです。2006 年度までの町村の Excel にある、目的別・性質別の歳出と地方債現在高などをまとめた表を持ちます。

- 値は settlement_items_by_city_annual の value と同じです。列名は settlement_items_by_city_annual の item で、見出しを親から順に「/」で連結した名前です
- 列は最新の年度の Excel の並びで、最新の年度に無い項目はその後ろにあります。項目は年度によって追加・廃止・改称されるので、その年度の Excel に無い項目は NULL です
- 「-」などの数値でないセルは NULL です。数値でない値と単位は settlement_items_by_city_annual にあります
- 2006 年度までの Excel には団体コードが無いので、local_government_code と city_code はすべて NULL です。その年度のコードは codh.city.municipalities（歴史的行政区域）と都道府県名・団体名・有効期間で結合すると取得できます
- 2007 年度からは、目的別歳出内訳・性質別歳出内訳・地方債現在高等の 3 つのテーブルに分かれています（purpose_expenditure_by_city_annual・nature_expenditure_by_city_annual・debt_by_city_annual）
