# Leakage Root Cause Analysis

We audited the JSON payloads returned by the `OutcomeOrchestrator` to determine where suspicious products are persisting and why.

## Tracing the Flagged Products

### 1. Milk Bikis (in `healthy_lifestyle_start`)
* **Cart products:** NOT present (Successfully filtered by Intent Engine)
* **Required products:** NOT present
* **Optional products:** NOT present
* **Recommended products:** NOT present
* **Verification / Missing Items:** NOT present
* **Regret Prevention:** NOT present
* **Simulator output:** NOT present
* **Reasoning text:** **PRESENT**
  * `root.reasoning[5]: -> Readiness reduced due to missing critical items: Fortune Xpert Pro Sugar Conscious Edible Oil Pouch 1 L, Britannia Milk Bikis Milk Biscuits Pouch 280G...`
* **Classification: AUDIT FALSE POSITIVE**
* **Root Cause:** The intent engine successfully removes this item from the generated cart and the Orchestrator's intent filter removes it from `ver_res.recommended_products`. However, because it is hardcoded in the underlying graph dataset as `CRITICAL`, the `VerificationService` flags it as missing, and the Orchestrator's reasoning block parses it into the text trace. The user never receives this product as an actionable recommendation, only as internal debug/reasoning metadata.

### 2. Camphor (in `train_journey_essentials`)
* **Cart products:** NOT present
* **Recommended products:** NOT present (Filtered out by Orchestrator intent filter)
* **Verification / Missing Items:** **PRESENT** (`root.verification.critical_missing`, `root.verification.missing_items`, `root.verification.required_items`)
* **Regret Prevention:** **PRESENT** (`root.regret_prevention.forgotten_items`)
* **Simulator output:** **PRESENT** (`root.simulation.recommended_additions`)
* **Reasoning text:** **PRESENT**
* **Classification: REAL LEAKAGE**
* **Root Cause:** The Orchestrator applies the Intent Filter *only* to `ver_res.recommended_products`. However, `VerificationService` reads directly from the graph, exposing Camphor in its `missing_items` and `critical_missing` arrays. `RegretPreventionService` also directly reads graph edges and places Camphor in `forgotten_items`. The `SimulatorService` then merges `ver_res.recommended_products` and `reg_res.forgotten_items`, thus re-introducing Camphor into `simulation.recommended_additions`.

### 3. Detox Tea (in `train_journey_essentials`)
* **Reasoning text:** **PRESENT**
* **Classification: AUDIT FALSE POSITIVE**
* **Root Cause:** Same as Milk Bikis; it appears only as a string inside the Orchestrator's reasoning block, not in actionable arrays.

### 4. Aloe Vera (in `healthy_lifestyle_start`)
* **Cart products:** NOT present (Because it was dropped by the Utility Engine for having a low Utility Score)
* **Verification / Missing Items:** **PRESENT**
* **Recommended products:** **PRESENT**
* **Regret Prevention:** **PRESENT**
* **Simulator output:** **PRESENT**
* **Classification: FALSE POSITIVE (Contextually Valid)**
* **Root Cause:** Aloe Vera is a healthy beverage. It is correctly NOT penalised by the Intent Engine (it possesses neither `party_food` nor `dessert` forbidden traits). It is simply an item the graph says is required for health missions, and it passes the trait logic. It didn't make the cart because the cart prioritizes top items, but it safely passes as a valid recommendation.

### 5. Raw Fish
* **Classification: NOT FOUND**
* **Root Cause:** Fully purged by the system and safely handled.

## Resolution Plan
The issue requires us to apply the Intent Filter *universally* across all Orchestrator lists, not just `ver_res.recommended_products`.

If we filter `ver_res.critical_missing`, `ver_res.missing_items`, `ver_res.optional_missing`, `ver_res.important_missing`, and `reg_res.forgotten_items` at the Orchestrator level before passing them to the Simulator and Reasoning generator, we will achieve 0% leakage without touching the core engines.
