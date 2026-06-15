import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from scratch_benchmark import load_catalog
from intelligence.human_intelligence.planner import HumanPlanner

print("Loading catalog...")
all_products = load_catalog()
print(f"Loaded {len(all_products)} products.")

planner = HumanPlanner(all_products)
plan = planner.generate_plan("weight_loss_journey", 1, "I want to lose 10kg and improve my diet", {})

print("\n=== FINAL CART ===")
for p in plan.get("required_products", []):
    print(f"Required: {p.priority} - {p.title} (ID: {p.product_id})")
for p in plan.get("optional_products", []):
    print(f"Optional: {p.priority} - {p.title} (ID: {p.product_id})")
