"""
Human Relevance Engine — Strict Capability Matching

Each capability has an ALLOWED set of product traits.
A product MUST match an allowed trait to score > 0.

Scoring tiers:
  - PRIMARY tags (first in list):  base 80
  - SECONDARY tags (rest):         base 60
  - Mission bonuses/penalties applied on top.
"""

from typing import Dict, Any, List

# ── CAPABILITY CLASSES ────────────────────────────────────────────────────────
# Each capability maps to a whitelist of PRODUCT CLASSES.
# If a product has an explicit product_class from the gold dataset,
# and it is in this whitelist, it gets a +20 score bonus (guaranteed selection).
# Products NOT in the whitelist get score 0 for that capability.
CAPABILITY_CLASSES: Dict[str, list] = {
    "protein_source":        ["egg", "paneer", "tofu", "greek_yogurt",
                               "protein_bar", "protein_powder",
                               "raw_chicken", "cooked_chicken",
                               "lentil", "legume", "peanut_nuts",
                               "ready_to_eat_meal"],
    "lean_protein":          ["egg", "paneer", "tofu", "greek_yogurt",
                               "raw_chicken", "cooked_chicken", "lentil"],
    "fiber_source":          ["oats", "chia_seeds", "flax_seeds", "mixed_seeds",
                               "quinoa", "millet_grain", "granola_cereal",
                               "muesli_cereal"],
    "low_calorie_food":      ["oats", "chia_seeds", "quinoa",
                               "granola_cereal", "muesli_cereal"],
    "healthy_snack":         ["cashew_nuts", "almond_nuts", "walnut_nuts",
                               "peanut_nuts", "pistachio_nuts", "makhana_snack",
                               "dry_fruits_mix", "protein_bar", "energy_bar"],
    "healthy_fat":           ["cashew_nuts", "almond_nuts", "walnut_nuts",
                               "peanut_nuts", "pistachio_nuts", "olive_oil",
                               "dry_fruits_mix", "chia_seeds"],
    "nuts_and_seeds":        ["cashew_nuts", "almond_nuts", "walnut_nuts",
                               "peanut_nuts", "pistachio_nuts", "makhana_snack",
                               "dry_fruits_mix", "chia_seeds", "flax_seeds",
                               "mixed_seeds"],
    "hydration":             ["bottled_water", "coconut_water",
                               "electrolyte_drink", "fruit_juice"],
    "party_snack":           ["potato_chips", "multigrain_chips",
                               "popcorn_snack", "namkeen_bhujia"],
    "savory_snack":          ["potato_chips", "multigrain_chips",
                               "popcorn_snack", "namkeen_bhujia"],
    "sweet_snack":           ["chocolate_bar_snack", "indian_sweet_mithai",
                               "candy_lollipop", "cookie_snack"],
    "party_beverage":        ["fruit_juice", "soft_drink_cola",
                               "coconut_water", "electrolyte_drink",
                               "energy_drink"],
    "cake":                  ["birthday_cake_product"],
    "dessert":               ["birthday_cake_product", "pastry_muffin",
                               "ice_cream_tub", "indian_sweet_mithai",
                               "chocolate_bar_snack"],
    "ice_cream":             ["ice_cream_tub"],
    "candle":                ["party_candle"],
    "decoration":            ["party_balloon", "party_candle"],
    "disposable_tableware":  ["disposable_plate_cup"],
    "return_gift":           ["return_gift_toy"],
    "portable_snack":        ["potato_chips", "multigrain_chips",
                               "popcorn_snack", "namkeen_bhujia",
                               "biscuit_plain", "biscuit_cream",
                               "cashew_nuts", "almond_nuts", "makhana_snack",
                               "dry_fruits_mix", "protein_bar", "energy_bar"],
    "ready_to_eat_food":     ["potato_chips", "multigrain_chips",
                               "popcorn_snack", "namkeen_bhujia",
                               "biscuit_plain", "biscuit_cream",
                               "cashew_nuts", "almond_nuts", "makhana_snack",
                               "dry_fruits_mix", "protein_bar", "energy_bar",
                               "instant_noodle"],
    "portable_food":         ["potato_chips", "multigrain_chips",
                               "popcorn_snack", "namkeen_bhujia",
                               "biscuit_plain", "biscuit_cream",
                               "cashew_nuts", "dry_fruits_mix",
                               "protein_bar", "energy_bar"],
    "biscuit":               ["biscuit_plain", "biscuit_cream"],
    "wet_wipes":             ["wet_wipes_pack"],
    "sanitizer":             ["hand_sanitizer"],
    "bulk_staple":           ["basmati_rice", "white_rice", "atta_flour",
                               "maida_flour", "oats", "millet_grain",
                               "lentil", "legume", "semolina"],
    "cooking_oil":           ["edible_oil", "olive_oil",
                               "coconut_oil", "mustard_oil"],
    "grain_or_flour":        ["basmati_rice", "white_rice", "atta_flour",
                               "maida_flour", "millet_grain", "semolina"],
    "cleaning_supply":       ["detergent_powder", "dishwash_liquid", "floor_cleaner"],
    "personal_care_product": ["hand_sanitizer", "soap_bar",
                               "toothpaste_brush", "shampoo_bottle",
                               "deodorant", "wet_wipes_pack"],
    "spice":                 ["biryani_masala", "garam_masala", "meat_masala",
                               "turmeric", "cumin", "coriander_spice",
                               "chilli_powder", "spice_mix"],
    "condiment":             ["ginger_garlic_paste", "cooking_paste"],
    "dairy_or_alternative":  ["plain_curd", "greek_yogurt", "milk",
                               "paneer", "tofu", "cheese"],
    "beverage":              ["green_tea_bag", "black_tea_leaf",
                               "instant_coffee", "fruit_juice",
                               "soft_drink_cola", "bottled_water",
                               "coconut_water", "chocolate_drink_powder"],
    "snack":                 ["potato_chips", "multigrain_chips",
                               "popcorn_snack", "namkeen_bhujia",
                               "biscuit_plain", "biscuit_cream",
                               "cashew_nuts", "almond_nuts", "makhana_snack",
                               "protein_bar", "energy_bar", "cookie_snack"],
    # Biryani ingredients — exact class enforcement
    "chicken":               ["raw_chicken", "cooked_chicken"],
    "basmati_rice":          ["basmati_rice"],
    "biryani_masala":        ["biryani_masala"],
    "ghee":                  ["ghee"],
    "onion":                 ["fresh_onion"],
    "tomato":                ["fresh_tomato"],
    "ginger_garlic_paste":   ["ginger_garlic_paste", "fresh_ginger", "fresh_garlic"],
    "yogurt":                ["greek_yogurt", "plain_curd"],
    "mint":                  ["fresh_mint"],
    "coriander":             ["fresh_coriander", "coriander_spice"],
    "saffron":               ["saffron_spice"],
    "cashew":                ["cashew_nuts"],
    "raisin":                ["dry_fruits_mix"],
    "cooking_ingredient":    ["ginger_garlic_paste", "fresh_onion", "fresh_tomato",
                               "fresh_ginger", "fresh_garlic", "biryani_masala",
                               "garam_masala", "spice_mix", "turmeric",
                               "edible_oil", "ghee"],
    # Healthy lifestyle
    "green_tea":             ["green_tea_bag"],
    "whole_grain":           ["oats", "quinoa", "millet_grain",
                               "granola_cereal", "muesli_cereal"],
    "superfood":             ["chia_seeds", "flax_seeds", "makhana_snack",
                               "quinoa", "mixed_seeds"],
    "probiotic":             ["greek_yogurt", "plain_curd"],
    "multivitamin":          ["multivitamin_tab"],
    "healthy_food":          ["oats", "quinoa", "millet_grain", "cashew_nuts",
                               "almond_nuts", "makhana_snack", "chia_seeds",
                               "granola_cereal", "muesli_cereal"],
    "fresh_produce":         ["fresh_onion", "fresh_tomato", "fresh_ginger",
                               "fresh_coriander", "fresh_mint"],
    "fresh_produce_grocery": ["fresh_onion", "fresh_tomato", "fresh_ginger"],
    "oats":                  ["oats", "granola_cereal", "muesli_cereal"],
    "protein_bar":           ["protein_bar"],
    "nutritious_snack":      ["cashew_nuts", "almond_nuts", "walnut_nuts",
                               "makhana_snack", "dry_fruits_mix", "protein_bar"],
    # Road trip / office
    "portable_meal":         ["protein_bar", "biscuit_plain",
                               "instant_noodle", "energy_bar"],
    "desk_snack":            ["cashew_nuts", "almond_nuts", "makhana_snack",
                               "biscuit_plain", "protein_bar", "energy_bar"],
    "morning_beverage":      ["green_tea_bag", "black_tea_leaf", "instant_coffee"],
    "breakfast_cereal":      ["oats", "granola_cereal", "muesli_cereal"],
    "sandwich_ingredient":   ["bread_loaf", "paneer", "egg", "butter"],
    "fruit_bowl":            ["fruit_juice"],
    "dal_or_legume":         ["lentil", "legume"],
    "mints":                 ["mints"],
}

