import importlib.util
import sys
import unittest
from pathlib import Path


def load_import_module():
    script_path = Path(__file__).resolve().parents[2] / "scripts" / "import-mainline-data.py"
    spec = importlib.util.spec_from_file_location("import_mainline_data", script_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class MainlineImportScriptTest(unittest.TestCase):
    def test_build_record_exports_stocks_and_detail_evidence(self):
        module = load_import_module()
        raw = module.ThemeRaw(
            name="AI应用",
            source_type="concept",
            event="AI应用产业数据更新",
            leader="测试股份",
            stock_count=2,
            pct_7d=6.5,
            pct_30d=12.0,
            latest_turnover=300000000.0,
            net_inflow=50000000.0,
            up_ratio=0.6,
            event_date=None,
            stocks=[
                {
                    "code": "000001",
                    "name": "测试股份",
                    "pct_change": 3.2,
                    "turnover_amount": 120000000.0,
                }
            ],
        )

        record = module._build_record(1001, raw, [raw.pct_7d], [raw.latest_turnover])

        self.assertEqual(record["stocks"][0]["code"], "000001")
        self.assertGreater(record["stocks"][0]["purity_score"], 0)
        self.assertIn("capital_summary", record["detail"])
        self.assertIn("price_summary", record["detail"])
        self.assertTrue(record["detail"]["invalidation_rules"])
        self.assertTrue(record["detail"]["catalysts"])


if __name__ == "__main__":
    unittest.main()
