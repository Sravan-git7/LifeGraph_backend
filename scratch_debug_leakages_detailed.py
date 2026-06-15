import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from scratch_benchmark import load_catalog
from intelligence.human_intelligence.product_knowledge import infer_product_knowledge
from intelligence.human_intelligence.contradiction_engine import detect_contradiction
from intelligence.human_intelligence.human_relevance import evaluate_human_preference, CAPABILITY_CLASSES

products = load_catalog()
print(f"Loaded {len(products)} products.")

targets = ["honey", "cornflake", "chocolate syrup", "fish"]
for target in targets:
    print(f"\n==================== SEARCH FOR: {target} ====================\n")
    for pid, p in products.items():
        title = p["title"]
        if target in title.lower():
            know = infer_product_knowledge(pid, title)
            print(f"ID: {pid}")
            print(f"Title: {title}")
            print(f"Class: {know.get('product_class')}")
            print(f"Categories: {know.get('human_categories')}")
            print(f"Traits: {know.get('traits')}")
            print(f"Healthiness: {know.get('healthiness')}")
            
            # Check scores for all missions and capabilities
            for mission in ["weight_loss_journey", "family_breakfast", "monthly_grocery_refill", "train_journey_essentials", "healthy_lifestyle_start"]:
                for cap in CAPABILITY_CLASSES.keys():
                    is_con, reason = detect_contradiction(mission, cap, know)
                    if is_con:
                        # Print contradiction reason
                        pass
                    else:
                        pref = evaluate_human_preference(mission, cap, know, ["adults", "family"], p["price"])
                        if pref["preference_score"] > 0:
                            print(f"  [{mission}] -> cap [{cap}] Score: {pref['preference_score']} ({pref['preference_reason']})")
            print("-" * 50)