# ── STRICT CAPABILITY MATCH TABLE ────────────────────────────────────────────
# Format: capability -> [primary_tags..., secondary_tags...]
# Primary tags (tier-1) grant base score 80; secondary grant 60.
# The boundary between primary and secondary is marked by _TIER1_COUNTS below.
CAPABILITY_ALLOWED_TRAITS: Dict[str, List[str]] = {
    # Weight Loss — must be actual food, not tea/detox
    "protein_source":        ["protein_powder", "protein_bar", "egg", "paneer", "tofu",
                               "greek_yogurt", "chicken", "lentil", "legume",
                               "protein", "high_protein"],
    "fiber_source":          ["oats", "chia", "flax_seed", "seeds", "whole_grain",
                               "high_fiber", "quinoa", "millet",
                               "fruit", "vegetable", "spinach", "cereal"],
    "low_calorie_food":      ["vegetable", "fruit", "salad", "spinach", "carrot",
                               "oats", "whole_grain", "low_calorie", "fresh_produce"],
    "lean_protein":          ["egg", "paneer", "tofu", "greek_yogurt", "chicken",
                               "protein", "lentil"],
    "healthy_snack":         ["nuts_specific", "seeds", "protein_bar",
                               "nuts", "snack_bar", "fruit", "oats"],
    "healthy_fat":           ["nuts_specific", "seeds", "olive_oil", "coconut_oil",
                               "nuts", "healthy_fat"],
    "green_tea":             ["green_tea"],
    "oats":                  ["oats"],
    "fresh_produce":         ["fresh_produce", "vegetable", "fruit", "spinach", "carrot"],
    "protein_bar":           ["protein_bar"],
    "meal_replacement":      ["protein_powder", "meal_replacement"],
    "superfood":             ["lotus_seed", "chia", "flax_seed", "quinoa",
                               "superfood", "seeds"],
    "nuts_and_seeds":        ["nuts_specific", "seeds", "nuts"],
    "probiotic":             ["probiotic", "greek_yogurt", "curd"],
    "multivitamin":          ["multivitamin", "supplement"],
    "whole_grain":           ["whole_grain", "oats", "millet", "quinoa"],
    "healthy_food":          ["oats", "fruit", "vegetable", "spinach", "whole_grain",
                               "healthy", "nuts_specific", "seeds", "quinoa",
                               "fresh_produce", "cereal"],

    # Hydration (ONLY actual drinks — not detox, not tea)
    "hydration":             ["water", "coconut_water", "electrolyte_drink",
                               "juice", "hydration"],
    "electrolyte_drink":     ["electrolyte_drink"],

    # Party
    "cake":                  ["birthday_cake", "cake"],               # ONLY cake products
    "dessert":               ["birthday_cake", "cake", "pastry", "ice_cream",
                               "indian_sweet", "dessert"],
    "party_snack":           ["chips", "namkeen", "popcorn", "savory_snack", "biscuit"],
    "party_beverage":        ["soft_drink", "juice", "coconut_water",
                               "electrolyte_drink", "energy_drink", "party_beverage"],
    "savory_snack":          ["chips", "namkeen", "popcorn", "savory_snack"],
    "sweet_snack":           ["chocolate_bar", "candy", "cookie",
                               "indian_sweet", "sweet_snack"],
    "decoration":            ["party_decoration", "balloon", "party_supply"],
    "candle":                ["candle", "party_supply"],
    "disposable_tableware":  ["disposable_tableware", "party_supply"],
    "return_gift":           ["gift", "party_supply"],
    "ice_cream":             ["ice_cream", "dessert"],
    "party_hat":             ["party_supply", "party_decoration"],
    "dip":                   ["condiment", "sauce"],
    "ice":                   ["ice"],
    "finger_food":           ["chips", "namkeen", "savory_snack"],

    # Train Journey (PORTABLE ONLY — cooking items = hard reject)
    "portable_snack":        ["chips", "namkeen", "biscuit", "nuts_specific", "nuts",
                               "snack_bar", "popcorn", "protein_bar", "candy",
                               "portable_food"],
    "ready_to_eat_food":     ["chips", "namkeen", "biscuit", "nuts_specific",
                               "snack_bar", "protein_bar", "instant_noodle",
                               "popcorn", "portable_food", "nuts"],
    "portable_food":         ["chips", "namkeen", "biscuit", "nuts_specific",
                               "snack_bar", "protein_bar", "bread", "portable_food",
                               "nuts"],
    "wet_wipes":             ["wet_wipes", "hygiene"],
    "sanitizer":             ["soap", "personal_care", "hygiene"],
    "disposable_bag":        ["household_item"],
    "mints":                 ["candy", "snack"],
    "gum":                   ["candy", "snack"],
    "biscuit":               ["biscuit", "snack", "ready_to_eat"],

    # Grocery
    "bulk_staple":           ["rice", "flour", "staple", "oats", "grain", "lentil",
                               "legume", "basmati_rice", "poha", "millet"],
    "cooking_oil":           ["cooking_oil", "sunflower_oil", "mustard_oil",
                               "olive_oil", "coconut_oil"],
    "grain_or_flour":        ["rice", "flour", "grain", "basmati_rice",
                               "pasta", "millet", "poha"],
    "cleaning_supply":       ["cleaning_supply", "detergent", "soap"],
    "personal_care_product": ["personal_care", "soap", "shampoo",
                               "dental_care", "hygiene"],
    "spice":                 ["biryani_masala", "garam_masala", "meat_masala",
                               "turmeric", "cumin", "coriander_spice",
                               "spice", "spice_mix"],
    "condiment":             ["ginger_garlic_paste", "paste", "condiment", "sauce"],
    "canned_good":           ["canned"],
    "frozen_food":           ["frozen"],
    "premium_ingredient":    ["saffron", "olive_oil", "ghee", "nuts_specific"],
    "beverage":              ["beverage", "tea", "coffee", "juice", "soft_drink",
                               "water", "coconut_water"],
    "snack":                 ["snack", "chips", "namkeen", "biscuit",
                               "nuts_specific", "nuts", "snack_bar", "savory_snack"],
    "dairy_or_alternative":  ["milk", "curd", "paneer", "greek_yogurt",
                               "cheese", "dairy", "tofu"],
    "bakery_item":           ["bread", "bakery", "biscuit"],
    "cooking_ingredient":    ["ginger_garlic_paste", "cooking_ingredient",
                               "spice", "masala", "cooking_oil", "flour",
                               "onion", "tomato", "ginger", "garlic"],
    "household_essential":   ["cleaning_supply", "personal_care", "household_item"],
    "fresh_produce_grocery": ["fresh_produce", "vegetable", "fruit"],

    # Biryani — each is EXACT; no fish, no substitution
    "chicken":               ["chicken"],           # chicken ONLY; NOT fish/mutton
    "basmati_rice":          ["basmati_rice"],
    "biryani_masala":        ["biryani_masala"],
    "ghee":                  ["ghee"],
    "onion":                 ["onion"],             # actual onion — not 'no onion' products
    "tomato":                ["tomato"],             # actual tomato
    "ginger_garlic_paste":   ["ginger_garlic_paste",   # MUST prefer actual paste
                               "ginger", "garlic"],
    "yogurt":                ["greek_yogurt", "curd"],  # greek_yogurt preferred
    "mint":                  ["mint"],
    "coriander":             ["coriander_herb"],
    "saffron":               ["saffron"],
    "cashew":                ["cashew", "nuts_specific"],   # cashew-specific, not generic nuts
    "raisin":                ["raisin"],
    "kewra_water":           ["condiment"],
    "oil_or_ghee":           ["ghee", "cooking_oil"],

    # Lifestyle
    "nutritious_snack":      ["nuts_specific", "seeds", "protein_bar",
                               "oats", "fruit", "nuts"],
}

