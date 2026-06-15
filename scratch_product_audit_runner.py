import os
import sys
import json
import io

# Add src to path
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from src.foundation.graph.repository import GraphRepository
from src.foundation.shared.models.product_model import ProductModel
from src.engines.domains.category_guard import display_title_resolution, check_mismatch
from src.intelligence.human_intelligence.product_knowledge import infer_product_knowledge
from src.intelligence.human_intelligence.human_relevance import evaluate_human_preference
from src.intelligence.human_intelligence.contradiction_engine import detect_contradiction
from src.intelligence.human_intelligence.goal_engine import get_mission_goals

MISSIONS = [
    "weight_loss_journey",
    "healthy_lifestyle_start",
    "monthly_grocery_refill",
    "weekly_grocery_shopping",
    "birthday_party",
    "train_journey_essentials",
    "family_breakfast",
    "office_lunch",
    "road_trip",
    "chicken_biryani"
]

def load_products():
    print("Loading catalog from DynamoDB...")
    repo = GraphRepository()
    response = repo.table.scan()
    items = response.get('Items', [])
    while 'LastEvaluatedKey' in response:
        response = repo.table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
        items.extend(response.get('Items', []))
    
    products = {}
    for item in items:
        pk = item.get('PK', '')
        sk = item.get('SK', '')
        if pk.startswith('PRODUCT#') and sk == 'METADATA':
            pid = pk.split('#')[1]
            title = display_title_resolution(pid, item) or pid
            products[pid] = {
                "id": pid,
                "title": title,
                "category": item.get("category", ""),
                "subcategory": item.get("subcategory", ""),
                "price": float(item.get("price", 0.0)),
                "raw_item": item
            }
    print(f"Loaded {len(products)} products.")
    return products

def run_audit():
    products = load_products()
    report = []
    
    for mission_id in MISSIONS:
        mission_goals = get_mission_goals(mission_id)
        caps = mission_goals.get("capabilities", {})
        all_caps = caps.get("critical", []) + caps.get("important", []) + caps.get("optional", [])
        # Deduplicate
        all_caps = list(dict.fromkeys(all_caps))
        
        mission_entry = {
            "mission": mission_id,
            "capabilities": []
        }
        
        for cap in all_caps:
            # Score all products
            scored_candidates = []
            contradicted_candidates = []
            
            # Temporarily redirect stdout to suppress trace prints
            old_stdout = sys.stdout
            sys.stdout = io.StringIO()
            
            try:
                for pid, prod in products.items():
                    knowledge = infer_product_knowledge(pid, prod["title"])
                    
                    # Contradiction check
                    is_contra, contra_reason = detect_contradiction(mission_id, cap, knowledge)
                    if is_contra:
                        contradicted_candidates.append({
                            "product_id": pid,
                            "title": prod["title"],
                            "reason": contra_reason
                        })
                        continue
                    
                    # Human preference scoring
                    pref = evaluate_human_preference(mission_id, cap, knowledge, ["adults"], prod["price"], "standard")
                    score = pref["preference_score"]
                    if score > 0:
                        scored_candidates.append({
                            "product_id": pid,
                            "title": prod["title"],
                            "score": score,
                            "reason": pref["preference_reason"]
                        })
            finally:
                # Restore stdout
                sys.stdout = old_stdout
            
            # Sort candidates by score descending, then title alphabetically
            scored_candidates.sort(key=lambda x: (-x["score"], x["title"]))
            
            winner = scored_candidates[0] if scored_candidates else None
            
            mission_entry["capabilities"].append({
                "capability": cap,
                "winner": winner,
                "top_10": scored_candidates[:10],
                "contradictions_count": len(contradicted_candidates),
                "sample_contradiction": contradicted_candidates[0] if contradicted_candidates else None
            })
            
        report.append(mission_entry)
        
    # Print the report in structured format
    print("\n" + "="*80)
    print("CAPABILITY AUDIT REPORT")
    print("="*80)
    
    bad_selections = []
    
    for entry in report:
        print(f"\nMISSION: {entry['mission']}")
        for cap_info in entry["capabilities"]:
            cap = cap_info["capability"]
            winner = cap_info["winner"]
            print(f"  Capability: {cap}")
            if winner:
                print(f"    Winner: {winner['title']} (Score: {winner['score']})")
                print(f"    Top candidates:")
                for idx, cand in enumerate(cap_info["top_10"]):
                    print(f"      {idx+1}. {cand['title']} (Score: {cand['score']})")
                
                # Check for bad selection indicators
                w_title = winner["title"].lower()
                # Categories/Context issues:
                is_bad = False
                bad_reason = ""
                
                if entry['mission'] == "weight_loss_journey" or entry['mission'] == "healthy_lifestyle_start":
                    if any(x in w_title for x in ["chocolate syrup", "sugar conscious", "bikis", "marie", "chips", "kola", "soft drink"]):
                        # Exception: "sugar conscious" is okay unless it is chocolate/unhealthy
                        if "chocolate" in w_title or "chips" in w_title:
                            is_bad = True
                            bad_reason = "Unhealthy item selected for weight loss/health"
                if entry['mission'] == "train_journey_essentials":
                    if any(x in w_title for x in ["rohu", "raw", "fish", "meat", "flour", "atta", "camphor"]):
                        is_bad = True
                        bad_reason = "Non-portable/raw/cooking-required/flammable item for travel"
                if entry['mission'] in ["birthday_party", "house_party"]:
                    if any(x in w_title for x in ["detox", "supplement", "marie", "bikis"]):
                        is_bad = True
                        bad_reason = "Detox tea or baby biscuit selected for party"
                
                if is_bad:
                    bad_selections.append({
                        "mission": entry['mission'],
                        "capability": cap,
                        "winner": winner['title'],
                        "reason": bad_reason
                    })
            else:
                print("    Winner: NONE")
                
    print("\n" + "="*80)
    print("BAD SELECTIONS IDENTIFIED")
    print("="*80)
    if bad_selections:
        for bs in bad_selections:
            print(f"Mission: {bs['mission']} | Capability: {bs['capability']} | Winner: {bs['winner']} | Issue: {bs['reason']}")
    else:
        print("None detected with simple heuristic checks.")
        
    # Write full JSON details for analysis
    with open("capability_audit_results.json", "w") as f:
        json.dump(report, f, indent=2)
    print("\nSaved full audit results to capability_audit_results.json")

if __name__ == "__main__":
    run_audit()
