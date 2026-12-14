-- 開票区の名前から、市区町村の名前を取り出す。
-- 「奈良市第１」のように 1 つの市を分けた開票区は「奈良市」に、字下げで「札幌市」の下に「中央区」とだけ
-- 書いた行は「札幌市中央区」にする
with named as (
    select
        *,
        regexp_replace(counting_area, '第[0-9]+(区|投票区|開票区)?$', '') as area_name
    from {{ ref('raw_election_votes') }}
)

select
    election_id,
    election_type,
    prefecture,
    district,
    block,
    counting_area,
    case
        when counting_area_parent like '%市' and area_name like '%区' and not starts_with(area_name, counting_area_parent)
            then counting_area_parent || area_name
        else area_name
    end as municipality_name,
    candidate_name,
    candidate_name_source,
    party,
    votes,
    source_sha256,
    source_sheet,
    source_row
from named