# ── TIER-1 (primary) tag count per capability ─────────────────────────────────
# The FIRST N tags in each capability's list are "primary" and score 80 instead of 60.
# N is defined here. If a capability isn't listed here, N defaults to 1.
_TIER1_COUNTS: Dict[str, int] = {
    "protein_source":      6,   # protein_powder through legume
    "fiber_source":        7,   # oats through millet
    "healthy_snack":       3,   # nuts_specific, seeds, protein_bar
    "healthy_fat":         3,   # nuts_specific, seeds, olive_oil
    "nuts_and_seeds":      2,   # nuts_specific, seeds
    "superfood":           4,   # lotus_seed, chia, flax_seed, quinoa
    "cashew":              1,   # cashew only; nuts_specific secondary
    "ginger_garlic_paste": 1,   # ginger_garlic_paste is primary
    "yogurt":              1,   # greek_yogurt is primary
    "chicken":             1,
    "basmati_rice":        1,
    "biryani_masala":      1,
    "saffron":             1,
    "spice":               6,   # specific masalas preferred over generic spice
    "condiment":           1,   # ginger_garlic_paste first
    "party_beverage":      3,   # soft_drink, juice, coconut_water are primary
    "dessert":             2,   # birthday_cake, cake are primary
    "nutritious_snack":    2,   # nuts_specific, seeds
}

