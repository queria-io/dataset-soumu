-- Excel の 1 行の 1 人の候補者（1 つの政党）に 1 行
SELECT source_sha256, source_sheet, source_row, candidate_name_source, party
FROM {{ ref('election_votes_by_area') }}
GROUP BY ALL
HAVING count(*) > 1
