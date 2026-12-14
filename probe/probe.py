"""取り込み前に提供元のファイルの形を見るための一時スクリプト（main には入れない）。
選挙の全ファイルを読み、キーが重なる行と開票区の名前の一覧を出す。"""
import collections, json, logging, sys
from pathlib import Path
sys.path[:0] = ["probe/el", "."]
logging.basicConfig(level=logging.INFO, format="%(message)s")
import election
OUT = Path("probe/out"); OUT.mkdir(parents=True, exist_ok=True)
try:
    election.download()
except Exception as e:
    (OUT / "election_error.txt").write_text(repr(e))
votes = [json.loads(l) for l in open("data/election/votes.ndjson")] if Path("data/election/votes.ndjson").exists() else []
src = {json.loads(l)["sha256"]: json.loads(l)["url"] for l in open("data/election/source_file.ndjson")} if votes else {}
keys = collections.Counter((v["source_sha256"], v["source_sheet"], v["source_row"], v["candidate_name_source"], v["party"]) for v in votes)
dups = [(src[k[0]],) + k[1:] + (n,) for k, n in keys.items() if n > 1]
(OUT / "election_dups.txt").write_text("\n".join(map(str, dups)))
areas = sorted({(v["election_id"], v["election_type"], v["prefecture"], v["counting_area"], v["counting_area_parent"]) for v in votes}, key=str)
(OUT / "election_areas.tsv").write_text("\n".join("\t".join(str(x) for x in a) for a in areas))
# 重なった行の Excel のシートの先頭を出す
for url in sorted({d[0] for d in dups})[:3]:
    import urllib.request
    from python_calamine import CalamineWorkbook
    path = Path("probe/out/raw") / url.rsplit("/", 1)[1]; path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": election.USER_AGENT})).read())
