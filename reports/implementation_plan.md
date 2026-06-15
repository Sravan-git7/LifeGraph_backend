# Human Intent Engine Implementation Plan

## Goal Description
Transform the backend from a purely graph-dependent cart generation system into a semantic, human-intent-driven mission intelligence system. The system should understand *why* a product fits a mission based on its intrinsic qualities and serving capacities, rather than blindly following database edges.

## Proposed Changes

### `backend/src/intelligence/human_intelligence/`

We will introduce a new python module dedicated to human-like reasoning.

#### [NEW] [mission_semantics.py](file:///d:/LifeGraph-Integration/backend/src/intelligence/human_intelligence/mission_semantics.py)
- **`MISSION_SEMANTICS` dictionary:** Defines `must_have`, `important`, `nice_to_have`, `avoid`, and `hard_negative` arrays for all missions. This replaces the shallow trait profiles and template lists currently in use.

#### [NEW] [product_knowledge.py](file:///d:/LifeGraph-Integration/backend/src/intelligence/human_intelligence/product_knowledge.py)
- **`PRODUCT_KNOWLEDGE_ENGINE`:** A class/dictionary that builds upon `_infer_product_traits()`. It will map products to `human_categories`, `use_cases`, `portability`, `preparation_effort`, etc., overriding graph limitations.

#### [NEW] [audience_inference.py](file:///d:/LifeGraph-Integration/backend/src/intelligence/human_intelligence/audience_inference.py)
- **`AUDIENCE_INFERENCE_ENGINE`:** Analyzes mission, text, and parameter context to infer the correct audience demographic (e.g., family, travelers, adults).

#### [NEW] [serving_capacity.py](file:///d:/LifeGraph-Integration/backend/src/intelligence/human_intelligence/serving_capacity.py)
- **`SERVING_CAPACITY_ENGINE`:** Replaces the fake `quantity = guest_count` logic. Infers logical serving sizes (e.g. 2L drink = 8 servings) based on product titles/categories and calculates `ceil(guests / capacity)`.

---

### Backend Service Modifications

#### [MODIFY] [cart_generation/service.py](file:///d:/LifeGraph-Integration/backend/src/engines/domains/cart_generation/service.py)
- Integrate `MISSION_SEMANTICS` and `PRODUCT_KNOWLEDGE_ENGINE`.
- Replace the current score formula with: `final_score = 0.20*graph_score + 0.25*intent_score + 0.20*utility_score + 0.35*human_relevance_score`.
- Enforce hard negatives (score = 0).
- Integrate `SERVING_CAPACITY_ENGINE` to calculate realistic item quantities.
- Generate explicit, detailed `why_selected` reasoning lists based on the exact semantic match.

#### [MODIFY] [verification/service.py](file:///d:/LifeGraph-Integration/backend/src/engines/domains/verification/service.py)
- Redefine Readiness Score to reflect semantic mission completion instead of just graph edge checks. E.g., if a birthday party is missing "cake", readiness drops drastically.
- Modify the Recommendation engine to use semantic needs rather than blindly chasing `SUBSTITUTES_FOR` graph edges.

#### [MODIFY] [simulator/service.py](file:///d:/LifeGraph-Integration/backend/src/engines/domains/simulator/service.py)
- Implement True Simulation Engine. Success probability will evaluate logical mission-fulfillment questions (e.g. "Can guests eat?") instead of artificial numeric formulas.

#### [MODIFY] [master_orchestrator.py](file:///d:/LifeGraph-Integration/backend/src/orchestration/master_orchestrator.py)
- Call the `AUDIENCE_INFERENCE_ENGINE` to set the audience context.
- Update downstream requests and response generation to utilize the new explainable reasoning format (`product`, `score`, `why_selected`).

## Verification Plan

### Automated / Manual Script Verification
We will run a newly created validation script (`reports/validation_runner.py`) to execute all target missions (birthday_party, train_journey, weight_loss, etc.).

We will generate 6 validation reports to prove the improvement:
- `final_mission_accuracy.md`
- `human_relevance_validation.md`
- `quantity_validation.md`
- `readiness_validation.md`
- `recommendation_quality_validation.md`
- `final_go_no_go.md`

These will compare the OLD system outputs against the NEW system outputs, proving false positives are removed, recommendation quality is up, and quantities are realistic.
