"""類似団体別市町村財政指数表の、類型の定義と団体ごとの類型の取得。

総務省の年度ごとのページから、次の 2 つを取得し、dbt が読む NDJSON にする。

- 都道府県別団体名一覧表（Excel、2005 年度から）: 団体コードごとの類型。セルの値を文字のまま書く
- 類型の設定と市町村の選定（PDF、2009 年度から）: 人口と産業構造の区切りの値と、使った国勢調査の年

出典: 総務省「類似団体別市町村財政指数表」 https://www.soumu.go.jp/iken/ruiji/index.html
"""

import io
import json
import logging
import re
import time
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urldefrag, urljoin

import openpyxl
import xlrd

from shared.fetch import fetch, fetch_file, write_atomic
from shared.pdf_text import load_cid_map, pdf_pages

logger = logging.getLogger("pipelines")

INDEX_URL = "https://www.soumu.go.jp/iken/ruiji/index.html"
USER_AGENT = "queria-dataset-soumu (+https://queria.io/)"
OUT_DIR = Path("data/similar_municipality")
# 総務省のサイトへは 1 秒に 1 回まで
INTERVAL = 1.0

LIST = "都道府県別団体名一覧表"
DEFINITION = "類型の設定と市町村の選定"

# 一覧表の見出し（空白を除いたもの）と、書き出す項目。年度によって並びと名前が違う
FIELDS = {
    "団体コード": "code",
    "都道府県名": "prefecture",
    "市区町村名": "entity_name",
    "団体名": "entity_name",
    "非選定": "not_selected",
    "備考": "remark",
    "行政区分": "city_kind",
    "区分": "municipality_type",
    "人口類型": "population_class",
    "産業構造類型": "industry_class",
}

# 文字を取り出せない PDF（文字コードの対応表が無いフォント、文字のアウトライン化）の、
# 3 ページの表と注記の値を読み取ったもの。キーは PDF の sha256 で、差し替わったら読み直す
UNREADABLE = {
    "cfd090241231346395ef033f62ee18530f8ce47704a178ed23f2a70210296e91": {"population_census_year": 2015, "industry_census_year": 2015},
    "8dcf610917dfca2258d468044906f6931e1e288e146e493b87cf0770c0cfbc5e": {"population_census_year": 2020, "industry_census_year": 2015},
    "5fe7edb51010a7fb6d077d5529bbba4a37b9f7e22a86f1a0e9094cb99d1d88b5": {"population_census_year": 2020, "industry_census_year": 2020},
}
UNREADABLE_BOUNDS = {
    "city_population": [50000, 100000, 150000],
    "city_ratio": [90, 65, 55],
    "town_population": [5000, 10000, 15000, 20000],
    "town_ratio": [80, 60],
}

ROMAN = {"I": "Ⅰ", "II": "Ⅱ", "III": "Ⅲ", "IV": "Ⅳ", "V": "Ⅴ"}


def western_year(era: str, year: str) -> int:
    return {"平成": 1988, "令和": 2018}[era] + (1 if year == "元" else int(year))


def list_files() -> list[dict]:
    """年度ごとのページから、一覧表の Excel と類型の設定の PDF の URL を集める。"""

    def page(url: str) -> str:
        time.sleep(INTERVAL)
        return fetch(url, user_agent=USER_AGENT).decode("cp932", errors="replace")

    names = dict.fromkeys(re.findall(r"ruiji/ruiji(R?)(\d+)\.html", page(INDEX_URL)))
    files = []
    for reiwa, year in names:
        fiscal_year = western_year("令和" if reiwa else "平成", year)
        page_url = urljoin(INDEX_URL, f"ruiji{reiwa}{year}.html")
        found = {}
        for href, text in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', page(page_url), re.S):
            label = re.sub(r"<[^>]+>|\s+", "", text)
            url = urldefrag(urljoin(page_url, href)).url
            # 2007 年度のページの一覧表は 2005 年度の Excel を指しているので読まない
            folder = re.search(r"/ruiji/xls/(\d+)/", url)
            if folder and folder[1] != year:
                logger.warning(f"  {fiscal_year}: ほかの年度のファイルを指すリンクを読まない {url}")
                continue
            for kind in (LIST, DEFINITION):
                if kind in label:
                    found.setdefault(kind, url)
        files += [
            {"fiscal_year": fiscal_year, "file_kind": kind, "page_url": page_url, "url": url}
            for kind, url in found.items()
        ]
    return files


