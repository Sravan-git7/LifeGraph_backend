"""
Serving Capacity Engine

Calculates how many guests one unit of a product can serve.
Supports: g, gm, gram, kg, ml, l, litre, liter, pcs, pieces, piece, pack, packet.
"""

import re
import math
from typing import Optional, Tuple


# ── Package-size patterns (case-insensitive) ──────────────────────────────────
_SIZE_PATTERNS = [
    # weight: 500g / 500gm / 500 gram
    (r'(\d+(?:\.\d+)?)\s*(?:grams?|gm|g)\b', 'g'),
    # weight: 1kg / 1.5 kg / 1 kgs
    (r'(\d+(?:\.\d+)?)\s*(?:kgs?|kilogram?s?)\b', 'kg'),
    # volume: 500ml / 500 ML
    (r'(\d+(?:\.\d+)?)\s*(?:ml|millili?t(?:re|er)s?)\b', 'ml'),
    # volume: 1l / 1.5 litre / 2 liter
    (r'(\d+(?:\.\d+)?)\s*(?:li?tr(?:es?|ers?)|l)\b', 'l'),
    # count: 34 pieces / 10 pcs / 6 piece / pack of 4
    (r'(?:pack\s+of\s+|x\s*)(\d+)\b', 'pcs'),
    (r'(\d+)\s*(?:pieces?|pcs?)\b', 'pcs'),
]


def _parse_package_size(title_lower: str) -> Optional[Tuple[float, str]]:
    """Returns (amount, unit) or None."""
    for pattern, unit in _SIZE_PATTERNS:
        m = re.search(pattern, title_lower)
        if m:
            return float(m.group(1)), unit
    return None


# ── Serving-size lookup per category ──────────────────────────────────────────
# (grams or ml per serving)
_SERVING_SIZES = {
    # Beverages
    "water":              250,   # ml per glass
    "juice":              250,
    "soft_drink":         350,
    "coconut_water":      250,
    "electrolyte_drink":  300,
    "beverage":           250,
    "tea":                150,   # a 75g tea packet makes ~30+ cups → handled differently
    "coffee":             10,    # grams per cup

    # Snacks
    "chips":              50,
    "namkeen":            50,
    "popcorn":            40,
    "biscuit":            30,
    "nuts":               30,
    "protein_bar":        60,    # 1 piece per person
    "snack_bar":          60,
    "candy":              20,
    "cookie":             30,

    # Cakes / Desserts
    "cake":               100,   # grams per slice
    "birthday_cake":      100,
    "pastry":             80,
    "ice_cream":          100,

    # Grains / Cooking
    "rice":               80,    # dry grams per serving
    "basmati_rice":       80,
    "flour":              100,
    "oats":               40,

    # Protein
    "chicken":            200,   # raw grams per portion
    "egg":                60,
    "paneer":             100,

    # Cleaning / Personal care — one unit serves the whole household
    "cleaning_supply":    10000,
    "detergent":          10000,
    "personal_care":      10000,
    "soap":               10000,
}


def _serving_size_grams_for_product(all_tags: set) -> Optional[float]:
    """Returns serving size in grams/ml for the dominant category."""
    for tag, size in _SERVING_SIZES.items():
        if tag in all_tags:
            return float(size)
    return None


