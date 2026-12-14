-- 開票区の名前から、市区町村の名前を取り出す。
-- 「奈良市第１」のように 1 つの市を分けた開票区は「奈良市」に、字下げで「札幌市」の下に「中央区」とだけ
-- 書いた行は「札幌市中央区」にする。
-- 元の Excel には次の書き方の違いがあるので、標準地域コードの名前にそろえる。
--   「越智郡上島町」のように郡名から書いた町村は郡名を外す
--   「四日市市三重県第２」のように末尾に都道府県名が付いた名前は都道府県名を外す
--   旧字・誤字は aliases の対応表で直す
with aliases (prefecture, written, municipality_name) as (
    values
        ('青森県', '鯵ヶ沢町', '鰺ヶ沢町'),
        ('高知県', '梼原町', '檮原町'),
        ('大分県', '佐伯氏', '佐伯市')
),

stripped as (
    select
        *,
        regexp_replace(
            regexp_replace(
                regexp_replace(counting_area, '第[0-9]+(区|投票区|開票区)?$', ''),
                '(.)' || prefecture || '$', '\1'
            ),
            '^.+郡(.+[町村])$', '\1'
        ) as stripped_name
    from {{ ref('raw_election_votes') }}
),

named as (
    select s.*, coalesce(a.municipality_name, s.stripped_name) as area_name
    from stripped s
    left join aliases a
        on a.prefecture = s.prefecture
        and a.written = s.stripped_name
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
