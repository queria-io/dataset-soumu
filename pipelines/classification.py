"""産業の分類どうしの対応表の取得。

総務省と e-Stat のページから次の 3 つを取得し、対応の行を dbt が読む NDJSON にする。
どれも日本標準産業分類の平成 25 年改定（第 13 回改定）の細分類を片側に持つ。

- 国際標準産業分類（ISIC Rev.4）との対応表（Excel）
- 令和 2 年産業連関表の基本分類との対応表（Excel）
- 日本標準産業分類の令和 5 年改定（第 14 回改定）との新旧対応表（PDF）
"""

import io
import json
import logging
import re
import time
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urljoin

import openpyxl
import pymupdf
import xlrd

from shared.fetch import fetch, fetch_file, write_atomic

logger = logging.getLogger("pipelines")

USER_AGENT = "queria-dataset-soumu (+https://queria.io/)"
OUT_DIR = Path("data/classification")
# 総務省のサイトへは 1 秒に 1 回まで
INTERVAL = 1.0


def _text(value) -> str | None:
    text = str(int(value)) if isinstance(value, float) and value.is_integer() else str(value or "")
    return re.sub(r"\s+", " ", text).strip() or None


def jsic_names(content: bytes) -> dict[str, str]:
    """日本標準産業分類（平成 25 年改定）の細分類のコードと名前。ISIC との対応表に全項目が載っている。"""
    sheet = xlrd.open_workbook(file_contents=content).sheet_by_name("対応表")
    rows = ([_text(v) for v in sheet.row_values(i)[:2]] for i in range(1, sheet.nrows))
    return {code: name for code, name in rows if re.fullmatch(r"\d{4}", code or "")}


def isic_records(content: bytes) -> Iterator[dict]:
    """日本標準産業分類と ISIC の対応表の行。ISIC のコードの無い行は対応が無いので読まない。"""
    sheet = xlrd.open_workbook(file_contents=content).sheet_by_name("対応表")
    for i in range(1, sheet.nrows):
        code, name, _, isic_code, isic_name, _, note = map(_text, sheet.row_values(i)[:7])
        if isic_code and isic_code != "-":
            yield {"source_row": i + 1, "jsic_code": code, "jsic_name": name, "code": isic_code, "name": isic_name, "note": note}


def io_records(content: bytes) -> Iterator[dict]:
    """産業連関表の基本分類と日本標準産業分類の対応表の行。部門のコードと名前は、部門の最初の行にだけある。"""
    sheet = openpyxl.load_workbook(io.BytesIO(content), data_only=True).worksheets[0]
    code = name = None
    for i, row in enumerate(sheet.iter_rows(values_only=True), 1):
        cells = [_text(v) for v in row]
        if re.fullmatch(r"\d{6}", cells[0] or ""):
            code, name = cells[:2]
        # 「対象外」は、産業連関表だけにある部門
        if code and re.fullmatch(r"\d{4}", cells[2] or ""):
            yield {
                "source_row": i,
                "jsic_code": cells[2],
                "jsic_name": cells[3],
                "code": code,
                "name": name,
                "part": cells[5],
                "note": cells[9],
            }


def revision_rows(content: bytes) -> list[list[str]]:
    """新旧対応表の PDF の、小分類・細分類の行。[新, 旧, 備考] の文字にする。

    紙面は左から新・旧・備考の 3 列。折り返した名前と備考は、直前のコードの行につなぐ。
    """
    rows = []
    for page in pymupdf.open(stream=content, filetype="pdf"):
        words = [
            (0 if x0 < 0.44 * page.rect.width else 1 if x0 < 0.8 * page.rect.width else 2, x0, (y0 + y1) / 2, text)
            for x0, y0, _, y1, text, *_ in page.get_text("words")
        ]
        lines = sorted({round(y) for column, _, y, text in words if column < 2 and re.fullmatch(r"\d{3,4}", text)})
        starts = [y for y, before in zip(lines, [-10, *lines]) if y - before > 3]
        # 大分類・中分類と、間の項目を省く「～」の行。続く文字は直前の行の続きではない
        breaks = [y for _, _, y, text in words if re.match(r"\d{2}(\D|$)|大分類|～", text)]
        cells = {y: ["", "", ""] for y in starts}
        for column, _, y, text in sorted(words, key=lambda w: (round(w[2]), w[1])):
            start = max((s for s in starts if s <= y + 3), default=None)
            if start is not None and not any(start + 3 < b <= y + 3 for b in breaks):
                cells[start][column] += text
        rows += cells.values()
    return rows


