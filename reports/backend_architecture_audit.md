# Backend Architecture Audit

## Current Architecture Overview
The current backend relies on `OutcomeOrchestrator` to string together multiple services (`MissionDetectionService`, `CartGenerationService`, `VerificationService`, `RiskService`, `RegretPreventionService`, `SimulatorService`).
Recently, a `Universal Intent Filter` was added to the Orchestrator as a bandage to prevent leakage of blacklisted or trait-mismatched products.

## Flaws Identified

### 1. Hardcoded Logic vs Intelligence
* **Mission Overrides:** The Orchestrator hardcodes mission overrides based on text (e.g., `if "month" in text_lower: mission_id = "monthly_grocery_refill"`).
* **Reasoning Text:** The Orchestrator hardcodes the rationale for products based on string matching (e.g., `if "rice" in title: reason = "staple grains"`).
* **Risk Engine:** Employs static mathematical weights (`(base_risk * 0.4) + (critical_missing_count * 8)...`).
* **Simulator:** Improvement is hardcoded as `min(40, int((95 - current_success) * 0.75))`. It does not simulate *why* the success improves, just bumps a number.

### 2. Graph Dominates Reasoning
* The Cart Generation scores items heavily on `graph_degree` and direct graph edges (`REQUIRES`, `OPTIONAL`, `DEPENDS_ON`).
* It normalises the graph degree to 60 points and gives up to +40 points for direct edges.
* The Intent Filter and Utility Filter are implemented as subtractive penalties or minor bonuses on top of the graph score, meaning the graph still dictates the foundational score.
* Verification is strictly checking graph edges (`REQUIRES#` and `OPTIONAL#`), and its "recommended products" are purely based on `SUBSTITUTES_FOR`.
* Regret prevention only checks `OPTIONAL#`, `DEPENDS_ON#`, and `COMPATIBLE_WITH#` edges.

### 3. Shallow Mission Understanding
* Missions are currently just strings mapped to `MISSION_INTENT_PROFILES` with broad `required`, `preferred`, and `forbidden` traits.
* This isn't deep enough to define "Mission Readiness" or semantic fulfillment. Verification scores readiness merely by counting how many `critical` items from a JSON template are matched by simple keywords.

### 4. Patching Outputs instead of Fixing Root Causes
* The recent "Universal Orchestrator Filter" strips bad products just before they reach the user. This means the engine *generates* bad ideas, and then a filter hides them, rather than the engine understanding *why* the product is bad and never considering it.

## Conclusion
The architecture is fundamentally a graph-traversal system with heuristic filters and hardcoded text generation slapped on top. It lacks a core semantic reasoning layer that understands *what* a mission actually needs to succeed.
