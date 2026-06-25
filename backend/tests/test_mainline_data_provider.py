import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.mainline_data_provider import load_mainline_source


class MainlineDataProviderTest(unittest.TestCase):
    def test_loads_external_json_records(self):
        payload = {
            "market": {
                "as_of": "2026-06-21",
                "heat_level": "medium",
                "lifecycle_stage": "starting",
                "summary": "外部数据源驱动的主线判断。",
                "risk_appetite": "medium",
                "stance": "balanced",
            },
            "records": [
                {
                    "theme_id": 301,
                    "name": "测试AI材料",
                    "kind": "opportunity",
                    "chain_position": "AI服务器 → 测试材料",
                    "chain_node_ids": ["materials"],
                    "metrics": {
                        "fundamental_score": 82,
                        "fund_score": 70,
                        "heat_score": 35,
                        "heat_delta_7d": 16,
                        "heat_delta_30d": 22,
                        "expectation_gap_score": 78,
                        "transmission_score": 72,
                        "overseas_mapping_score": 65,
                        "catalyst_score": 68,
                        "price_position_score": 42,
                    },
                    "reason": "外部证据显示基本面增强但热度不高。",
                    "action": "重点跟踪。",
                    "risk_hint": "等待订单验证。",
                    "confidence": "high",
                    "evidence_count": 5,
                    "stock_role_type": "核心受益股",
                    "evidence_href": "/themes/301",
                }
            ],
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "mainline.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

            source = load_mainline_source(path)

        self.assertEqual(source.quality.status, "file")
        self.assertEqual(source.market.summary, "外部数据源驱动的主线判断。")
        self.assertEqual(len(source.records), 1)
        self.assertEqual(source.records[0].theme_id, 301)
        self.assertEqual(source.records[0].metrics.fundamental_score, 82)

    def test_missing_file_uses_sample_fallback_with_warning(self):
        source = load_mainline_source(Path("missing-mainline-data.json"))

        self.assertEqual(source.quality.status, "sample_fallback")
        self.assertGreaterEqual(len(source.records), 4)
        self.assertTrue(source.quality.warnings)

    def test_loads_stage_five_real_data_extensions(self):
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
                    "metrics": {"fundamental_score": 70, "fund_score": 65, "heat_score": 40},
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
                                "rule_description": "成分股成交额回落",
                                "current_status": "not_triggered",
                                "evidence": "当前未触发",
                            }
                        ],
                        "catalysts": [
                            {
                                "event_name": "产业数据更新",
                                "event_type": "行业数据",
                                "event_date": "2026-07-01",
                                "importance_score": 60,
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
            source = load_mainline_source(path)

        self.assertEqual(source.records[0].stocks[0]["code"], "000001")
        self.assertEqual(source.records[0].detail["capital_summary"], "真实成交额与成分股强度汇总")


if __name__ == "__main__":
    unittest.main()
