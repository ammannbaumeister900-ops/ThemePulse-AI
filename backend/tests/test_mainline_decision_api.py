import unittest
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.mainline_decision_service import get_mainline_decision_overview
from app.main import get_mainline_decision


class MainlineDecisionApiTest(unittest.TestCase):
    def setUp(self):
        self._old_data_path = os.environ.get("MAINLINE_DATA_PATH")
        os.environ["MAINLINE_DATA_PATH"] = "missing-mainline-data.json"

    def tearDown(self):
        if self._old_data_path is None:
            os.environ.pop("MAINLINE_DATA_PATH", None)
        else:
            os.environ["MAINLINE_DATA_PATH"] = self._old_data_path

    def test_mainline_decision_contract(self):
        payload = get_mainline_decision_overview().model_dump()

        self.assertEqual(payload["market"]["stance"], "balanced")
        self.assertEqual(payload["data_quality"]["status"], "sample_fallback")
        self.assertTrue(payload["data_quality"]["warnings"])
        self.assertEqual(len(payload["opportunities"]), 2)
        self.assertEqual(len(payload["risks"]), 2)
        self.assertEqual(payload["opportunities"][0]["signal"], "worth_tracking")
        self.assertEqual(payload["risks"][0]["signal"], "overheated")
        self.assertEqual(payload["opportunities"][0]["score"], 75.6)
        self.assertEqual(payload["risks"][0]["score"], 88.3)
        self.assertEqual(payload["opportunities"][0]["signal_label"], "值得埋伏")
        self.assertEqual(payload["risks"][0]["signal_label"], "龙头滞涨")
        self.assertEqual(payload["opportunities"][0]["mainline_score"], 65.2)
        self.assertEqual(payload["opportunities"][0]["stock_role_type"], "核心受益股")
        self.assertIn("mlcc", payload["opportunities"][0]["chain_node_ids"])
        for card in payload["opportunities"] + payload["risks"]:
            self.assertGreaterEqual(card["score"], 0)
            self.assertLessEqual(card["score"], 100)
            self.assertGreaterEqual(card["mainline_score"], 0)
            self.assertLessEqual(card["mainline_score"], 100)
        self.assertEqual(len(payload["chain_map"]), 10)

    def test_every_homepage_card_has_detail(self):
        payload = get_mainline_decision_overview().model_dump()

        for card in payload["opportunities"] + payload["risks"]:
            detail = get_mainline_decision(card["theme_id"]).model_dump()
            self.assertEqual(detail["theme_id"], card["theme_id"])
            self.assertEqual(detail["score"], card["score"])

    def test_mainline_decision_detail_route(self):
        detail = get_mainline_decision(101).model_dump()

        self.assertEqual(detail["theme_id"], 101)
        self.assertEqual(detail["name"], "MLCC上游材料")
        self.assertEqual(detail["transmission"]["probability"], "high")

    def test_mainline_decision_detail_route_returns_404_for_unknown_theme(self):
        with self.assertRaises(Exception) as context:
            get_mainline_decision(999)
        self.assertEqual(getattr(context.exception, "status_code", None), 404)


if __name__ == "__main__":
    unittest.main()