def sheet_rows(content: bytes) -> list[list]:
    """最初のシートの行を、セルの値のリストにする。"""
    if content[:2] == b"PK":
        book = openpyxl.load_workbook(io.BytesIO(content), data_only=True)
        return [list(row) for row in book.worksheets[0].iter_rows(values_only=True)]
    sheet = xlrd.open_workbook(file_contents=content).sheet_by_index(0)
    return [sheet.row_values(i) for i in range(sheet.nrows)]


def _text(value) -> str | None:
    text = str(int(value)) if isinstance(value, float) and value.is_integer() else str(value or "")
    return text.strip() or None


def blocks(header: list[str]) -> Iterator[dict[int, str]]:
    """見出しの行から、列の番号と項目の対応を作る。紙面が左右 2 段組みのときは段ごとに返す。"""
    starts = [i for i, name in enumerate(header) if name == "団体コード"]
    # 2 段組みの年度は団体コードが段の先頭にある。1 段の年度は行全体が 1 つの段
    ranges = zip(starts, [*starts[1:], len(header)]) if len(starts) > 1 else [(0, len(header))]
    for start, end in ranges:
        block = {i: FIELDS[header[i]] for i in range(start, end) if header[i] in FIELDS}
        # 団体名と非選定の間の見出しの無い列には、政令指定都市・中核市などの印がある
        name = next(i for i, field in block.items() if field == "entity_name")
        if name + 1 not in block:
            block[name + 1] = "city_kind"
        yield block


def list_records(content: bytes) -> list[dict]:
    """一覧表の Excel の、団体の行を辞書にする。source_row は Excel の行番号。"""
    rows = sheet_rows(content)
    top = next(
        i for i, row in enumerate(rows) if any(str(v).strip() == "団体コード" for v in row)
    )
    header = [re.sub(r"\s+", "", str(v or "")) for v in rows[top]]
    records = []
    for block in blocks(header):
        prefecture = None
        for source_row, row in enumerate(rows[top + 1 :], top + 2):
            record = {field: _text(row[i]) for i, field in block.items()}
            if record["code"] and not record["entity_name"]:
                prefecture = record["code"]  # 都道府県の見出しの行
            elif record["code"]:
                records.append(
                    {"prefecture": prefecture, **record, "source_row": source_row}
                )
    return records


