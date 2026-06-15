import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from scratch_benchmark import load_catalog
from intelligence.human_intelligence.product_knowledge import infer_product_knowledge
from intelligence.human_intelligence.contradiction_engine import detect_contradiction
from intelligence.human_intelligence.human_relevance import evaluate_human_preference

products = load_catalog()

targets = [
    "sprinkles",
    "istrong",
    "garlic powder",
    "onion powder",
    "tomato",
    "chicken",
    "magic cubes",
    "lemon pepper",
    "peanut butter",
    "fittify",
    "muesli",
    "chana",
    "lychee juice",
    "paan",
    "makhana",
    "fennel seeds",
    "khubkala",
    "poppy seeds",
]

print("=== INFERRING KNOWLEDGE FOR TARGETS ===")
for pid, info in products.items():
    title = info["title"]
    title_lower = title.lower()
    for t in targets:
        if t in title_lower:
            know = infer_product_knowledge(pid, title)
            print(f"\nProduct: {title} (ID: {pid})")
            print(f"  Class: {know.get('product_class')}")
            print(f"  Categories: {know.get('human_categories')}")
            print(f"  Traits: {know.get('traits')}")
            print(f"  Healthiness: {know.get('healthiness')}")
            
            # Check contradiction for a couple of key missions
            for mission in ["birthday_party", "weight_loss_journey", "train_journey_essentials", "chicken_biryani", "office_lunch", "family_breakfast"]:
                for cap in ["cake", "dessert", "party_snack", "party_beverage", "protein_source", "fiber_source", "chicken", "basmati_rice", "biryani_masala", "onion", "tomato", "ginger_garlic_paste", "fresh_produce"]:
                    is_con, reason = detect_contradiction(mission, cap, know)
                    if not is_con:
                        # check preference score
                        pref = evaluate_human_preference(mission, cap, know, ["adults", "family"], info["price"])
                        if pref["preference_score"] > 0:
                            print(f"    Can satisfy [{cap}] in [{mission}] with score {pref['preference_score']} (Reason: {pref['preference_reason']})")
            break
