"""取り込み前に提供元のファイルの形を見るための一時スクリプト（main には入れない）。"""
import io, re, time, urllib.request
from pathlib import Path
import openpyxl, xlrd

OUT = Path("probe/out"); OUT.mkdir(parents=True, exist_ok=True)
UA = "queria-dataset-soumu (+https://queria.io/)"

def get(url):
    time.sleep(1.0)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def links(url, enc, pat):
    html = get(url).decode(enc, "replace")
    found = re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, re.S)
    clean = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)).strip()
    return "\n".join(f"{h}\t{clean(t)}" for h, t in found if re.search(pat, h))

def dump_xlsx(name, data, nrows=40, ncols=30):
    lines = []
    try:
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        for ws in wb.worksheets:
            lines.append(f"### sheet {ws.title} dims={ws.dimensions}")
            for i, row in enumerate(ws.iter_rows(values_only=True)):
                if i >= nrows: break
                lines.append("\t".join("" if v is None else str(v) for v in row[:ncols]))
    except Exception:
        bk = xlrd.open_workbook(file_contents=data)
        for sh in bk.sheets():
            lines.append(f"### sheet {sh.name} nrows={sh.nrows} ncols={sh.ncols}")
            for i in range(min(nrows, sh.nrows)):
                lines.append("\t".join(str(v) for v in sh.row_values(i)[:ncols]))
    (OUT / f"{name}.txt").write_text("\n".join(lines))

def save(name, text):
    (OUT / name).write_text(text)

def job(name, fn):
    try:
        fn()
    except Exception as e:
        save(f"{name}.error.txt", repr(e))

S = "https://www.soumu.go.jp"
for n in (49, 50, 51):
    job(f"senkyo_shugiin{n}", lambda n=n: save(f"senkyo_shugiin{n}_links.txt",
        links(f"{S}/senkyo/senkyo_s/data/shugiin{n}/shikuchouson.html", "utf-8", r"(?i)\.(xlsx?|pdf|csv)$")))
job("senkyo_sangiin27", lambda: save("senkyo_sangiin27_links.txt",
    links(f"{S}/senkyo/senkyo_s/data/sangiin27/sangiin27_8.html", "utf-8", r"(?i)(\.(xlsx?|pdf|csv)$|sangiin27)")))
job("senkyo51_smd_hokkaido", lambda: dump_xlsx("senkyo51_smd_hokkaido", get(f"{S}/main_content/001062204.xlsx"), 60))
job("senkyo51_pr_hokkaido", lambda: dump_xlsx("senkyo51_pr_hokkaido", get(f"{S}/main_content/001062189.xlsx"), 60))
job("senkyo51_smd_tokyo", lambda: dump_xlsx("senkyo51_smd_tokyo", get(f"{S}/main_content/001062218.xlsx"), 60))

M = "https://www.maff.go.jp/j/tokei/census/shuraku_data/2025/sa"
for y in (2005, 2010, 2015, 2020, 2025):
    job(f"maff_sa_{y}", lambda y=y: save(f"maff_sa_{y}_links.txt",
        links(f"{M}/{y}/sa_{y}.html", "utf-8", r"(?i)\.(xlsx?|csv|zip)$")))
job("maff_format", lambda: dump_xlsx("maff_format", get(f"{M}/format_sa.xlsx"), 200, 15))
job("maff_sa0001_2020", lambda: dump_xlsx("maff_sa0001_2020", get(f"{M}/2020/SA0001_2020_2025_00.xlsx"), 25))

J = "https://www.data.jma.go.jp/stats/etrn/view"
for name, q in [("tokyo_a1", "monthly_s3.php?prec_no=44&block_no=47662&year=&month=&day=&view=a1"),
                ("tokyo_p5", "monthly_s3.php?prec_no=44&block_no=47662&year=&month=&day=&view=p5")]:
    job(f"jma_{name}", lambda q=q, name=name: (OUT / f"jma_{name}.html").write_bytes(get(f"{J}/{q}")))
for f in sorted(OUT.iterdir()):
    print(f.name, f.stat().st_size)
