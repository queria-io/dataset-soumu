"""選挙の開票結果の Excel（1 シート）から、開票区ごと・候補者（政党）ごとの得票数を読む。

都道府県の選挙管理委員会ごとに書式が違うので、決まった行や列ではなく次の手がかりで読む。

- 得票数の列: 開票区の行に数値がある列。見出しが「計」「合計」「得票数計」や「…率」の列は除く
- 参議院の比例代表（政党別）は政党ごとの「得票総数」の列だけを取り、「政党等の得票総数」などの内訳の列は除く
- 見出し: 得票数の列より上の行。左の見出しのセルが「候補者名」の行が候補者名、「党派名」「政党名」を
  含む行が政党名。左の見出しが空の行は、上の行の見出しを引き継ぐ
- 開票区の行: 得票数の列より左にある最初の文字のセル。「…計」で終わる行は合計の行として除き、
  検算に使う。下の段に字下げした行が続く行（振興局・支庁・政令市）と、「北区」に対する
  「北区第１」のように、名前に「第…」を付けた行がある行も、まとめの行として除く
- 検算: 開票区の行の和が、シートの最後の合計の行と TOLERANCE 票より大きくずれたら止める。それ以下のずれは
  mismatches として返す
"""

import re
import unicodedata

HEADER_LABEL = re.compile(r"番号|候補者|党派|政党|開票区名|市区町村名")
TOTAL_HEADER = re.compile(r"^(得票数?)?(合?計|総数)$")
RATE_HEADER = re.compile(r"率")
# 参議院の比例代表の政党別の表は、政党ごとに「得票総数」「政党等の得票総数」「名簿登載者の得票総数」の
# 3 列がある。内訳の 2 列は取らない
BREAKDOWN_HEADER = re.compile(r"政党等の|名簿登載者|特定枠|を除く")
TOTAL_ROW = re.compile(r"(計|合計|総計)$")
PART = re.compile(r"^(.+?)第[0-9０-９一二三四五六七八九十]+(区|投票区|開票区)?$")
SPACES = re.compile(r"[\s　]+")
# 合計の行との差をこの票数まで許す。原典の合計の行が開票区の和と数票ずれていることがある
# （第 27 回参議院の兵庫県の比例代表で 1 票）。読み違いなら差はもっと大きくなる
TOLERANCE = 10


class NoAreaRows(ValueError):
    """開票区の行が無いシート（政党の一覧など）。"""


def text(value) -> str:
    return "" if value is None else SPACES.sub(" ", str(value)).strip()


def compact(value) -> str:
    """名前の空白を除き、NFKC で揃える（「道　下　　大　樹」→「道下大樹」）。"""
    return SPACES.sub("", unicodedata.normalize("NFKC", text(value)))


def number(value) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    raw = compact(value).replace(",", "")
    if raw in ("-", "－", "―", "‐"):
        return 0.0
    try:
        return float(raw)
    except ValueError:
        return None


