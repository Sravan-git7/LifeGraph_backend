"""
Debug: trace exactly which tags each product gets and why specific
capabilities are resolving to wrong products.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from intelligence.human_intelligence.product_knowledge import infer_product_knowledge
from intelligence.human_intelligence.human_relevance import evaluate_human_preference, CAPABILITY_ALLOWED_TRAITS

# Products we saw in the bad results
SUSPECT_PRODUCTS = [
    "Harveys Flavouring Essence | Biryani, Kewra, Saffron, Cardamom | Pack 3 x 5ml",
    "BubbleNut Wash Laundry Detergent Liquid ( 5 Litres ) - Natural, Organic, Bio-enzyme",
    "Aashirvaad Nature's Superfoods Gluten Free Flour, 500g Pack, Super Nuts & Seeds Flour",
    "Sorich Organics Dark Cocoa Powder 400gm | Dark Cocoa Powder for Cake, Baking",
    "Toblerone Swiss Dark Tiny Chocolate, 272 gm (34 Pieces)",
]

# Capabilities to check
CAKE_CAPS    = ["cake", "party_snack", "party_beverage"]
TRAIN_CAPS   = ["hydration", "portable_snack", "ready_to_eat_food", "biscuit", "wet_wipes", "sanitizer"]

print("=" * 70)
print("PRODUCT TAG TRACE")
print("=" * 70)

for title in SUSPECT_PRODUCTS:
    know = infer_product_knowledge("debug_pid", title)
    print(f"\nProduct : {title[:70]}")
    print(f"  Categories : {know['human_categories']}")
    print(f"  Traits     : {know['traits']}")
    all_tags = set(know["human_categories"]) | set(know["traits"])
    print(f"  ALL TAGS   : {sorted(all_tags)}")
    
    print("  Birthday capability scores:")
    for cap in CAKE_CAPS:
        score_r = evaluate_human_preference("birthday_party", cap, know, ["children"])
        allowed = CAPABILITY_ALLOWED_TRAITS.get(cap, [])
        matched = [t for t in allowed if t in all_tags]
        print(f"    {cap}: score={score_r['preference_score']}  matched_tags={matched}  reason={score_r['preference_reason'][:60]}")
    
    print("  Train capability scores:")
    for cap in TRAIN_CAPS:
        score_r = evaluate_human_preference("train_journey_essentials", cap, know, ["adults"])
        allowed = CAPABILITY_ALLOWED_TRAITS.get(cap, [])
        matched = [t for t in allowed if t in all_tags]
        print(f"    {cap}: score={score_r['preference_score']}  matched_tags={matched}  reason={score_r['preference_reason'][:60]}")

# Now run actual resolver for birthday cake cap and print top 5
print("\n" + "="*70)
print("LIVE RESOLVER — birthday_party 'cake' capability top candidates")
print("="*70)

from engines.domains.cart_generation.service import CartGenerationService
from foundation.graph.repository import GraphRepository
from engines.domains.category_guard import display_title_resolution, check_mismatch
from intelligence.human_intelligence.capability_resolver import resolve_capability

repo = GraphRepository()
response = repo.table.scan()
items = response.get('Items', [])
while 'LastEvaluatedKey' in response:
    response = repo.table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
    items.extend(response.get('Items', []))

all_products = {}
for item in items:
    pk = item.get('PK', '')
    sk = item.get('SK', '')
    if pk.startswith('PRODUCT#') and sk == 'METADATA':
        pid = pk.split('#')[1]
        resolved_title = display_title_resolution(pid, item)
        if resolved_title:
            prod_info = dict(item)
            prod_info['title'] = resolved_title
            mismatch, _ = check_mismatch("birthday_party", prod_info)
            if not mismatch:
                all_products[pid] = prod_info

print(f"Total products available to birthday_party planner: {len(all_products)}")

# Manually score top 10 for cake
from intelligence.human_intelligence.human_relevance import evaluate_human_preference
scored = []
for pid, prod in all_products.items():
    title = prod.get("title", "")
    know = infer_product_knowledge(pid, title)
    pref = evaluate_human_preference("birthday_party", "cake", know, ["children"])
    if pref["preference_score"] > 0:
        scored.append((pref["preference_score"], title, pref["preference_reason"], know["human_categories"]))

scored.sort(reverse=True)
print(f"\nProducts scoring > 0 for 'cake' capability: {len(scored)}")
for score, title, reason, cats in scored[:10]:
    print(f"  [{score}] {title[:65]}")
    print(f"       cats: {cats}  reason: {reason[:60]}")
