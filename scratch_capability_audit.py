"""
Capability Resolution Audit
Traces exactly which products win each capability for each benchmark mission.
Run from: backend/ with venv active.
"""
import os, sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import boto3
from boto3.dynamodb.conditions import Key

from src.intelligence.human_intelligence.product_knowledge import infer_product_knowledge
from src.intelligence.human_intelligence.human_relevance import evaluate_human_preference, CAPABILITY_ALLOWED_TRAITS
from src.intelligence.human_intelligence.contradiction_engine import detect_contradiction
from src.intelligence.human_intelligence.goal_engine import get_mission_goals

TABLE_NAME = os.environ.get("DYNAMODB_TABLE_NAME", "LifeGraph")

def load_catalog():
    """Load all PRODUCT#*#METADATA records from DynamoDB."""
    ddb = boto3.resource("dynamodb", region_name="ap-south-1")
    table = ddb.Table(TABLE_NAME)
    products = {}
    resp = table.scan()
    items = resp.get("Items", [])
    while "LastEvaluatedKey" in resp:
        resp = table.scan(ExclusiveStartKey=resp["LastEvaluatedKey"])
        items.extend(resp.get("Items", []))
    for item in items:
        pk = item.get("PK", "")
        sk = item.get("SK", "")
        if pk.startswith("PRODUCT#") and sk == "METADATA":
            pid = pk.split("#")[1]
            title = (item.get("display_title") or item.get("title") or "").strip()
            if title:
                products[pid] = {"title": title, "price": item.get("price", 0)}
    return products

def audit_mission(mission_id: str, all_products: dict, top_n: int = 5):
    mission_goals = get_mission_goals(mission_id)
    caps = mission_goals.get("capabilities", {})
    all_caps = caps.get("critical", []) + caps.get("important", []) + caps.get("optional", [])
    audience = ["adults"]

    print(f"\n{'='*70}")
    print(f"  MISSION: {mission_id.upper()}")
    print(f"{'='*70}")

    for cap in all_caps:
        tier = "CRITICAL" if cap in caps.get("critical", []) else \
               ("IMPORTANT" if cap in caps.get("important", []) else "OPTIONAL")
        
        # Score every product for this capability
        scored = []
        zero_count = 0
        contradiction_count = 0

        for pid, prod in all_products.items():
            title = prod["title"]
            knowledge = infer_product_knowledge(pid, title)
            is_contra, contra_reason = detect_contradiction(mission_id, cap, knowledge)
            if is_contra:
                contradiction_count += 1
                continue
            pref = evaluate_human_preference(mission_id, cap, knowledge, audience)
            score = pref["preference_score"]
            if score == 0:
                zero_count += 1
            else:
                scored.append({
                    "title": title,
                    "score": score,
                    "reason": pref["preference_reason"],
                    "tags": sorted(set(knowledge.get("human_categories", [])) | set(knowledge.get("traits", [])))
                })

        scored.sort(key=lambda x: x["score"], reverse=True)
        
        print(f"\n{cap}")
        print(f"Candidates: {len(scored)}")
        if scored:
            print("Top 10 Candidates:")
            for i, c in enumerate(scored[:10]):
                print(f"  {i+1}. {c['title']} (Score: {c['score']})")

MISSIONS = [
    "weight_loss_journey",
    "healthy_lifestyle_start",
    "birthday_party",
    "monthly_grocery_refill",
    "train_journey_essentials",
    "family_breakfast",
    "road_trip",
    "office_lunch",
    "chicken_biryani",
]

if __name__ == "__main__":
    print("Loading catalog from DynamoDB...")
    try:
        all_products = load_catalog()
        print(f"Loaded {len(all_products)} products.")
    except Exception as e:
        print(f"DynamoDB error: {e}")
        print("Using MOCK catalog instead...")
        all_products = {
            "p1":  {"title": "Chicken Breast 500g", "price": 150},
            "p2":  {"title": "Eggs 12 pack", "price": 80},
            "p3":  {"title": "Paneer 200g", "price": 60},
            "p4":  {"title": "Oats 1kg", "price": 120},
            "p5":  {"title": "Detox Tea 50g", "price": 200},
            "p6":  {"title": "Whey Protein Powder 1kg", "price": 1200},
            "p7":  {"title": "Birthday Cake 1kg", "price": 500},
            "p8":  {"title": "Chips 100g", "price": 30},
            "p9":  {"title": "Mineral Water 1L", "price": 20},
            "p10": {"title": "Coconut Water 500ml", "price": 50},
            "p11": {"title": "Basmati Rice 5kg", "price": 400},
            "p12": {"title": "Biryani Masala 100g", "price": 60},
            "p13": {"title": "Sunflower Oil 1L", "price": 140},
            "p14": {"title": "Onion 1kg", "price": 30},
            "p15": {"title": "Fish Fresh 500g", "price": 200},
            "p16": {"title": "Protein Bar 60g", "price": 80},
            "p17": {"title": "Nuts & Seeds Mix 200g", "price": 150},
            "p18": {"title": "Spinach 250g", "price": 25},
            "p19": {"title": "Biscuit Marie 200g", "price": 40},
            "p20": {"title": "Wet Wipes 80 sheets", "price": 90},
            "p21": {"title": "Namkeen Mix 200g", "price": 35},
            "p22": {"title": "Soft Drink Cola 2L", "price": 80},
            "p23": {"title": "Ginger Garlic Paste 200g", "price": 35},
            "p24": {"title": "Tomato 500g", "price": 25},
            "p25": {"title": "Surf Excel Detergent 1kg", "price": 120},
            "p26": {"title": "Dettol Handwash 200ml", "price": 70},
            "p27": {"title": "Ghee 500ml", "price": 280},
            "p28": {"title": "Curd 400g", "price": 45},
            "p29": {"title": "Green Tea 50 bags", "price": 150},
            "p30": {"title": "Banana 1 dozen", "price": 60},
        }
    
    for mission_id in MISSIONS:
        audit_mission(mission_id, all_products)
    
    print(f"\n{'='*70}")
    print("AUDIT COMPLETE")
