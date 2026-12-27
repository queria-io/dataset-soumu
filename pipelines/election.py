"""国政選挙の開票区別の得票数を、総務省の「選挙関連資料」のページの Excel から取る。

対象は第 50・51 回衆議院議員総選挙（小選挙区・比例代表）と第 27 回参議院議員通常選挙（選挙区・
比例代表の政党別）。Excel は都道府県の選挙管理委員会の書式のまま載っているので、シートの読み方は
pipelines/election_sheet.py にある。開票区ごと・候補者（政党）ごとの 1 行を NDJSON に書き、
市区町村コードとの対応は dbt で付ける。

- 衆議院: 開票区別のページに、都道府県の小選挙区の Excel と、比例代表のブロックの Excel がある。
  リンクの文字が都道府県名なら小選挙区、「…選挙区」ならブロックの比例代表
- 参議院: 都道府県ごとのページに、選挙区・比例代表（政党別）・比例代表（候補者別）の Excel がある。
  候補者別は取らない
- シートの開票区の和が合計の行と大きくずれたら止める。数票のずれは source_file の total_mismatches に残す

出力: data/election/votes.ndjson、data/election/source_file.ndjson
"""

import json
import logging
import re
import time
import unicodedata
from pathlib import Path
from urllib.parse import urljoin

from python_calamine import CalamineWorkbook

from pipelines.election_sheet import NoAreaRows, compact, parse_sheet
from shared.fetch import fetch, fetch_file, write_atomic

logger = logging.getLogger("pipelines")

USER_AGENT = "queria-dataset-soumu (+https://queria.io/)"
BASE = "https://www.soumu.go.jp/senkyo/senkyo_s/data/"
OUT = Path("data/election")
WORK = Path("data/election/work")

PREFECTURES = (
    "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 "
    "新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 "
    "奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 "
    "熊本県 大分県 宮崎県 鹿児島県 沖縄県"
).split()

ELECTIONS = [
    {"election_id": "shugiin50", "election_name": "第50回衆議院議員総選挙", "chamber": "衆議院", "election_date": "2024-10-27", "page": "shugiin50/shikuchouson.html"},
    {"election_id": "shugiin51", "election_name": "第51回衆議院議員総選挙", "chamber": "衆議院", "election_date": "2026-02-08", "page": "shugiin51/shikuchouson.html"},
    {"election_id": "sangiin27", "election_name": "第27回参議院議員通常選挙", "chamber": "参議院", "election_date": "2025-07-20", "page": "sangiin27/sangiin27_8_{pref:02d}.html"},
]
LINK = re.compile(r'<a[^>]+href="([^"]+\.xlsx?)"[^>]*>(.*?)</a>', re.S | re.I)


def page_links(url: str) -> list[tuple[str, str]]:
    """ページの Excel へのリンク（URL, 文字）を、出てくる順に返す。同じ URL は最初の文字のもの。"""
    raw = fetch(url, user_agent=USER_AGENT)
    charset = re.search(rb'charset=["\']?([\w-]+)', raw[:3000])
    html = raw.decode(charset[1].decode() if charset else "utf-8", "replace")
    seen, links = set(), []
    for href, label in LINK.findall(html):
        label = compact(re.sub(r"<[^>]+>", "", label))
        target = urljoin(url, href)
        if label and target not in seen:
            seen.add(target)
            links.append((target, label))
    return links


def files_of(election: dict) -> list[dict]:
    """選挙の Excel ごとに {url, election_type, prefecture, block} を返す。"""
    if election["chamber"] == "衆議院":
        files = []
        page = BASE + election["page"]
        for url, label in page_links(page):
            if label in PREFECTURES:
                files.append({"url": url, "page_url": page, "election_type": "小選挙区", "prefecture": label, "block": None})
            elif label.endswith("選挙区"):
                files.append({"url": url, "page_url": page, "election_type": "比例代表", "prefecture": None, "block": label.removesuffix("選挙区")})
        if len([f for f in files if f["election_type"] == "小選挙区"]) != 47:
            raise RuntimeError(f"{election['election_id']}: 小選挙区の Excel が 47 都道府県そろわない")
        return files
    files = []
    for n, prefecture in enumerate(PREFECTURES, 1):
        kinds = {"選挙区": "選挙区", "政党別": "比例代表"}
        page = BASE + election["page"].format(pref=n)
        found = [(url, kinds[label]) for url, label in page_links(page) if label in kinds]
        if sorted(k for _, k in found) != ["比例代表", "選挙区"]:
            raise RuntimeError(f"{election['election_id']} {prefecture}: 選挙区と政党別の Excel がそろわない: {found}")
        files += [{"url": url, "page_url": page, "election_type": kind, "prefecture": prefecture, "block": "全国" if kind == "比例代表" else None} for url, kind in found]
        time.sleep(1)
    return files


