import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.mainline_decision_rules import (
    MainlineRuleInput,
    calculate_mainline_score,
    calculate_opportunity_score,
    calculate_risk_score,
    classify_lifecycle_stage,
    classify_signal,
)


class MainlineDecisionRulesTest(unittest.TestCase):
    def test_strong_fundamental_low_heat_scores_as_latent_opportunity(self):
        metrics = MainlineRuleInput(
            fundamental_score=84,
            fund_score=62,
            heat_score=32,
            heat_delta_7d=18,
            expectation_gap_score=86,
            transmission_score=72,
            overseas_mapping_score=68,
            catalyst_score=70,
            price_position_score=38,
        )

        self.assertGreaterEqual(calculate_opportunity_score(metrics), 75)
        self.assertEqual(classify_lifecycle_stage(metrics), "潜伏期")
        self.assertEqual(classify_signal(metrics), "worth_tracking")

    def test_extreme_heat_weak_fundamental_scores_as_risk(self):
        metrics = MainlineRuleInput(
            fundamental_score=35,
            fund_score=44,
            heat_score=94,
            heat_delta_7d=31,
            crowding_score=86,
            invalidation_score=28,
            fund_outflow_score=34,
            catalyst_realization_score=62,
            low_purity_hype_score=82,
            leader_stalling_score=68,
        )

        self.assertGreaterEqual(calculate_risk_score(metrics), 75)
        self.assertEqual(classify_lifecycle_stage(metrics), "高潮期")
        self.assertEqual(classify_signal(metrics), "overheated")

    def test_pullback_without_invalidation_maps_to_second_wave_observation(self):
        metrics = MainlineRuleInput(
            fundamental_score=78,
            fund_score=66,
            heat_score=48,
            heat_delta_7d=-16,
            heat_delta_30d=12,
            catalyst_score=74,
            leader_strength_score=72,
            pullback_score=70,
            volume_contraction_score=76,
            invalidation_score=16,
            fund_outflow_score=22,
        )

        self.assertEqual(classify_lifecycle_stage(metrics), "二波期")
        self.assertEqual(classify_signal(metrics), "pullback_watch")

    def test_high_crowding_and_leader_stalling_maps_to_overheated_risk(self):
        metrics = MainlineRuleInput(
            fundamental_score=58,
            fund_score=70,
            heat_score=88,
            heat_delta_7d=24,
            crowding_score=90,
            leader_stalling_score=85,
            low_purity_hype_score=74,
        )

        self.assertEqual(classify_signal(metrics), "overheated")

    def test_scores_are_clamped_to_zero_to_one_hundred(self):
        metrics = MainlineRuleInput(
            fundamental_score=130,
            fund_score=-20,
            heat_score=160,
            expectation_gap_score=150,
            transmission_score=120,
            overseas_mapping_score=110,
            catalyst_score=130,
            crowding_score=140,
            invalidation_score=125,
            fund_outflow_score=115,
            catalyst_realization_score=105,
            low_purity_hype_score=135,
        )

        scores = [
            calculate_opportunity_score(metrics),
            calculate_risk_score(metrics),
            calculate_mainline_score(metrics),
        ]

        for score in scores:
            self.assertGreaterEqual(score, 0)
            self.assertLessEqual(score, 100)


if __name__ == "__main__":
    unittest.main()
