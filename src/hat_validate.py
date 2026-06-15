"""
HAT Validation Script - Tests all fixes without requiring the server to run.
Run from: d:\LifeGraph-Integration\backend\src
Usage: d:\LifeGraph-Integration\backend\venv\Scripts\python.exe hat_validate.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 70)
print("HUMAN ACCEPTANCE TEST — CODE VALIDATION")
print("=" * 70)

# ── PRIORITY 1: Capability Correctness Tests ──────────────────────────────────
print("\n[PRIORITY 1] Capability Correctness Tests")
print("-" * 50)

from intelligence.human_intelligence.product_knowledge import infer_product_knowledge

# Test cases: (product_title, should_have_cake_tag, should_have_chicken_tag)
cake_tests = [
    ("Birthday Cake 1kg",                   True,   "Must have cake tag"),
    ("Chocolate Cake Mix 500g",             False,  "Mix - must NOT have cake tag"),
    ("Cake Colour Red 20g",                 False,  "Food colouring - must NOT have cake tag"),
    ("Wilton Cake Essence Vanilla 30ml",    False,  "Essence - must NOT have cake tag"),
    ("Cocoa Powder for Baking 500g",        False,  "Cocoa powder - must NOT have cake tag"),
    ("Cake Decoration Set",                 False,  "Decoration - must NOT have cake tag"),
    ("Chocolate Frosting Icing 200g",       False,  "Icing - must NOT have cake tag"),
]

all_pass = True
for title, expect_cake, desc in cake_tests:
    k = infer_product_knowledge("test", title)
    has_cake = "cake" in k["human_categories"] or "birthday_cake" in k["human_categories"]
    passed = has_cake == expect_cake
    status = "✅" if passed else "❌"
    if not passed:
        all_pass = False
    print(f"  {status} {desc}: '{title}' → cake={has_cake} (expected={expect_cake})")

chicken_tests = [
    ("Fresh Chicken Curry Cut 500g",        True,   "Real chicken - MUST have chicken tag"),
    ("Boneless Chicken Breast 500g",        True,   "Boneless chicken - MUST have chicken tag"),
    ("Chicken Noodles Instant Cup",         False,  "Noodles - must NOT have chicken tag"),
    ("Chicken Flavour Ramen 80g",           False,  "Flavour ramen - must NOT have chicken tag"),
    ("Chicken Masala Powder 50g",           False,  "Masala powder - must NOT have chicken tag"),
    ("Chicken Seasoning Mix 30g",           False,  "Seasoning - must NOT have chicken tag"),
    ("Chicken Soup Powder 100g",            False,  "Soup powder - must NOT have chicken tag"),
    ("Chicken Stock Cube",                  False,  "Stock - must NOT have chicken tag"),
]

for title, expect_chicken, desc in chicken_tests:
    k = infer_product_knowledge("test", title)
    has_chicken = "chicken" in k["human_categories"]
    passed = has_chicken == expect_chicken
    status = "✅" if passed else "❌"
    if not passed:
        all_pass = False
    print(f"  {status} {desc}: '{title}' → chicken={has_chicken} (expected={expect_chicken})")

print(f"\n  Cake/Chicken Capability Tests: {'ALL PASS' if all_pass else 'SOME FAILED'}")

# ── PRIORITY 1: party_beverage ────────────────────────────────────────────────
print("\n[PRIORITY 1] party_beverage Capability Tests")
print("-" * 50)

from intelligence.human_intelligence.human_relevance import evaluate_human_preference, CAPABILITY_ALLOWED_TRAITS

bev_tests = [
    ("Pepsi Cola 500ml",              True,   "Soft drink - MUST satisfy party_beverage"),
    ("Frooti Mango Juice 200ml",      True,   "Juice - MUST satisfy party_beverage"),
    ("Coconut Water 200ml",           True,   "Coconut water - MUST satisfy party_beverage"),
    ("Cocoa Powder 500g",             False,  "Cocoa powder - must NOT satisfy party_beverage"),
    ("Coffee Powder 200g",            False,  "Coffee powder - must NOT satisfy party_beverage"),
    ("Tata Tea Gold 500g",            False,  "Tea powder - must NOT satisfy party_beverage"),
    ("Beverage Concentrate Syrup",    False,  "Concentrate - must NOT satisfy party_beverage"),
]

bev_pass = True
for title, expect_match, desc in bev_tests:
    k = infer_product_knowledge("test", title)
    pref = evaluate_human_preference("birthday_party", "party_beverage", k, ["adults"])
    score = pref["preference_score"]
    matches = score > 0
    passed = matches == expect_match
    status = "✅" if passed else "❌"
    if not passed:
        bev_pass = False
    print(f"  {status} {desc}: '{title}' → score={score} match={matches} (expected={expect_match})")

print(f"\n  party_beverage Tests: {'ALL PASS' if bev_pass else 'SOME FAILED'}")

# ── PRIORITY 3: Sanity Validator Hard Rules ───────────────────────────────────
print("\n[PRIORITY 3] Sanity Validator Hard Rules")
print("-" * 50)

from intelligence.human_intelligence.sanity_validator import validate_cart_sanity

# Birthday party with cake missing
mock_resolved_no_cake = {
    "party_snack": {"primary_candidate": {"title": "Chips"}},
    "party_beverage": {"primary_candidate": {"title": "Pepsi"}},
}
ok, reason = validate_cart_sanity("birthday_party", mock_resolved_no_cake)
status = "✅" if not ok else "❌"
print(f"  {status} Birthday party without cake → FAIL: {reason}")

# Birthday party with cake present
mock_resolved_with_cake = {
    "cake": {"primary_candidate": {"title": "Birthday Cake"}},
    "party_snack": {"primary_candidate": {"title": "Chips"}},
    "party_beverage": {"primary_candidate": {"title": "Pepsi"}},
}
ok, reason = validate_cart_sanity("birthday_party", mock_resolved_with_cake)
status = "✅" if ok else "❌"
print(f"  {status} Birthday party with all required → PASS: {reason}")

# Chicken biryani without chicken
mock_biryani_no_chicken = {
    "basmati_rice": {"primary_candidate": {"title": "Basmati Rice"}},
    "biryani_masala": {"primary_candidate": {"title": "Biryani Masala"}},
}
ok, reason = validate_cart_sanity("chicken_biryani", mock_biryani_no_chicken)
status = "✅" if not ok else "❌"
print(f"  {status} Chicken biryani without chicken → FAIL: {reason}")

# ── PRIORITY 5: Memory Layer ──────────────────────────────────────────────────
print("\n[PRIORITY 5] Memory Layer Tests")
print("-" * 50)

from intelligence.human_intelligence.memory_layer_v2 import (
    retrieve_successful_plan, store_mission_plan, get_recent_access_log, clear_memory
)

# Clear memory first
clear_memory()

# Run 1: Should be MISS
plan1 = retrieve_successful_plan("birthday_party", "adults")
log1 = get_recent_access_log(1)
event1 = log1[-1]["event"] if log1 else "?"
print(f"  Run 1: Memory {event1} → {'✅ MISS (correct)' if event1 == 'MISS' else '❌ Expected MISS'}")

# Store a plan
store_mission_plan("birthday_party", "adults", "SUCCESS", {
    "products": ["Cake", "Chips", "Pepsi"],
    "final_status": "SUCCESS"
})

# Run 2: Should be HIT
plan2 = retrieve_successful_plan("birthday_party", "adults")
log2 = get_recent_access_log(1)
event2 = log2[-1]["event"] if log2 else "?"
print(f"  Run 2: Memory {event2} → {'✅ HIT (correct)' if event2 == 'HIT' else '❌ Expected HIT'}")

if plan2:
    print(f"  ✅ Retrieved plan products: {plan2.get('products', [])}")

print("\n" + "=" * 70)
print("CODE VALIDATION COMPLETE")
print("=" * 70)