def adjust_quantity_for_mission(
    product_class: str,
    title: str,
    all_tags: set,
    base_qty: int,
    required_servings: int,
    mission_id: str
) -> int:
    if not mission_id:
        return base_qty
        
    title_lower = title.lower()
    
    # 1. Multi-serve essentials & staples
    is_multi_serve = product_class in {
        "ghee", "edible_oil", "olive_oil", "mustard_oil", "coconut_oil",
        "biryani_masala", "garam_masala", "meat_masala", "turmeric",
        "cumin", "coriander_spice", "chilli_powder", "spice_mix",
        "ginger_garlic_paste", "saffron_spice", "cooking_paste",
        "black_tea_leaf", "instant_coffee", "chocolate_drink_powder",
        "detergent_powder", "dishwash_liquid", "floor_cleaner",
        "toothpaste_brush", "soap_bar", "shampoo_bottle", "deodorant",
        "hand_sanitizer", "wet_wipes_pack", "chocolate_syrup", "honey",
        "ketchup", "sauce"
    } or any(k in title_lower for k in [
        "peanut butter", "chocolate syrup", "honey", "jam", "spread",
        "essence", "petha", "oil", "ghee", "masala", "powder", "paste",
        "cleaner", "detergent", "handwash", "sanitizer", "toothpaste",
        "shampoo", "sauce", "ketchup"
    ])

    if is_multi_serve:
        if mission_id in ["chicken_biryani", "family_breakfast", "road_trip", "office_lunch", "train_journey_essentials"]:
            return 1
        if mission_id == "monthly_grocery_refill":
            if "oil" in title_lower or "ghee" in title_lower:
                return 2 if ("1l" in title_lower or "1 kg" in title_lower) else 1
            return 1
        if mission_id in ["house_party", "birthday_party"]:
            if "syrup" in title_lower or "sauce" in title_lower:
                return 1
            if product_class in ["party_balloon", "party_candle", "disposable_plate_cup"]:
                return base_qty
            return 1
            
    # 2. Rice / Flour / Oats / Cereal
    is_bulk_staple = product_class in {
        "basmati_rice", "white_rice", "atta_flour", "maida_flour", "oats", "quinoa", "millet_grain", "granola_cereal", "muesli_cereal"
    } or any(k in title_lower for k in ["rice", "atta", "flour", "oats", "granola", "muesli", "cereal"])
    if is_bulk_staple:
        if mission_id in ["chicken_biryani", "family_breakfast", "office_lunch"]:
            return 1
        if mission_id == "monthly_grocery_refill":
            if "5kg" in title_lower or "5 kg" in title_lower or "10kg" in title_lower:
                return 1
            return 2
            
    # 3. Bread Loaf
    if "bread" in title_lower or product_class == "bread_loaf":
        if required_servings <= 6:
            return 1
        return math.ceil(required_servings / 10)

    # 4. Dates / Sweets / Dry fruits
    if product_class in ["dry_fruits_mix", "cashew_nuts", "almond_nuts", "walnut_nuts", "pistachio_nuts", "indian_sweet_mithai"] or any(k in title_lower for k in ["dry fruits", "cashew", "almond", "walnut", "petha", "dates", "laddoo"]):
        if mission_id in ["chicken_biryani", "road_trip", "office_lunch", "family_breakfast", "weight_loss_journey", "healthy_lifestyle_start"]:
            return 1
        if mission_id in ["house_party", "birthday_party"]:
            return 2 if required_servings >= 15 else 1

    return base_qty


def calculate_quantity(product_id: str, title: str, knowledge: dict, required_servings: int, mission_id: str = "") -> int:
    if required_servings <= 0:
        required_servings = 1

    title_lower  = title.lower()
    all_tags     = set(knowledge.get("human_categories", [])) | set(knowledge.get("traits", []))
    product_class = knowledge.get("product_class", "")

    # ── 1. Parse package size from title ──────────────────────────────
    parsed = _parse_package_size(title_lower)

    # ── 2. Get per-serving requirement ────────────────────────────────
    serving_g = _serving_size_grams_for_product(all_tags)

    base_qty = required_servings

    if parsed and serving_g:
        amount, unit = parsed

        # Normalize everything to grams/ml
        if unit == "kg":
            package_g = amount * 1000
        elif unit == "l":
            package_g = amount * 1000
        elif unit == "g" or unit == "ml":
            package_g = amount
        elif unit == "pcs":
            pieces_per_serving = 1
            base_qty = math.ceil(required_servings * pieces_per_serving / amount)
            return adjust_quantity_for_mission(product_class, title, all_tags, max(1, base_qty), required_servings, mission_id)
        else:
            package_g = amount

        capacity = package_g / serving_g
        base_qty = math.ceil(required_servings / max(1.0, capacity))
        return adjust_quantity_for_mission(product_class, title, all_tags, max(1, base_qty), required_servings, mission_id)

    # ── 3. Count-based heuristics (no size found in title) ────────────
    if "cleaning_supply" in all_tags or "detergent" in all_tags or "personal_care" in all_tags:
        base_qty = 1        # One unit per household regardless of guest count
    elif "cake" in all_tags or "birthday_cake" in all_tags:
        slices_per_cake = 10
        base_qty = math.ceil(required_servings / slices_per_cake)
    elif "chips" in all_tags or "namkeen" in all_tags or "savory_snack" in all_tags:
        capacity = 3
        base_qty = math.ceil(required_servings / capacity)
    elif "beverage" in all_tags or "soft_drink" in all_tags or "juice" in all_tags:
        base_qty = math.ceil(required_servings / 4)
    elif "nuts" in all_tags or "seeds" in all_tags:
        base_qty = math.ceil(required_servings / 6)
    elif "biscuit" in all_tags or "cookie" in all_tags:
        base_qty = math.ceil(required_servings / 3)

    return adjust_quantity_for_mission(product_class, title, all_tags, max(1, base_qty), required_servings, mission_id)