# ── MISSION-LEVEL BONUSES ─────────────────────────────────────────────────────
_MISSION_BONUSES: Dict[str, Dict[str, Any]] = {
    "weight_loss_journey": {
        "bonus_traits":   {"high_fiber": 15, "oats": 10, "protein": 10,
                           "high_protein": 15, "low_calorie": 10, "nuts_specific": 10},
        # NOTE: green_tea is exempt — penalise only generic "tea" (not green_tea)
        "penalty_traits": {"sugar": -20, "candy": -20, "chocolate_bar": -20,
                           "detox": -15, "tea": -10},
    },
    "birthday_party": {
        "bonus_traits":   {"party_food": 15, "cake": 20, "birthday_cake": 25},
        "penalty_traits": {"detox": -40, "supplement": -30, "cooking_ingredient": -30,
                           "raw_meat": -40, "requires_cooking": -30, "flammable": -50},
    },
    "train_journey_essentials": {
        "bonus_traits":   {"portable": 20, "ready_to_eat": 15, "nuts_specific": 10},
        "penalty_traits": {"raw_meat": -100, "requires_cooking": -100,
                           "cooking_ingredient": -100, "flammable": -100,
                           "perishable": -30, "heavy": -20},
    },
    "monthly_grocery_refill": {
        "bonus_traits":   {},
        "penalty_traits": {"party_food": -10},
    },
    "chicken_biryani": {
        "bonus_traits":   {"chicken": 20, "basmati_rice": 20, "biryani_masala": 20,
                           "ginger_garlic_paste": 20, "ghee": 10},
        "penalty_traits": {"fish": -100, "seafood": -100, "mutton": -50,
                           "pet_food": -100, "non_food": -100, "detox": -50},
    },
    "house_party": {
        "bonus_traits":   {"party_food": 15},
        "penalty_traits": {"raw_meat": -40, "requires_cooking": -30,
                           "cooking_ingredient": -30, "flammable": -50},
    },
    "healthy_lifestyle_start": {
        "bonus_traits":   {"whole_grain": 10, "fresh_produce": 10,
                           "nuts_specific": 10, "high_fiber": 15},
        "penalty_traits": {"candy": -20, "chocolate_bar": -20, "detox": -10},
    },
}


