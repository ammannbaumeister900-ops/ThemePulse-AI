# Stage 3 Rules Engine Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first explainable scoring and signal rules for the AI mainline decision board.

**Architecture:** Add one focused backend rules module that converts normalized theme metrics into scores, lifecycle stages, and decision signals. Keep the existing API response shape stable by having the service derive its mock cards from rule inputs instead of hard-coded final decisions.

**Tech Stack:** Python 3, FastAPI, Pydantic, unittest.

---

### Task 1: Rule Function Tests

**Files:**
- Create: `backend/tests/test_mainline_decision_rules.py`

- [ ] **Step 1: Write failing tests**

Create tests that import `MainlineRuleInput`, `calculate_opportunity_score`, `calculate_risk_score`, `calculate_mainline_score`, `classify_lifecycle_stage`, and `classify_signal` from `app.services.mainline_decision_rules`.

Test behaviors:
- Strong fundamentals with low heat scores as a latent opportunity.
- Extreme heat with weak fundamentals scores as risk.
- Pullback without invalidation maps to second-wave observation.
- High crowding and leader stalling maps to overheated risk.
- Score outputs stay in the 0-100 range.

- [ ] **Step 2: Verify tests fail**

Run: `python -m unittest backend.tests.test_mainline_decision_rules -v`

Expected: FAIL because `app.services.mainline_decision_rules` does not exist yet.

### Task 2: Minimal Rules Module

**Files:**
- Create: `backend/app/services/mainline_decision_rules.py`
- Test: `backend/tests/test_mainline_decision_rules.py`

- [ ] **Step 1: Implement the rule input model and scoring functions**

Add a dataclass `MainlineRuleInput` with normalized 0-100 metric fields used by the v1 formulas:
- `fundamental_score`
- `fund_score`
- `heat_score`
- `heat_delta_7d`
- `heat_delta_30d`
- `expectation_gap_score`
- `transmission_score`
- `overseas_mapping_score`
- `catalyst_score`
- `price_position_score`
- `crowding_score`
- `invalidation_score`
- `fund_outflow_score`
- `catalyst_realization_score`
- `low_purity_hype_score`
- `leader_strength_score`
- `leader_stalling_score`
- `pullback_score`
- `volume_contraction_score`

Implement:
- `calculate_opportunity_score`
- `calculate_risk_score`
- `calculate_mainline_score`
- `classify_lifecycle_stage`
- `classify_signal`

- [ ] **Step 2: Verify rules pass**

Run: `python -m unittest backend.tests.test_mainline_decision_rules -v`

Expected: PASS.

### Task 3: Service Uses Rules

**Files:**
- Modify: `backend/app/services/mainline_decision_service.py`
- Modify: `backend/tests/test_mainline_decision_api.py`

- [ ] **Step 1: Add service contract assertions**

Extend the API contract test to assert:
- Opportunity card scores are derived and remain in 0-100.
- Risk card scores are derived and remain in 0-100.
- The first opportunity remains `worth_tracking`.
- The first risk remains `overheated`.

- [ ] **Step 2: Refactor service inputs**

Change service data from hard-coded card outputs to local sample `MainlineRuleInput` records. Build `MainlineDecisionCard` values by calling the rule functions and selecting opportunity/risk lists from the classified signal.

- [ ] **Step 3: Verify backend tests pass**

Run: `python -m unittest discover -s backend\tests -v`

Expected: all tests pass.

### Task 4: Final Verification

**Files:**
- No production file changes unless tests reveal a mismatch.

- [ ] **Step 1: Run backend suite**

Run: `python -m unittest discover -s backend\tests -v`

Expected: all tests pass.

- [ ] **Step 2: Check frontend typecheck only if dependencies exist**

Run: `Test-Path frontend\node_modules`

If true, run: `npm run typecheck` in `frontend`.

If false, record that frontend typecheck was not run because dependencies are not installed.

### Self-Review

- Spec coverage: Covers stage 3 scoring, lifecycle, and signal rules. Details page, real data, and engineering cleanup remain out of scope by design.
- Placeholder scan: No placeholders or unresolved implementation steps.
- Type consistency: Rule function names and service task names are consistent across tasks.
