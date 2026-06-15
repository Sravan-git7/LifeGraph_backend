# Recommendation Engine Audit

## Current Recommendation Logic
Recommendations are handled in `VerificationService` and `RegretPreventionService`.

### 1. Verification Service (`recommended_products`)
* Looks at `critical_missing` and `important_missing` products.
* For each missing product, it queries the graph for `SUBSTITUTES_FOR` edges.
* It blindly appends the target of the `SUBSTITUTES_FOR` edge to the `recommended_products` list.
* **Flaw:** This is pure graph edge traversal. If item A substitutes for missing item B, it recommends A. It does not check if A is highly relevant or utility-rich for the specific mission.

### 2. Regret Prevention Service (`forgotten_items`)
* Queries `OPTIONAL#` edges on the mission node.
* Queries `DEPENDS_ON#` and `COMPATIBLE_WITH#` edges on the products currently in the cart.
* Blindly appends these targets to `forgotten_items`.
* **Flaw:** Again, pure graph edge traversal. It assumes an item is a good recommendation simply because the graph says it's compatible or a dependency, without evaluating the Human Relevance or semantic fit of that specific item in the current context.

## How to Fix It
Replace edge-driven recommendation with a smart candidate generation and ranking pipeline:
1. **Identify Mission Need:** What is missing semantically? (e.g., "Missing a snack")
2. **Generate Candidates:** Find all products that fulfill this need (e.g., all products classified as "snack").
3. **Rank Candidates:** Score candidates using the Human Relevance Engine and Utility Ranking.
4. **Select:** Recommend the top-ranked products, regardless of whether a direct graph edge explicitly listed them as a substitute.
