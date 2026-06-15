"""
End-to-end benchmark: runs all 5 benchmark missions through the full planner
and prints actual cart selections with explanations.
Run from: backend/ with venv active.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

import boto3

BENCHMARKS = [
    ("weight_loss_journey",        1,  "I want to lose weight and eat healthy"),
    ("birthday_party",             25, "Birthday party for 25 kids"),
    ("train_journey_essentials",   3,  "Train journey for 3 people"),
    ("monthly_grocery_refill",     4,  "Monthly grocery for family of 4"),
    ("chicken_biryani",            4,  "Make chicken biryani for 4 people"),
    ("healthy_lifestyle_start",    1,  "Start a healthy lifestyle"),
    ("house_party",                20, "House party for 20 adults"),
    ("road_trip",                  4,  "Road trip for 4 people, 8 hours"),
    ("office_lunch",               1,  "Office lunch for myself"),
    ("family_breakfast",           4,  "Family breakfast for 4 people"),
]

TABLE_NAME = os.environ.get("DYNAMODB_TABLE_NAME", "LifeGraph")

def load_catalog():
    ddb   = boto3.resource("dynamodb", region_name="ap-south-1")
    table = ddb.Table(TABLE_NAME)
    products = {}
    resp  = table.scan()
    items = resp.get("Items", [])
    while "LastEvaluatedKey" in resp:
        resp  = table.scan(ExclusiveStartKey=resp["LastEvaluatedKey"])
        items.extend(resp.get("Items", []))
    for item in items:
        pk = item.get("PK", "")
        sk = item.get("SK", "")
        if pk.startswith("PRODUCT#") and sk == "METADATA":
            pid   = pk.split("#")[1]
            title = (item.get("display_title") or item.get("title") or "").strip()
            if title:
                products[pid] = {"title": title, "price": float(item.get("price", 0))}
    return products

def run_benchmark(all_products):
    from intelligence.human_intelligence.planner import HumanPlanner

    for mission_id, guest_count, request_text in BENCHMARKS:
        print(f"\n{'='*72}")
        print(f"  MISSION : {mission_id.upper()}")
        print(f"  GUESTS  : {guest_count}")
        print(f"  REQUEST : {request_text}")
        print(f"{'='*72}")

        planner = HumanPlanner(all_products)
        plan    = planner.generate_plan(mission_id, guest_count, request_text, {})

        status = plan.get("final_status", "?")
        cost   = plan.get("estimated_total_cost", 0)
        print(f"\n  STATUS : {status}   TOTAL COST : Rs {cost:.2f}")
        if plan.get("human_explanation"):
            print("\n  HUMAN ADVISOR PLAN:")
            print("  " + "\n  ".join(plan["human_explanation"].split("\n")))
        print(f"\n  Resolved caps : {plan.get('resolved_capabilities', [])}")
        print(f"  Recovered caps: {plan.get('recovered_capabilities', [])}")
        hard_missing = plan.get("hard_missing", [])
        hard_violations = plan.get("hard_violations", [])
        if hard_missing:
            print(f"  [HARD MISSING] : {hard_missing}")
        if hard_violations:
            print(f"  [HARD VIOLATION]: {hard_violations}")
        missing = plan.get("unrecoverable_capabilities", [])
        if missing:
            print(f"  [MISSING] : {missing}")

        all_products_out = plan.get("required_products", []) + plan.get("optional_products", [])
        if not all_products_out:
            print("  [WARN] Empty cart!")
            continue

        print(f"\n  CART ({len(all_products_out)} items):")
        print(f"  {'#':<3} {'PRIORITY':<10} {'QTY':<5} {'COST':<8} {'TITLE':<55}")
        print(f"  {'-'*90}")
        total = 0
        for i, cp in enumerate(all_products_out, 1):
            cost_i = getattr(cp, 'estimated_cost', 0) or 0
            total += cost_i
            title  = (getattr(cp, 'title', '') or '')[:53]
            qty    = getattr(cp, 'quantity', 1)
            pri    = getattr(cp, 'priority', '')
            print(f"  {i:<3} {pri:<10} {qty:<5} Rs{cost_i:<6.0f} {title}")

        print(f"\n  TOTAL: Rs {total:.2f}")

        # Show one sample explanation
        ev = plan.get("capability_evidence", [])
        if ev:
            e = ev[0]
            print(f"\n  SAMPLE EVIDENCE:")
            print(f"    Product   : {e.get('selected_product', '')[:60]}")
            print(f"    Capability: {e.get('capability_fulfilled', '')}")
            print(f"    Evidence  : {e.get('evidence', '')}")
            print(f"    Score     : {e.get('score', '')}")

        sim_trace = plan.get("simulation_trace", [])
        if sim_trace:
            print(f"\n  SIMULATION:")
            for line in sim_trace[:4]:
                print(f"    {line}")

if __name__ == "__main__":
    print("Loading catalog...")
    try:
        all_products = load_catalog()
        print(f"Loaded {len(all_products)} products.")
    except Exception as e:
        print(f"DDB error: {e} — using mock catalog")
        all_products = {
            "p1":  {"title": "Chicken Breast 500g Fresh", "price": 150},
            "p2":  {"title": "Eggs 12 pack", "price": 80},
            "p3":  {"title": "Paneer 200g Fresh", "price": 60},
            "p4":  {"title": "Rolled Oats 1kg", "price": 120},
            "p5":  {"title": "Detox Tea Slim 50g", "price": 200},
            "p6":  {"title": "Whey Protein Powder 1kg", "price": 1200},
            "p7":  {"title": "Birthday Cake Chocolate 1kg", "price": 500},
            "p8":  {"title": "Lays Chips 100g", "price": 30},
            "p9":  {"title": "Mineral Water 1L", "price": 20},
            "p10": {"title": "Coconut Water 500ml", "price": 50},
            "p11": {"title": "Basmati Rice 5kg", "price": 400},
            "p12": {"title": "Biryani Masala 100g", "price": 60},
            "p13": {"title": "Sunflower Oil 1L", "price": 140},
            "p14": {"title": "Onion 1kg", "price": 30},
            "p15": {"title": "Fresh Fish Rohu 500g", "price": 200},
            "p16": {"title": "Protein Bar Chocolate 60g", "price": 80},
            "p17": {"title": "Cashew Nuts 250g", "price": 250},
            "p18": {"title": "Fresh Spinach 250g", "price": 25},
            "p19": {"title": "Marie Biscuit 200g", "price": 40},
            "p20": {"title": "Wet Wipes 80 sheets", "price": 90},
            "p21": {"title": "Haldirams Namkeen Bhujia 200g", "price": 35},
            "p22": {"title": "Pepsi Cola 2L", "price": 80},
            "p23": {"title": "Ginger Garlic Paste 200g", "price": 35},
            "p24": {"title": "Fresh Tomato 500g", "price": 25},
            "p25": {"title": "Surf Excel Detergent 1kg", "price": 120},
            "p26": {"title": "Dettol Handwash 200ml", "price": 70},
            "p27": {"title": "Ghee 500ml Clarified Butter", "price": 280},
            "p28": {"title": "Fresh Curd 400g", "price": 45},
            "p29": {"title": "Green Tea Bags 50 pack", "price": 150},
            "p30": {"title": "Banana Fresh 1 dozen", "price": 60},
            "p31": {"title": "Birthday Candles Pack of 10", "price": 30},
            "p32": {"title": "Disposable Plates Paper 10pc", "price": 45},
            "p33": {"title": "Balloons Pack 20", "price": 60},
            "p34": {"title": "Kesar Saffron 1g Pure", "price": 250},
        }

    run_benchmark(all_products)
    print(f"\n{'='*72}")
    print("BENCHMARK COMPLETE")
