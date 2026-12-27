import unittest

from pipelines.settlement_layout import parse


class SettlementLayoutTest(unittest.TestCase):
    def test_town_names_and_totals_without_entity_codes(self):
        grid = [
            ["町村別 概況"],
            ["団体名", "住民基本台帳登載人口"],
            ["広島県"],
            ["加計町", 4383],
            ["計画町", 100],
            ["合　計", 4483],
            ["広島県計", 4483],
            ["全国計", 4483],
        ]
        layout = parse(grid, {}, {"sha256": "test", "fiscal_year": 2002}, None)

        self.assertEqual(
            layout["rows"],
            [
                ("test", 4, "広島県", "加計町", None),
                ("test", 5, "広島県", "計画町", None),
            ],
        )
