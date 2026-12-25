# 市町村別決算状況調 目的別歳出（市区町村別・年度別）

総務省「市町村別決算状況調」の Excel の「目的別歳出内訳」の表を、1 行が 1 団体・1 年度、列が項目の横持ちにしたテーブルです。総務費・民生費・衛生費・土木費・教育費などの目的別の歳出を持ちます。

- 値は settlement_items_by_city_annual の value と同じです。列名は settlement_items_by_city_annual の item で、見出しを親から順に「/」で連結した名前です
- 列は最新の年度の Excel の並びで、最新の年度に無い項目はその後ろにあります。項目は年度によって追加・廃止・改称されるので、その年度の Excel に無い項目は NULL です
- 「-」などの数値でないセルは NULL です。数値でない値と単位は settlement_items_by_city_annual にあります
- local_government_code は 2011 年度から入っています。2010 年度までは NULL で、その年度のコードは codh.city.municipalities（歴史的行政区域）と都道府県名・団体名・有効期間で結合すると取得できます
- 2006 年度までの町村は、このテーブルではなく expenditure_breakdown_by_city_annual にあります