def parse_sheet(rows: list[list], file: str = "", sheet: str = "", prefectures: frozenset = frozenset()) -> dict:
    """シートの行から {"columns": [{candidate, party}], "areas": [{name, parent, votes, prefecture}], "total": [..]} を返す。

    prefectures に都道府県名を渡すと、開票区の行より上にある都道府県名の行（ブロックの表のまとめの行）を
    その開票区の prefecture にする。
    """
    width = max((len(r) for r in rows), default=0)
    rows = [list(r) + [None] * (width - len(r)) for r in rows]
    numeric = [[number(v) is not None and text(v) != "" for v in r] for r in rows]

    # 開票区の行: 数値が 2 つ以上あり、その左に見出しでない文字のセルがある最初の行（届出番号の行は除く）
    def label_of(i: int, first_value: int) -> tuple[int, str] | None:
        for c in range(first_value):
            if text(rows[i][c]) and not numeric[i][c]:
                return c, text(rows[i][c])
        return None

    start = None
    for i, flags in enumerate(numeric):
        if sum(flags) >= 2:
            first = flags.index(True)
            found = label_of(i, first) if first > 0 else None
            if found and not HEADER_LABEL.search(found[1]):
                start = i
                break
    if start is None:
        raise NoAreaRows(f"{file} {sheet}: 開票区の行が無い")
    first_value = numeric[start].index(True)

    # 見出しの行を上から読む
    labels: dict[int, dict[str, str]] = {c: {} for c in range(first_value, width)}
    breakdown = {c for c in range(first_value, width) for i in range(start) if BREAKDOWN_HEADER.search(text(rows[i][c]))}
    current = ""
    for i in range(start):
        head = " ".join(text(v) for v in rows[i][:first_value] if text(v))
        values = {c: text(rows[i][c]) for c in range(first_value, width) if text(rows[i][c])}
        if head:
            current = head
        if not values or len(values) == 1 and not head:
            continue
        kind = "candidate" if "候補者" in current else "party" if re.search(r"党派|政党", current) else "number" if "番号" in current else None
        if kind:
            for c, v in values.items():
                labels[c].setdefault(kind, v)

    columns = []
    for c in range(first_value, width):
        name = labels[c].get("candidate") or labels[c].get("party")
        if not name or c in breakdown or TOTAL_HEADER.match(compact(name)) or RATE_HEADER.search(name):
            continue
        columns.append({"index": c, "candidate": labels[c].get("candidate"), "party": labels[c].get("party")})
    if not columns:
        raise ValueError(f"{file} {sheet}: 候補者・政党の列が無い")

    # 開票区の行
    entries = []
    prefecture = None
    parents: dict[int, str] = {}  # 段ごとの直近の名前。字下げした行の上の段（「札幌市」の下の「中央区」など）
    for i in range(start, len(rows)):
        found = label_of(i, first_value)
        if found and compact(found[1]) in prefectures:
            prefecture = compact(found[1])
        if not found or not any(numeric[i][c["index"]] for c in columns):
            continue
        level, name = found
        parents = {k: v for k, v in parents.items() if k < level} | {level: name}
        parent = parents[max(k for k in parents if k < level)] if any(k < level for k in parents) else None
        votes = [number(rows[i][c["index"]]) or 0.0 for c in columns]
        entries.append({"row": i + 1, "level": level, "name": name, "parent": parent, "votes": votes, "prefecture": prefecture})
    totals = [e for e in entries if TOTAL_ROW.search(compact(e["name"]))]
    areas = [e for e in entries if not TOTAL_ROW.search(compact(e["name"]))]

    # まとめの行を除く: 下の段が続く行と、「…第N」の行がある行
    names = {compact(e["name"]) for e in areas}
    keep = []
    for n, e in enumerate(areas):
        nxt = areas[n + 1] if n + 1 < len(areas) else None
        if nxt and nxt["level"] > e["level"]:
            continue
        own = compact(e["name"])
        if any(PART.match(other) and PART.match(other)[1] == own for other in names):
            continue
        keep.append(e)

    # 検算: シートの最後の合計の行（無ければ検算しない）
    mismatches = []
    if totals:
        expected = totals[-1]["votes"]
        got = [sum(e["votes"][k] for e in keep) for k in range(len(columns))]
        if any(abs(a - b) > TOLERANCE for a, b in zip(expected, got)):
            raise ValueError(f"{file} {sheet}: 開票区の和が合計の行（{totals[-1]['name']}）と合わない: {got} != {expected}")
        mismatches = [
            {"sheet": sheet, "column": c["candidate"] or c["party"], "areas_sum": round(a, 3), "total_row": b}
            for c, a, b in zip(columns, got, expected)
            if abs(a - b) > 0.01
        ]
    return {"columns": columns, "areas": keep, "total": totals[-1]["votes"] if totals else None, "mismatches": mismatches}