def revision_records(content: bytes, names: dict[str, str]) -> Iterator[dict]:
    """新旧対応表の、旧（平成 25 年改定）と新（令和 5 年改定）の細分類の組。

    同じ行に並ぶ新と旧のほか、備考の「（旧5611から）」「（新5631へ）」が指す項目も組にする。
    表に出てこない旧の項目は、改定で変わっていないので、同じコードどうしを組にする。
    """

    def split(cell: str) -> tuple[str | None, str | None]:
        found = re.fullmatch(r"(\d{4})(\D.*)", cell)
        return (found[1], found[2]) if found else (None, None)

    def codes(kind: str, note: str) -> list[str]:
        return [c for part in re.findall(rf"{kind}(\d[^（）]*)", note) for c in re.findall(r"\d{4}", part)]

    listed, new_names, notes = set(), {}, {}
    for new_cell, old_cell, note in revision_rows(content):
        (new, new_name), (old, _) = split(new_cell), split(old_cell)
        if new:
            new_names[new] = new_name
        if old:
            listed.add(old)
        pairs = [(old, new)] if old and new else []
        pairs += [(code, new) for code in codes("旧", note) if new]
        pairs += [(old, code) for code in codes("新", note) if old]
        for pair in pairs:
            notes[pair] = notes.get(pair) or note or None
    if len(listed) < 100:
        raise SystemExit(f"新旧対応表の PDF から読めた旧の細分類が少ない: {len(listed)}")

    notes |= {(code, code): None for code in names.keys() - listed}
    for (old, new), note in sorted(notes.items()):
        # 令和 5 年改定は、名前の区切りの「，」を「、」に変えている
        name = new_names.get(new) or names[new].replace("，", "、")
        yield {"jsic_code": old, "jsic_name": names[old], "code": new, "name": name, "note": note}


# ページの中でリンクの直前か文字にある言葉で、ファイルを見つける
FILES = [
    (
        "isic_rev4",
        "https://www.soumu.go.jp/toukei_toukatsu/index/seido/sangyo/index.htm",
        r"日本標準産業分類と国際標準産業分類の対応関係.*?<a href=\"([^\"]+\.xls)\">対応表",
    ),
    (
        "io_2020",
        "https://www.soumu.go.jp/toukei_toukatsu/data/io/020index.html",
        r"産業連関表基本分類－日本標準産業分類[^<]*細分類対応表\(<a href=\"([^\"]+\.xlsx)\"",
    ),
    (
        "jsic_2023",
        "https://www.e-stat.go.jp/classifications/terms/revisions/10/04",
        r"<a[^>]+href=\"([^\"]+/classifications/terms/table/download/10/04)\"",
    ),
]


def _write_ndjson(rows: list[dict], path: Path) -> None:
    write_atomic(path, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode())


def build(out_dir: Path = OUT_DIR) -> None:
    """ページから Excel の URL を見つけて取得し、対応の行と取得したファイルの一覧を NDJSON にする。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    record = out_dir / "source_file.ndjson"
    previous = (
        {row["url"]: row for row in map(json.loads, record.read_text(encoding="utf-8").splitlines())}
        if record.exists()
        else {}
    )
    sources, contents = [], {}
    for target, page_url, pattern in FILES:
        time.sleep(INTERVAL)
        page = fetch(page_url, user_agent=USER_AGENT)
        found = re.search(pattern, page.decode("utf-8" if "e-stat" in page_url else "cp932", errors="replace"), re.DOTALL)
        if found is None:
            raise SystemExit(f"{target}: 対応表のリンクが見つからない {page_url}")
        url = urljoin(page_url, found[1])
        path = out_dir / target
        time.sleep(INTERVAL)
        source = fetch_file(url, path, previous=previous.get(url), user_agent=USER_AGENT)
        sources.append({**source, "target": target, "page_url": page_url})
        contents[target] = path.read_bytes()

    records = {
        "isic_rev4": isic_records(contents["isic_rev4"]),
        "io_2020": io_records(contents["io_2020"]),
        "jsic_2023": revision_records(contents["jsic_2023"], jsic_names(contents["isic_rev4"])),
    }
    correspondences = [
        {"target": source["target"], "source_sha256": source["sha256"], **row}
        for source in sources
        for row in records[source["target"]]
    ]

    _write_ndjson(sources, record)
    _write_ndjson(correspondences, out_dir / "correspondence.ndjson")
    logger.info(f"  files={len(sources)}, correspondences={len(correspondences)}")
