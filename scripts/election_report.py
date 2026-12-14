"""Build のあとで、選挙の得票数の気になる行を出す（警告やテストは件数しか出さないため）。

- 市区町村コードが付かなかった開票区
- 一意であるはずのキーが重なった行
"""

import duckdb

con = duckdb.connect("target/soumu.duckdb", read_only=True)
queries = {
    "市区町村コードが付かなかった開票区": """
        select election_id, prefecture, counting_area, count(*) as rows
        from election.votes_by_area where area_code is null group by all order by all
    """,
    "キーが重なった行（先頭 30）": """
        select f.source_url, v.source_sheet, v.source_row, v.candidate_name_source, v.party, count(*) as n
        from election.votes_by_area v join election.source_files f on f.sha256 = v.source_sha256
        group by all having count(*) > 1 order by all limit 30
    """,
}
for title, sql in queries.items():
    print(f"## {title}")
    for row in con.sql(sql).fetchall():
        print(row)
