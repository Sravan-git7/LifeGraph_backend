# Quantity Engine Audit

## Current Quantity Logic
The quantity for each item is calculated in `CartGenerationService._generate_cart_graph_pipeline` (and the legacy pipeline) via the `compute_quantity` helper function.

### Logic Flaw
```python
def compute_quantity(product_id):
    serves_edges = self.graph_repo.query_by_pk(f"PRODUCT#{product_id}", "SERVES#")
    serves_per_unit = 1
    for edge in serves_edges:
        sk = edge.get("SK", "")
        parts = sk.split("#")
        if len(parts) >= 3:
            match = re.search(r'(\d+)', parts[2])
            if match:
                serves_per_unit = max(1, int(match.group(1)))
    return math.ceil(guest_count / serves_per_unit)
```

1. **Guest Count Dependency:** The quantity calculation is heavily tied to `guest_count` (or `family_size`). If no graph edge explicitly defines `SERVES#X`, `serves_per_unit` defaults to 1.
2. **Fake Quantities:** As a result, if there are 20 guests and no `SERVES#` edge, the system puts exactly `20` of that product into the cart. For example, 20 packets of a 5kg rice bag, or 20 bottles of cooking oil. This is completely artificial and incorrect.
3. **Graph Dependency:** It strictly relies on the graph having a `SERVES#` edge for every single product, which is impossible to maintain and scales poorly.

## How to Fix It
Introduce a `SERVING_CAPACITY_ENGINE`.
Instead of relying on graph edges, use semantic product knowledge to assign a serving capacity based on the product type and quantity (e.g., a "2L soft drink" serves 8, a "400g cake mix" serves 8). The quantity should be derived from the product's intrinsic serving capacity relative to the guest count, independent of explicit graph connections.