def definition(text: str) -> dict:
    """類型の設定の表の区切りの値・国勢調査の年と、類型ごとの該当団体数を読む。"""
    text = text[text.index("政令指定都市") :]
    # 空白を除くと、見出しの類型の番号と人口がつながって別の数に見えるので、人口は空白のある本文から読む
    populations = sorted({int(n) * 1000 for n in re.findall(r"(?<!\d)(\d{1,3}),000(?!\d)", text)})
    table = re.sub(r"\s+", "", text)
    # 都市と町村の表の見出しは、PDF によっては表の外にまとめて取り出される。表ごとの分け方は、
    # 都市が II 次・III 次の 90% か 95% と III 次の 65%・55%、町村が 80% と、最後の III 次の値
    both = [int(n) for n in re.findall(r"II次、III次(\d+)%以上", table)]
    tertiary = Counter(int(n) for n in re.findall(r"(?<!、)III次(\d+)%以上", table))
    if tertiary[65] != 1 or not tertiary[55] or sum(tertiary.values()) != 3:
        raise SystemExit(f"類型の設定の表の III 次の区切りが想定と違う: {tertiary}")
    if populations != [5000, 10000, 15000, 20000, 50000, 100000, 150000] or len(both) != 2:
        raise SystemExit(f"類型の設定の表の区切りが想定と違う: {populations} {both}")
    town_tertiary = next(iter(tertiary - Counter([65, 55])))

    note = re.search(r"人口(?:及び産業構造)?は[^。]*?国勢調査によった", table)[0]
    years = [western_year(*m) for m in re.findall(r"(平成|令和)(元|\d+)年国勢調査", note)]
    counts = {
        group: int(n)
        for group, n in re.findall(
            r"(政令指定都市|特別区|中核市|施行時特例市|特例市)\(1類型\)選定団体数\d+団体\(該当団体数(\d+)団体\)", table
        )
    }
    cities, towns = re.split(r"町村(?=II次|5,000人)", table, maxsplit=1)
    # 類型の行は「IV 28(29) 6(6) 21(22) 2(2) 計」の形で、括弧の中が該当団体数。産業構造の番号は左から大きい順
    for group, part, size in (("都市", cities, 4), ("町村", towns, 3)):
        for roman, body in re.findall(r"(?<=[満上0])(IV|V|I{1,3})((?:(?:\d+|-)\((?:\d+|-)\))+)", part):
            values = re.findall(r"\((\d+|-)\)", body)[:size]
            counts |= {
                f"{group}{ROMAN[roman]}-{size - 1 - i}": int(n) if n != "-" else 0
                for i, n in enumerate(values)
            }
    return {
        "city_population": [n for n in populations if n >= 50000],
        "city_ratio": [max(both), 65, 55],
        "town_population": [n for n in populations if n < 50000],
        "town_ratio": [min(both), town_tertiary],
        "population_census_year": years[0],
        "industry_census_year": years[-1],
        "municipality_counts": counts,
    }


def _write_ndjson(records: list[dict], path: Path) -> None:
    write_atomic(path, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))


def build(out_dir: Path = OUT_DIR) -> None:
    """ファイルを取得し、取得したファイルの一覧・団体の行・類型の区切りを NDJSON にする。

    前回の一覧の行があり手元にファイルがあれば条件付き GET を送り、変わっていなければ取得しない。
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    record = out_dir / "source_file.ndjson"
    previous = (
        {row["url"]: row for row in map(json.loads, record.read_text(encoding="utf-8").splitlines())}
        if record.exists()
        else {}
    )
    sources, municipalities, definitions = [], [], []
    cid_map = load_cid_map(USER_AGENT)
    for file in list_files():
        url, year = file["url"], file["fiscal_year"]
        path = out_dir / f"{year}_{url.rsplit('/', 1)[1]}"
        time.sleep(INTERVAL)
        source = {**fetch_file(url, path, previous=previous.get(url), user_agent=USER_AGENT), **file}
        sources.append(source)
        key = {"fiscal_year": year, "source_sha256": source["sha256"]}
        content = path.read_bytes()
        if file["file_kind"] == LIST:
            municipalities += [{**key, **row} for row in list_records(content)]
        elif source["sha256"] in UNREADABLE:
            definitions.append({**key, **UNREADABLE_BOUNDS, **UNREADABLE[source["sha256"]]})
        else:
            pages = [page.text for page in pdf_pages(content, cid_map)]
            text = next((t for t in pages if "選定団体数" in t and "該当団体数" in t), None)
            if text is None:
                raise SystemExit(f"{year}: 類型の設定の PDF の文字を取り出せない {url} {source['sha256']}")
            definitions.append({**key, **definition(text)})

    _write_ndjson(sources, record)
    _write_ndjson(municipalities, out_dir / "municipality.ndjson")
    _write_ndjson(definitions, out_dir / "definition.ndjson")
    logger.info(f"  files={len(sources)}, municipalities={len(municipalities)}, definitions={len(definitions)}")
