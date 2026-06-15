# Product Resolution Audit

## Diagnostic Trace: Pipeline Flow

We traced the pipeline to identify exactly where real catalog products disappear.

1. **Mission Generation Phase**: The orchestrator receives the mission and delegates to `CartGenerationService`.
2. **Semantic Requirements Mapping**: The `Human Intelligence Engine` translates the mission into capabilities (e.g., "Portable food", "Cake").
3. **Candidate Product Selection**: 
   - `CartGenerationService` loops through all products in the graph.
   - It correctly evaluates `hr_score` (Human Relevance), `utility_score`, and `intent_score`.
4. **Product Scoring & Selection**: 
   - The final score is calculated as a weighted percentage: `(0.35 * hr_score) + (0.25 * intent_score) + (0.20 * utility_score) + (0.20 * graph_score)`.
   - **FAILURE POINT IDENTIFIED**: The `FINAL_SCORE_THRESHOLD` was left at a legacy graph-based absolute value of `180`. However, the new semantic logic outputs a percentage bounded at `100`. Therefore, NO product could ever exceed the threshold of `180`. Every single real catalog product is rejected here.
5. **Cart Assembly**: Because every product is rejected at the threshold step, the cart emerges completely empty (`Cart Cost = 0`).

## Why Semantic Categories Appeared as Recommendations
In the absence of a cart, the `VerificationService` detects that 100% of the mission requirements are missing. 
- It correctly identifies the missing semantic needs (e.g. `['bulk_item', 'cleaning_supply', 'staple']`).
- `OutcomeOrchestrator` merges these missing requirement *strings* into the `recommended_products` output array for legacy compatibility.
- This creates the illusion that the system is recommending categories instead of products, but it is actually just reporting missing needs.

## Root Cause Analysis Verdict
**C) Human Relevance Engine filters everything**
The Product Resolution Engine logic evaluates perfectly, but the absolute threshold cutoff systematically blocks 100% of products because they are scored on a percentage scale instead of the legacy cumulative scale.

## Resolution Plan
1. Re-calibrate `FINAL_SCORE_THRESHOLD` to a percentage scale (`50`).
2. Prevent `OutcomeOrchestrator` from pushing semantic strings into the product recommendation list.
3. Validate that real product IDs are correctly generated, placed in the cart, and outputted by the intelligence layer.
