-- 開票区の市区町村の名前を、標準地域コードの一覧の名前（行政区は「札幌市中央区」の形）と突き合わせる
with codes as (
    select
        prefecture,
        case when area_kind = 'ward' then district_name || city_and_county else city_and_county end as municipality_name,
        area_code
    from {{ ref('code_municipalities') }}
    where area_kind in ('municipality', 'ward')
)

select
    v.election_id,
    e.election_name,
    e.chamber,
    e.election_date,
    v.election_type,
    v.prefecture,
    v.district,
    v.block,
    v.counting_area,
    c.area_code,
    {{ local_government_code('c.area_code') }} as local_government_code,
    v.candidate_name,
    v.candidate_name_source,
    v.party,
    v.votes,
    v.source_sha256,
    v.source_sheet,
    v.source_row
from {{ ref('stg_election_votes') }} v
join {{ ref('stg_election_elections') }} e using (election_id)
left join codes c
    on c.prefecture = v.prefecture
    and c.municipality_name = v.municipality_name
order by v.election_id, v.election_type, v.prefecture, v.district, v.source_sha256, v.source_sheet, v.source_row, v.candidate_name, v.party