def evaluate_human_preference(
    mission_id: str,
    capability: str,
    product_knowledge: dict,
    audience: List[str],
    price: float = 0.0,
    planning_mode: str = "standard"
) -> Dict[str, Any]:
    """
    Returns preference_score (0-100) and preference_reason.

    Scoring order:
      1. GOLD product_class check against CAPABILITY_CLASSES → base 90 (guaranteed)
      2. Tag-based match (CAPABILITY_ALLOWED_TRAITS):
         - Primary tier: base 80
         - Secondary tier: base 60
      3. Mission bonuses/penalties applied on top of whichever base score was set.
      4. Affordability adjustments (Budget / Standard / Premium planning modes).
    """

    # ── 0. Common Sense Exclusions ───────────────────────────────────────────
    from intelligence.human_intelligence.human_common_sense import check_common_sense_exclusion
    is_excluded, reason = check_common_sense_exclusion(mission_id, capability, product_knowledge)
    if is_excluded:
        return {"preference_score": 0, "preference_reason": f"EXCLUDED: {reason}"}

    human_categories = set(product_knowledge.get("human_categories", []))
    traits_list      = product_knowledge.get("traits", [])
    traits           = set(traits_list)
    all_tags         = human_categories | traits

    # ── 0. Non-food fast-path ─────────────────────────────────────────────────
    if "non_food" in all_tags:
        return {"preference_score": 0,
                "preference_reason": "Non-food product — excluded from food capabilities"}

    # ── 1. CAPABILITY_CLASSES check (gold product_class) ─────────────────────
    #    If the product was classified by the gold dataset and its class is in
    #    the explicit class whitelist → guaranteed base score 90.
    product_class = product_knowledge.get("product_class", "")
    allowed_classes = CAPABILITY_CLASSES.get(capability, [])

    score = 0
    reasons = []

    if product_class and allowed_classes:
        if product_class in allowed_classes:
            score = 90
            reasons.append(f"[GOLD] class='{product_class}' in CAPABILITY_CLASSES['{capability}']")
        else:
            # Gold product but wrong class → score 0 for this capability
            # (prevents millet upma winning cooking_oil, ghee winning yogurt, etc.)
            return {
                "preference_score": 0,
                "preference_reason": (
                    f"[GOLD] class='{product_class}' not in CAPABILITY_CLASSES['{capability}'] "
                    f"(allowed: {allowed_classes[:4]})"
                )
            }

    # ── 2. Tag-based match (non-gold products or capabilities with no class list) ─
    if score == 0:
        allowed_tags = CAPABILITY_ALLOWED_TRAITS.get(capability, [])
        if not allowed_tags:
            return {"preference_score": 0,
                    "preference_reason": f"No matching rule for capability '{capability}'"}

        tier1_count = _TIER1_COUNTS.get(capability, 1)
        matched_tag  = None
        matched_tier = 2

        for i, tag in enumerate(allowed_tags):
            if tag in all_tags:
                matched_tag  = tag
                matched_tier = 1 if i < tier1_count else 2
                break

        if matched_tag is None:
            return {
                "preference_score": 0,
                "preference_reason": (
                    f"Does not satisfy '{capability}' "
                    f"(allowed tags: {allowed_tags[:5]})"
                )
            }

        score = 80 if matched_tier == 1 else 60
        reasons.append(f"[T{matched_tier}] Matches '{capability}' via '{matched_tag}'")

    # ── 3. Mission bonus/penalty ──────────────────────────────────────────────
    mission_rules = _MISSION_BONUSES.get(mission_id, {})

    # green_tea products are EXEMPT from generic "tea" penalty in weight_loss
    penalty_exemptions = set()
    if "green_tea" in all_tags or product_class == "green_tea_bag":
        penalty_exemptions.add("tea")

    for tag, bonus in mission_rules.get("bonus_traits", {}).items():
        if tag in all_tags or tag == product_class:
            score += bonus
            reasons.append(f"+{bonus} ({tag})")
    for tag, penalty in mission_rules.get("penalty_traits", {}).items():
        if tag in penalty_exemptions:
            continue
        if tag in all_tags or tag == product_class:
            score += penalty
            reasons.append(f"{penalty} ({tag})")

    # ── 4. Audience modifiers ─────────────────────────────────────────────────
    if "children" in audience:
        if "children_snack" in all_tags or "candy" in all_tags:
            score += 10
            reasons.append("Kid-friendly")
        if "requires_cooking" in all_tags or "raw_meat" in all_tags:
            score -= 20
            reasons.append("Not kid-appropriate")

    # ── 5. Affordability / Planning Mode modifications ────────────────────────
    if price > 0.0:
        if planning_mode == "budget":
            if price > 200.0:
                if price > 500.0:
                    penalty = -70
                else:
                    penalty = -int((price - 200.0) * 0.3)
                score += penalty
                reasons.append(f"budget price penalty: {penalty}")
            else:
                score += 5
                reasons.append("budget price reward: +5")
        elif planning_mode == "standard":
            if price > 500.0:
                if price > 1200.0:
                    penalty = -60
                else:
                    penalty = -int((price - 500.0) * 0.1)
                score += penalty
                reasons.append(f"standard price penalty: {penalty}")
        elif planning_mode == "premium":
            title_lower = product_knowledge.get("title", "").lower()
            premium_keywords = ["premium", "organic", "pure", "a2", "free range", "jumbo", "roasted", "imported", "exotic"]
            is_premium = any(k in title_lower for k in premium_keywords) or "premium_ingredient" in all_tags
            if is_premium:
                score += 15
                reasons.append("premium brand reward: +15")
            elif price >= 500.0:
                score += 10
                reasons.append("premium price reward: +10")

    score = max(0, min(100, score))
    return {"preference_score": score, "preference_reason": ", ".join(reasons)}
