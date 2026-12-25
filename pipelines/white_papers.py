"""白書の掲載ページから、年版ごとの PDF の一覧・原本・文字起こしを取り込む。

取り込みは shared/white_papers.py。

出力: soumu._source.white_paper_links（1 行 = 掲載ページの PDF へのリンク）、
      soumu._source.white_paper_files（1 行 = 取得した PDF。ページごとの文字起こしを持つ）
"""

import os

from shared.white_papers import WhitePaper, ingest_white_papers

PAPERS = [
    WhitePaper(
        "情報通信白書",
        "https://www.soumu.go.jp/johotsusintokei/whitepaper/index.html",
        edition_url="https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r{reiwa}/pdf/index.html",
    ),
    WhitePaper("地方財政白書", "https://www.soumu.go.jp/menu_seisaku/hakusyo/index.html", "地方財政"),
    WhitePaper("公害紛争処理白書", "https://www.soumu.go.jp/kouchoi/knowledge/nenji/main.html"),
    WhitePaper("消防白書", "https://www.fdma.go.jp/publication/", "消防白書"),
]
# これを超えたら次の PDF に進まず、残りを次の回に回す
MAX_MINUTES = int(os.environ.get("WHITE_PAPERS_MAX_MINUTES", "60"))


def download_white_papers() -> None:
    ingest_white_papers("soumu", PAPERS, user_agent="queria-dataset-soumu (+https://queria.io/)", max_minutes=MAX_MINUTES)
