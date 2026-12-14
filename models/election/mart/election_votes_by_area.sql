-- 開票区の市区町村の名前を、標準地域コードの一覧の名前（行政区は「札幌市中央区」の形）と突き合わせる。
-- 北方領土の 6 村（01695〜01700）は開票区にならず、泊村（01696）が北海道の泊村（01403）と同じ名前なので外す
with codes as (
    select
        prefecture,
        case when area_kind = 'ward' then district_name || city_and_county else city_and_county end as municipality_name,
        city_and_county,
        area_kind,
        area_code
    from {{ ref('code_municipalities') }}
    where area_kind in ('municipality', 'ward')
        and area_code not between '01695' and '01700'
),

-- 「千種区」のように市の名前を付けずに書いた行政区は、その都道府県で同じ名前の行政区が 1 つだけなら、その区とみなす
wards_by_name as (
    select prefecture, city_and_county as municipality_name, any_value(area_code) as area_code
    from codes
    where area_kind = 'ward'
    group by all
    having count(*) = 1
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
    coalesce(c.area_code, w.area_code) as area_code,
    {{ local_government_code('coalesce(c.area_code, w.area_code)') }} as local_government_code,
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
left join wards_by_name w
    on c.area_code is null
    and w.prefecture = v.prefecture
    and w.municipality_name = v.municipality_name
order by v.election_id, v.election_type, v.prefecture, v.district, v.source_sha256, v.source_sheet, v.source_row, v.candidate_name, v.party
