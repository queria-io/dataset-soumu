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
job("s51_pr_tohoku", lambda: dump_xlsx("s51_pr_tohoku", keep("s51_pr_tohoku.xlsx", f"{S}/main_content/001062190.xlsx"), 80))
job("s51_pr_kinki", lambda: dump_xlsx("s51_pr_kinki", keep("s51_pr_kinki.xlsx", f"{S}/main_content/001062200.xlsx"), 80))
job("s50_pr_tohoku", lambda: dump_xlsx("s50_pr_tohoku", keep("s50_pr_tohoku.xlsx", f"{S}/main_content/000979621.xlsx"), 80))
job("s50_smd_tokyo", lambda: dump_xlsx("s50_smd_tokyo", keep("s50_smd_tokyo.xlsx", f"{S}/main_content/000979550.xlsx"), 80))
job("sa27_senkyoku_01", lambda: dump_xlsx("sa27_senkyoku_01", keep("sa27_senkyoku_01.xlsx", f"{S}/main_content/001086325.xlsx"), 80))
job("sa27_seitou_01", lambda: dump_xlsx("sa27_seitou_01", keep("sa27_seitou_01.xlsx", f"{S}/main_content/001086326.xlsx"), 80))
job("sa27_8_13", lambda: save("sa27_8_13_links.txt", links(f"{S}/senkyo/senkyo_s/data/sangiin27/sangiin27_8_13.html", "utf-8", r".")))
