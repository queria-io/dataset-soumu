"""総務省のデータパイプライン。

1. plans: 行政事業レビューが挙げる計画・通知等の PDF を取得し、ページごとの本文の Parquet にする
2. local_finance: 市町村別決算状況調の Excel を取得し、セルの Parquet にする
3. code: 統計に用いる標準地域コードの CSV と Excel を取得し、行の NDJSON にする
4. similar_municipality: 類似団体別市町村財政指数表の団体の一覧と類型の設定を取得し、行の NDJSON にする
5. classification: 産業分類の対応表の Excel と PDF を取得し、行の NDJSON にする
6. election: 国政選挙の開票結果の Excel を取得し、開票区・候補者ごとの得票数の NDJSON にする
7. dbt: dbt ビルド
"""

import logging

from dbt.cli.main import dbtRunner

from pipelines import area_code, classification, election, municipal_settlement, plans, similar_municipality, white_papers

# dbt を読み込むとルートロガーが先に設定されるので、force で上書きする
logging.basicConfig(level=logging.INFO, format="%(message)s", force=True)
logger = logging.getLogger("pipelines")


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbt.invoke(command).success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def main():
    logger.info("1/7: plans (行政事業レビューが挙げる計画・通知等)")
    plans.download_plans()
    plans.build_plans_parquet()
    logger.info("white_papers (白書)")
    white_papers.download_white_papers()
    logger.info("2/7: local_finance (市町村別決算状況調)")
    municipal_settlement.download()
    municipal_settlement.build_parquet()
    logger.info("3/7: code (統計に用いる標準地域コード)")
    area_code.build()
    logger.info("4/7: similar_municipality (類似団体の類型)")
    similar_municipality.build()
    logger.info("5/7: classification (産業分類の対応表)")
    classification.build()
    logger.info("6/7: election (国政選挙の開票結果)")
    election.download()
    logger.info("7/7: dbt build")
    dbt_build()


if __name__ == "__main__":
    main()
