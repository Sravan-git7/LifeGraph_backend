# Graph Dependency Audit

## Current Graph Usage
The system relies heavily on the DynamoDB graph structure for almost every intelligent decision.

### 1. Cart Generation (`CartGenerationService`)
* Scores products based on `graph_degree` (number of connections).
* Gives massive flat point boosts (+30, +15, +10) if a product has a direct `REQUIRES#`, `OPTIONAL#`, or `DEPENDS_ON#` edge to the mission or another required product.
* This means the graph defines the base reality of the cart, and the intent/utility functions just lightly trim the edges.

### 2. Verification (`VerificationService`)
* Strict graph traversal. It literally queries `REQUIRES#` and `OPTIONAL#` edges to define the mission scope.
* It defines missing items strictly as items with a `REQUIRES#` edge that are not in the cart.
* Readiness score is calculated by cross-referencing cart items against the mission blueprint's critical/important lists, but the scope of what is checked relies heavily on the graph edges.

### 3. Recommendations (`VerificationService` & `RegretPreventionService`)
* Recommendations are pure `SUBSTITUTES_FOR` edge transversals.
* Regret prevention is pure `OPTIONAL#`, `DEPENDS_ON#`, and `COMPATIBLE_WITH#` edge transversals.
* No semantic judgment is applied to verify if the connected node is actually a good fit for the current dynamic context.

## How to Fix It
The graph should act as a supporting signal, not the absolute ground truth.
The primary signal must be the Human Relevance Engine, powered by semantic understanding of the mission's requirements and the product's capabilities. If a graph edge exists, it can provide a minor boost, but the absence of an edge should not prevent a perfectly suitable product from being recommended, nor should the presence of a weak edge force an irrelevant product into the cart.
