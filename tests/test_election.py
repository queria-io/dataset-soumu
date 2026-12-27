import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import Workbook

from pipelines.election import votes_of


class ElectionTest(unittest.TestCase):
    def test_excel_row_and_votes_with_empty_rows_and_columns(self):
        book = Workbook()
        sheet = book.active
        sheet["C3"], sheet["D3"], sheet["F3"] = "候補者名", "甲", "乙"
        sheet["C4"], sheet["D4"], sheet["F4"] = "津市", 12, 34
        sheet["C6"], sheet["D6"], sheet["F6"] = "伊勢市", 56, 78

        with TemporaryDirectory(dir=".") as directory:
            path = Path(directory) / "votes.xlsx"
            book.save(path)
            rows, _, _ = votes_of(
                path,
                {"election_id": "sangiin27"},
                {"election_type": "選挙区", "prefecture": "三重県", "block": None},
            )

        self.assertEqual(
            [
                (r["source_row"], r["counting_area"], r["candidate_name"], r["votes"])
                for r in rows
            ],
            [
                (4, "津市", "甲", 12),
                (4, "津市", "乙", 34),
                (6, "伊勢市", "甲", 56),
                (6, "伊勢市", "乙", 78),
            ],
        )
