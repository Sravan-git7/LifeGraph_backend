import os, sys
sys.path.insert(0, 'src')
os.environ.setdefault('DYNAMODB_TABLE_NAME', 'LifeGraph')

from intelligence.human_intelligence.product_knowledge import infer_product_knowledge
from intelligence.human_intelligence.human_relevance import evaluate_human_preference

tests = [
    ('mCaffeine Green Tea Skin Care Gift Set With Goodness of Coffee', 'morning_beverage', 'office_lunch'),
    ('Coco Mama Coconut Water Tetrapak, 250 ml', 'hydration', 'road_trip'),
    ("Kellogg's Crunchy Granola Chocolate Almonds 450g", 'breakfast_cereal', 'family_breakfast'),
    ("Sundrop Natural Peanut Butter Creamy 924g", 'protein_source', 'weight_loss_journey'),
    ('ITC Master Chef Desi Style Chicken Patty 330g', 'chicken', 'chicken_biryani'),
    ('Slurrp Farm Instant Millet Rava Upma Mix Ghee Masala', 'cooking_oil', 'chicken_biryani'),
    ('Fortune Xpert Pro Sugar Conscious Edible Oil Pouch', 'cooking_oil', 'monthly_grocery_refill'),
    ('Too Yumm Multigrain Chips Dahi Papdi Chaat 54g', 'party_snack', 'birthday_party'),
    ('Raw fish pomfret whole', 'portable_snack', 'train_journey_essentials'),
]

print("=" * 80)
for title, cap, mission in tests:
    k = infer_product_knowledge('t', title)
    r = evaluate_human_preference(mission, cap, k, ['adults'])
    src = k.get('_source', 'INFERRED')
    cls = k.get('product_class', '?')
    score = r['preference_score']
    reason = r['preference_reason'][:70]
    status = "PASS" if (score > 0) == (title not in ['mCaffeine Green Tea Skin Care Gift Set With Goodness of Coffee',
                                                       'Slurrp Farm Instant Millet Rava Upma Mix Ghee Masala',
                                                       'Raw fish pomfret whole']) else "FAIL"
    print(f"[{status}] [{src}/{cls}] score={score}")
    print(f"  title={title[:55]}")
    print(f"  cap={cap} | reason={reason}")
    print()