def district_of(sheet: str, prefecture: str) -> str | None:
    """小選挙区のシート名（「第1区」「北海道第１区」）から「北海道第1区」を返す。"""
    number = re.search(r"第(\d+)区", unicodedata.normalize("NFKC", sheet))
    return f"{prefecture}第{int(number[1])}区" if number else None


def votes_of(path: Path, election: dict, file: dict) -> tuple[list[dict], list[str], list[dict]]:
    """得票数の行、得票数の表が無くて読まなかったシート（政党の一覧など）の名前、合計の行との小さなずれを返す。"""
    book = CalamineWorkbook.from_path(str(path))
    rows, skipped, mismatches = [], [], []
    for sheet in book.sheet_names:
        # source_row を Excel の行番号に合わせるため、先頭の空行・空列も残す。
        cells = book.get_sheet_by_name(sheet).to_python(skip_empty_area=False)
        try:
            parsed = parse_sheet(cells, path.name, sheet, frozenset(PREFECTURES))
        except NoAreaRows:
            skipped.append(sheet)
            continue
        mismatches += parsed["mismatches"]
        sheet_prefecture = next((p for p in PREFECTURES if p in compact(sheet)), None)
        block_prefecture = file["block"] if file["block"] in PREFECTURES else None
        prefecture = file["prefecture"] or sheet_prefecture or block_prefecture
        district = None
        if file["election_type"] == "小選挙区":
            district = district_of(sheet, file["prefecture"])
            if not district:
                raise RuntimeError(f"{path.name} {sheet}: シート名から小選挙区が分からない")
        elif file["election_type"] == "選挙区":
            district = file["prefecture"]
        for area in parsed["areas"]:
            area_prefecture = prefecture or area["prefecture"]
            if not area_prefecture:
                raise RuntimeError(f"{path.name} {sheet} {area['name']}: 都道府県が分からない")
            for column, votes in zip(parsed["columns"], area["votes"]):
                rows.append({
                    "election_id": election["election_id"],
                    "election_type": file["election_type"],
                    "prefecture": area_prefecture,
                    "district": district,
                    "block": file["block"],
                    "counting_area": compact(area["name"]),
                    "counting_area_parent": compact(area["parent"]) or None if area["parent"] else None,
                    "candidate_name": compact(column["candidate"]) or None if column["candidate"] else None,
                    "candidate_name_source": column["candidate"],
                    "party": compact(column["party"]) or None if column["party"] else None,
                    "votes": votes,
                    "source_sheet": sheet,
                    "source_row": area["row"],
                })
    if not rows:
        raise RuntimeError(f"{path.name}: 得票数の行が無い")
    return rows, skipped, mismatches


def download() -> None:
    """全部の Excel を読み、読めなかったものはまとめて最後に止める（1 回の実行で全部の失敗が見えるように）。"""
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    votes, records, errors = [], [], []
    for election in ELECTIONS:
        for file in files_of(election):
            path = WORK / file["url"].rsplit("/", 1)[1]
            record = fetch_file(file["url"], path, user_agent=USER_AGENT)
            try:
                rows, skipped, mismatches = votes_of(path, election, file)
            except Exception as error:
                errors.append(f"{election['election_id']} {file['election_type']} {file['prefecture'] or file['block']}: {error}")
                logger.error("  %s", errors[-1])
                continue
            finally:
                path.unlink()
                time.sleep(1)
            votes += [r | {"source_sha256": record["sha256"]} for r in rows]
            records.append(record | {
                "page_url": file["page_url"],
                "election_id": election["election_id"],
                "election_type": file["election_type"],
                "prefecture": file["prefecture"],
                "block": file["block"],
                "rows": len(rows),
                "skipped_sheets": skipped,
                "total_mismatches": mismatches,
            })
            logger.info("  %s %s %s: %d 行", election["election_id"], file["election_type"], file["prefecture"] or file["block"], len(rows))
            for m in mismatches:
                logger.warning("    合計の行と開票区の和が %s 票ずれている: %s", round(m["areas_sum"] - m["total_row"], 3), m)
    if errors:
        raise RuntimeError(f"{len(errors)} 件の Excel が読めない:\n" + "\n".join(errors))
    write_atomic(OUT / "votes.ndjson", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in votes))
    write_atomic(OUT / "source_file.ndjson", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))
    write_atomic(OUT / "elections.ndjson", "".join(json.dumps({k: v for k, v in e.items() if k != "page"} | {"page_url": BASE + e["page"].replace("_{pref:02d}", "")}, ensure_ascii=False) + "\n" for e in ELECTIONS))
