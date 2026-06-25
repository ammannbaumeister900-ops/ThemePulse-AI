import unittest
import os
import json
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.mainline_decision_service import get_mainline_decision_detail


class MainlineDecisionDetailTest(unittest.TestCase):
    def setUp(self):
        self._old_data_path = os.environ.get("MAINLINE_DATA_PATH")
        os.environ["MAINLINE_DATA_PATH"] = "missing-mainline-data.json"

    def tearDown(self):
        if self._old_data_path is None:
            os.environ.pop("MAINLINE_DATA_PATH", None)
        else:
            os.environ["MAINLINE_DATA_PATH"] = self._old_data_path

    def test_detail_contains_traceable_evidence_modules(self):
        detail = get_mainline_decision_detail(101).model_dump()

        self.assertEqual(detail["theme_id"], 101)
        self.assertEqual(detail["name"], "MLCC上游材料")
        self.assertEqual(detail["lifecycle"]["stage"], "潜伏期")
        self.assertEqual(detail["lifecycle"]["confidence"], "medium")
        self.assertEqual(len(detail["fundamentals"]["items"]), 4)
        self.assertEqual(len(detail["capital"]["items"]), 3)
        self.assertEqual(detail["heat"]["current_score"], 32)
        self.assertEqual(detail["expectation_gap"]["score"], 86)
        self.assertEqual(detail["transmission"]["probability"], "high")
        self.assertEqual(len(detail["invalidation_rules"]), 3)
        self.assertEqual(len(detail["catalysts"]), 2)
        self.assertEqual(detail["stock_purity"]["role_type"], "核心受益股")

    def test_unknown_detail_raises_key_error(self):
        with self.assertRaises(KeyError):
            get_mainline_decision_detail(999)

    def test_detail_uses_stage_five_real_data_extensions(self):
        payload = {
            "market": {
                "as_of": "2026-06-21",
                "heat_level": "medium",
                "lifecycle_stage": "rising",
                "summary": "real data",
                "risk_appetite": "medium",
                "stance": "balanced",
            },
            "records": [
                {
                    "theme_id": 501,
                    "name": "AI测试主题",
                    "kind": "opportunity",
                    "chain_position": "AI产业链 -> 测试",
                    "chain_node_ids": ["application"],
                    "metrics": {
                        "fundamental_score": 70,
                        "fund_score": 65,
                        "heat_score": 40,
                        "heat_delta_7d": 6,
                        "heat_delta_30d": 12,
                        "expectation_gap_score": 68,
                        "transmission_score": 60,
                        "catalyst_score": 55,
                        "price_position_score": 58,
                    },
                    "stocks": [
                        {
                            "code": "000001",
                            "name": "测试股份",
                            "pct_change": 3.2,
                            "turnover_amount": 120000000.0,
                            "purity_score": 78,
                            "role_type": "核心受益股",
                            "reason": "真实成分股行情映射",
                            "risks": ["业务纯度仍需公告验证"],
                        }
                    ],
                    "detail": {
                        "capital_summary": "真实成交额与成分股强度汇总",
                        "price_summary": "真实指数位置汇总",
                        "ma20_position": "高于20日均线",
                        "ma60_position": "高于60日均线",
                        "ma120_position": "高于120日均线",
                        "structure_flags": ["放量突破"],
                        "invalidation_rules": [
                            {
                                "rule_description": "真实证伪条件",
                                "current_status": "partially_triggered",
                                "evidence": "真实证据",
                            }
                        ],
                        "catalysts": [
                            {
                                "event_name": "真实催化剂",
                                "event_type": "行业数据",
                                "event_date": "2026-07-01",
                                "importance_score": 66,
                                "expected_impact": "验证趋势",
                                "is_realized": False,
                                "market_reaction_after_realized": "未兑现",
                            }
                        ],
                    },
                }
            ],
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "mainline.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            os.environ["MAINLINE_DATA_PATH"] = str(path)

            detail = get_mainline_decision_detail(501).model_dump()

        self.assertEqual(detail["capital"]["summary"], "真实成交额与成分股强度汇总")
        self.assertEqual(detail["price_position"]["summary"], "真实指数位置汇总")
        self.assertEqual(detail["stocks"][0]["code"], "000001")
        self.assertEqual(detail["stocks"][0]["role_type"], "核心受益股")
        self.assertEqual(detail["invalidation_rules"][0]["rule_description"], "真实证伪条件")
        self.assertEqual(detail["catalysts"][0]["event_name"], "真实催化剂")


if __name__ == "__main__":
    unittest.main()
