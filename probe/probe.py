"""取り込み前に提供元のファイルの形を見るための一時スクリプト（main には入れない）。"""
import io, re, time, urllib.request
from pathlib import Path
import openpyxl, xlrd
from python_calamine import CalamineWorkbook

OUT = Path("probe/out"); OUT.mkdir(parents=True, exist_ok=True)
UA = "queria-dataset-soumu (+https://queria.io/)"

def get(url):
    time.sleep(1.0)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def links(url, enc, pat):
    raw = get(url)
    m = re.search(rb'charset=["\']?([\w-]+)', raw[:3000])
    html = raw.decode(m.group(1).decode() if m else enc, "replace")
    found = re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
    clean = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)).strip()
    return "\n".join(f"{h}\t{clean(t)}" for h, t in found if re.search(pat, h))

def dump_xlsx(name, data, nrows=40, ncols=30):
    lines = []
    wb = CalamineWorkbook.from_filelike(io.BytesIO(data))
    for name_ in wb.sheet_names:
        rows = wb.get_sheet_by_name(name_).to_python()
        lines.append(f"### sheet {name_} rows={len(rows)} cols={max((len(r) for r in rows), default=0)}")
        for row in rows[:nrows]:
            lines.append("\t".join("" if v in (None, "") else str(v) for v in row[:ncols]))
    (OUT / f"{name}.txt").write_text("\n".join(lines))

def save(name, text):
    (OUT / name).write_text(text)

def job(name, fn):
    try:
        fn()
    except Exception as e:
        save(f"{name}.error.txt", repr(e))

S = "https://www.soumu.go.jp"
RAW = OUT / "raw"; RAW.mkdir(exist_ok=True)
def keep(name, url):
    data = get(url); (RAW / name).write_bytes(data); return data
for n in (49, 50, 51):
    job(f"senkyo_shugiin{n}", lambda n=n: save(f"senkyo_shugiin{n}_links.txt",
        links(f"{S}/senkyo/senkyo_s/data/shugiin{n}/shikuchouson.html", "utf-8", r".")))
for n in (25, 26, 27):
    job(f"senkyo_sangiin{n}", lambda n=n: save(f"senkyo_sangiin{n}_links.txt",
        links(f"{S}/senkyo/senkyo_s/data/sangiin{n}/sangiin{n}_8.html", "utf-8", r".")))
job("senkyo_sangiin27_8_01", lambda: save("senkyo_sangiin27_8_01_links.txt",
    links(f"{S}/senkyo/senkyo_s/data/sangiin27/sangiin27_8_01.html", "utf-8", r".")))
job("senkyo51_smd_hokkaido", lambda: dump_xlsx("senkyo51_smd_hokkaido", keep("s51_smd_01.xlsx", f"{S}/main_content/001062204.xlsx"), 80))
job("senkyo51_pr_hokkaido", lambda: dump_xlsx("senkyo51_pr_hokkaido", keep("s51_pr_01.xlsx", f"{S}/main_content/001062189.xlsx"), 80))
job("senkyo51_smd_tokyo", lambda: dump_xlsx("senkyo51_smd_tokyo", keep("s51_smd_13.xlsx", f"{S}/main_content/001062218.xlsx"), 80))
job("senkyo50_first", lambda: dump_xlsx("senkyo50_first", keep("s50_first.xlsx", f"{S}/main_content/000979538.xlsx"), 80))

M = "https://www.maff.go.jp/j/tokei/census/shuraku_data/2025/sa"
job("maff_format", lambda: dump_xlsx("maff_format", keep("format_sa.xlsx", f"{M}/format_sa.xlsx"), 300, 15))
job("maff_sa0001_2020", lambda: dump_xlsx("maff_sa0001_2020", get(f"{M}/2020/SA0001_2020_2025_00.xlsx"), 30, 60))
job("maff_sa1024_2025", lambda: dump_xlsx("maff_sa1024_2025", get(f"{M}/2025/SA1024_2025_2025_00.xlsx"), 30, 80))
for f in sorted(OUT.rglob("*")):
    print(f, f.stat().st_size)
