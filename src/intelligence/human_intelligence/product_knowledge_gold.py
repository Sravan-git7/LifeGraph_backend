"""
Product Knowledge Gold Dataset
...
"""

import re
from typing import Dict, Any, Optional

# Non-food signals inlined here (subset of product_knowledge._NON_FOOD_TITLE_SIGNALS)
# to avoid circular imports. Keep in sync with product_knowledge.py.
_NON_FOOD_GUARD = {
    "skin care", "skincare", "gift set", "beauty gift",
    "face wash", "face cream", "face mask", "body wash", "body lotion",
    "hair mask", "hair oil", "serum", "sunscreen", "moisturizer", "moisturiser",
    "toner", "exfoliant", "lip balm", "nail polish", "mascara",
    "dog food", "cat food", "pet food", "dog treat", "cat treat",
    "laundry detergent", "laundry liquid", "fabric softener",
    "diaper", "nappy", "toilet paper", "sanitary pad",
    "baking soda", "baking powder",
    "toy", "toys", "soft toy", "plush", "unicorn", "game", "board game", "playset", "doll", "dolls",
    "soft toys", "plush toys", "cleaner", "cleaners", "detergent", "detergents", "dishwasher tablets",
    "cosmetics", "makeup", "camphor", "pooja products", "pooja product", "pooja", "agarbatti", "dhoop", "incense"
}

# ── PRODUCT CLASSES ────────────────────────────────────────────────────────────
# Each product belongs to exactly one primary class.
# CAPABILITY_CLASSES in human_relevance.py maps capability → allowed classes.
PRODUCT_CLASSES = {
    # Proteins
    "raw_chicken", "cooked_chicken", "raw_fish", "raw_mutton",
    "egg", "paneer", "tofu", "greek_yogurt", "plain_curd",
    "protein_powder", "protein_bar",
    "lentil", "legume",
    # Dairy
    "milk", "butter", "ghee", "cheese", "cream",
    # Grains & Staples
    "basmati_rice", "white_rice", "atta_flour", "maida_flour",
    "oats", "quinoa", "millet_grain", "bread_loaf", "pasta",
    "poha", "semolina",
    # Oils
    "edible_oil", "olive_oil", "coconut_oil", "mustard_oil",
    # Spices & Masalas
    "biryani_masala", "garam_masala", "meat_masala", "turmeric",
    "cumin", "coriander_spice", "chilli_powder", "spice_mix",
    # Cooking ingredients
    "fresh_onion", "fresh_tomato", "fresh_ginger", "fresh_garlic",
    "ginger_garlic_paste", "fresh_mint", "fresh_coriander",
    "cooking_paste",
    # Nuts & Seeds
    "cashew_nuts", "almond_nuts", "walnut_nuts", "peanut_nuts",
    "pistachio_nuts", "makhana_snack", "dry_fruits_mix",
    "chia_seeds", "flax_seeds", "mixed_seeds",
    # Snacks
    "potato_chips", "multigrain_chips", "popcorn_snack",
    "namkeen_bhujia", "biscuit_plain", "biscuit_cream",
    "cookie_snack", "energy_bar", "instant_noodle",
    # Beverages
    "bottled_water", "coconut_water", "fruit_juice",
    "soft_drink_cola", "energy_drink",
    "green_tea_bag", "black_tea_leaf", "instant_coffee",
    "electrolyte_drink",
    # Party / Celebration
    "birthday_cake_product", "pastry_muffin",
    "chocolate_bar_snack", "indian_sweet_mithai",
    "candy_lollipop", "ice_cream_tub",
    # Party supplies
    "party_balloon", "party_candle", "disposable_plate_cup",
    "return_gift_toy",
    # Hygiene & personal care
    "hand_sanitizer", "wet_wipes_pack", "soap_bar",
    "toothpaste_brush", "shampoo_bottle", "deodorant",
    # Cleaning
    "detergent_powder", "dishwash_liquid", "floor_cleaner",
    # Supplements
    "multivitamin_tab", "detox_tea",
    # Saffron
    "saffron_spice",
    # Misc
    "granola_cereal", "muesli_cereal",
    "chocolate_drink_powder",
    # New custom classes
    "mints", "herbal_juice", "health_supplement", "ready_to_eat_meal", "papad", "baby_food",
}


# ── GOLD KNOWLEDGE TABLE ───────────────────────────────────────────────────────
# Pattern → knowledge dict
# IMPORTANT: sort by specificity (longer patterns first) before lookup.
# Each entry has:
#   product_class  : one of PRODUCT_CLASSES
#   categories     : list[str]  — human_categories (tags)
#   traits         : list[str]  — additional traits
#   healthiness    : "high" | "medium" | "low"
#   portability    : "high" | "medium" | "low"
#   perishability  : "high" | "medium" | "low"
#   audience_fit   : list[str]

GOLD_KNOWLEDGE: Dict[str, Dict[str, Any]] = {
    "instant popcorn": {
        "product_class": "popcorn_snack",
        "categories": ["popcorn", "savory_snack", "requires_cooking"],
        "traits": ["requires_cooking"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "popcorn seasoning": {
        "product_class": "spice_mix",
        "categories": ["condiment", "cooking_ingredient", "spice"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "popcorn kernel": {
        "product_class": "millet_grain",
        "categories": ["popcorn", "grain", "staple", "requires_cooking"],
        "traits": ["requires_cooking"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "popcorn seeds": {
        "product_class": "millet_grain",
        "categories": ["popcorn", "grain", "staple", "requires_cooking"],
        "traits": ["requires_cooking"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "popcorn maize": {
        "product_class": "millet_grain",
        "categories": ["popcorn", "grain", "staple", "requires_cooking"],
        "traits": ["requires_cooking"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "amla candy": {
        "product_class": "health_supplement",
        "categories": ["supplement", "health_supplement", "candy"],
        "traits": ["health_supplement"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "aloevera fibre juice": {
        "product_class": "herbal_juice",
        "categories": ["beverage", "herbal_juice"],
        "traits": ["health_supplement"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults"],
    },
    "aloevera juice": {
        "product_class": "herbal_juice",
        "categories": ["beverage", "herbal_juice"],
        "traits": ["health_supplement"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults"],
    },
    "delight foods banarasi meetha paan": {
        "product_class": "mints",
        "categories": ["mints", "sweet_snack", "party_food"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "tata sampann yumside delhi style paneer makhani": {
        "product_class": "ready_to_eat_meal",
        "categories": ["ready_to_eat_meal", "curd", "paneer", "dairy", "protein", "ready_to_eat"],
        "traits": ["ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "mtr ready to eat dal makhani": {
        "product_class": "ready_to_eat_meal",
        "categories": ["ready_to_eat_meal", "staple", "lentil", "ready_to_eat"],
        "traits": ["ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "mom - meal of the moment, ready to eat": {
        "product_class": "ready_to_eat_meal",
        "categories": ["ready_to_eat_meal", "rice", "ready_to_eat"],
        "traits": ["ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    # Catalog Specific Overrides
    "itc master chef desi style chicken patty": {
        "product_class": "cooked_chicken",
        "categories": ["chicken", "protein", "ready_to_eat"],
        "traits": ["high_protein", "portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "medium",
        "audience_fit": ["family", "adults"],
    },
    "freshtohome crunchy chicken popcorn": {
        "product_class": "cooked_chicken",
        "categories": ["chicken", "protein", "ready_to_eat", "party_food"],
        "traits": ["high_protein", "portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "medium",
        "audience_fit": ["family", "adults", "children"],
    },
    "maggi magic cubes chicken masala": {
        "product_class": "biryani_masala",
        "categories": ["biryani_masala", "spice_mix", "cooking_ingredient"],
        "traits": ["spice"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "keya combo of garlic powder 55gm, onion powder 50gm": {
        "product_class": "ginger_garlic_paste",
        "categories": ["condiment", "cooking_ingredient", "spice"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "keya onion powder": {
        "product_class": "fresh_onion",
        "categories": ["onion", "cooking_ingredient", "spice"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "tomezza tomato ketchup": {
        "product_class": "fresh_tomato",
        "categories": ["tomato", "condiment", "cooking_ingredient"],
        "traits": [],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "children"],
    },
    "sunfeast yippee! pasta treat": {
        "product_class": "pasta",
        "categories": ["snack", "ready_to_eat", "portable_food"],
        "traits": [],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "children"],
    },
    "tata soulfull masala oats": {
        "product_class": "oats",
        "categories": ["oats", "whole_grain", "breakfast"],
        "traits": ["high_fiber"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "theforresto pure kashmiri saffron": {
        "product_class": "saffron_spice",
        "categories": ["saffron", "spice", "premium_spice", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "house of saffron": {
        "product_class": "saffron_spice",
        "categories": ["saffron", "spice", "premium_spice", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "lion brand saffron": {
        "product_class": "saffron_spice",
        "categories": ["saffron", "spice", "premium_spice", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "spraymintt mouth freshener": {
        "product_class": "candy_lollipop",
        "categories": ["candy", "sweet_snack", "mints"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "children"],
    },
    "ice breaker wintergreen": {
        "product_class": "candy_lollipop",
        "categories": ["candy", "sweet_snack", "mints"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "children"],
    },
    "sft fennel seeds peppermint coated": {
        "product_class": "candy_lollipop",
        "categories": ["candy", "sweet_snack", "mints"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "fresh organic ginger": {
        "product_class": "fresh_ginger",
        "categories": ["ginger", "fresh_produce", "cooking_ingredient"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "chetran's fresh tofu": {
        "product_class": "tofu",
        "categories": ["tofu", "protein", "vegan", "ready_to_eat"],
        "traits": ["high_protein", "perishable"],
        "healthiness": "high", "portability": "medium", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "nestle a+ greek yoghurt": {
        "product_class": "greek_yogurt",
        "categories": ["greek_yogurt", "curd", "dairy", "protein", "probiotic"],
        "traits": ["high_protein", "fresh_food", "perishable"],
        "healthiness": "high", "portability": "medium", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "mamie yova french yogurt": {
        "product_class": "plain_curd",
        "categories": ["curd", "dairy", "probiotic"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "medium", "perishability": "high",
        "audience_fit": ["family", "adults", "children"],
    },
    "prabhat regular home taste cup dahi": {
        "product_class": "plain_curd",
        "categories": ["curd", "dairy", "probiotic"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "nestle a+ nourish dahi": {
        "product_class": "plain_curd",
        "categories": ["curd", "dairy", "probiotic"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "brij gwala desi cow ghee": {
        "product_class": "ghee",
        "categories": ["ghee", "cooking_fat", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "barosi premium cow ghee": {
        "product_class": "ghee",
        "categories": ["ghee", "cooking_fat", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "auric a2 desi cow ghee": {
        "product_class": "ghee",
        "categories": ["ghee", "cooking_fat", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "himalayan natives organic bilona cow ghee": {
        "product_class": "ghee",
        "categories": ["ghee", "cooking_fat", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "wiggles everydawg dry adult dog food": {
        "product_class": "pet_food",
        "categories": ["pet_food", "non_food"],
        "traits": [],
        "healthiness": "low", "portability": "low", "perishability": "low",
        "audience_fit": [],
    },
    # Custom/Override keys for demo-readiness
    "kesar angoori petha": {
        "product_class": "indian_sweet_mithai",
        "categories": ["indian_sweet", "dessert", "sweet_snack", "party_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "agra petha": {
        "product_class": "indian_sweet_mithai",
        "categories": ["indian_sweet", "dessert", "sweet_snack", "party_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "kesar gujia": {
        "product_class": "indian_sweet_mithai",
        "categories": ["indian_sweet", "dessert", "sweet_snack", "party_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "kesar gujiya": {
        "product_class": "indian_sweet_mithai",
        "categories": ["indian_sweet", "dessert", "sweet_snack", "party_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "slim meal-shake": {
        "product_class": "protein_powder",
        "categories": ["protein_powder", "protein", "supplement", "high_protein"],
        "traits": ["high_protein", "portable"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "slim meal-shake": {
        "product_class": "protein_powder",
        "categories": ["protein_powder", "protein", "supplement", "high_protein"],
        "traits": ["high_protein", "portable"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "apple cider vinegar": {
        "product_class": "cooking_paste",
        "categories": ["condiment", "cooking_ingredient"],
        "traits": [],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "afresh": {
        "product_class": "black_tea_leaf",
        "categories": ["beverage", "tea"],
        "traits": ["portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults"],
    },
    "herbalife": {
        "product_class": "protein_powder",
        "categories": ["protein_powder", "protein", "supplement", "high_protein"],
        "traits": ["high_protein", "portable"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "boost": {
        "product_class": "chocolate_drink_powder",
        "categories": ["beverage", "chocolate_drink_powder"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "children"],
    },

    # ── PROTEINS ──────────────────────────────────────────────────────────────
    "chicken breast": {
        "product_class": "raw_chicken",
        "categories": ["chicken", "raw_meat", "protein", "requires_cooking"],
        "traits": ["perishable", "fresh_food", "high_protein"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults", "family"],
    },
    "chicken patty": {
        "product_class": "cooked_chicken",
        "categories": ["chicken", "protein", "ready_to_eat"],
        "traits": ["high_protein", "portable"],
        "healthiness": "medium", "portability": "high", "perishability": "medium",
        "audience_fit": ["adults", "family"],
    },
    "chicken wings": {
        "product_class": "cooked_chicken",
        "categories": ["chicken", "protein", "ready_to_eat", "party_food"],
        "traits": ["high_protein"],
        "healthiness": "medium", "portability": "medium", "perishability": "medium",
        "audience_fit": ["adults", "family"],
    },
    "whole chicken": {
        "product_class": "raw_chicken",
        "categories": ["chicken", "raw_meat", "protein", "requires_cooking"],
        "traits": ["perishable", "fresh_food", "high_protein"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults", "family"],
    },
    "kadaknath chicken": {
        "product_class": "raw_chicken",
        "categories": ["chicken", "raw_meat", "protein", "requires_cooking"],
        "traits": ["perishable", "fresh_food", "high_protein"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults", "family"],
    },
    "fish fillet": {
        "product_class": "raw_fish",
        "categories": ["fish", "seafood", "raw_meat", "protein", "requires_cooking"],
        "traits": ["perishable", "fresh_food"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults", "family"],
    },
    "salmon": {
        "product_class": "raw_fish",
        "categories": ["fish", "seafood", "protein", "requires_cooking"],
        "traits": ["perishable", "high_protein", "healthy_fat"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults"],
    },
    "rohu": {
        "product_class": "raw_fish",
        "categories": ["fish", "seafood", "raw_meat", "protein", "requires_cooking"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults", "family"],
    },
    "greek yogurt": {
        "product_class": "greek_yogurt",
        "categories": ["greek_yogurt", "curd", "dairy", "protein", "probiotic"],
        "traits": ["high_protein", "fresh_food"],
        "healthiness": "high", "portability": "medium", "perishability": "high",
        "audience_fit": ["adults", "family"],
    },
    "greek yoghurt": {
        "product_class": "greek_yogurt",
        "categories": ["greek_yogurt", "curd", "dairy", "protein", "probiotic"],
        "traits": ["high_protein", "fresh_food"],
        "healthiness": "high", "portability": "medium", "perishability": "high",
        "audience_fit": ["adults", "family"],
    },
    "organic egg": {
        "product_class": "egg",
        "categories": ["egg", "protein", "ready_to_eat"],
        "traits": ["high_protein", "perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults", "family", "children"],
    },
    "free range egg": {
        "product_class": "egg",
        "categories": ["egg", "protein", "ready_to_eat"],
        "traits": ["high_protein", "perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults", "family", "children"],
    },
    "henfruit": {
        "product_class": "egg",
        "categories": ["egg", "protein", "ready_to_eat"],
        "traits": ["high_protein", "perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["adults", "family"],
    },
    "fresh tofu": {
        "product_class": "tofu",
        "categories": ["tofu", "protein", "vegan", "ready_to_eat"],
        "traits": ["high_protein"],
        "healthiness": "high", "portability": "medium", "perishability": "medium",
        "audience_fit": ["adults", "family"],
    },
    "soya paneer": {
        "product_class": "tofu",
        "categories": ["tofu", "paneer", "protein", "dairy", "ready_to_eat"],
        "traits": ["high_protein"],
        "healthiness": "high", "portability": "medium", "perishability": "medium",
        "audience_fit": ["adults", "family"],
    },
    "fresh paneer": {
        "product_class": "paneer",
        "categories": ["paneer", "dairy", "protein", "ready_to_eat"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "medium", "perishability": "high",
        "audience_fit": ["adults", "family", "children"],
    },
    "whey protein": {
        "product_class": "protein_powder",
        "categories": ["protein_powder", "protein", "supplement", "high_protein"],
        "traits": ["high_protein", "portable"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "protein bar": {
        "product_class": "protein_bar",
        "categories": ["protein_bar", "protein", "snack", "portable", "ready_to_eat", "portable_food"],
        "traits": ["high_protein", "portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },

    # ── DAIRY ─────────────────────────────────────────────────────────────────
    "fresh curd": {
        "product_class": "plain_curd",
        "categories": ["curd", "dairy", "probiotic"],
        "traits": ["perishable", "fresh_food"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults", "children"],
    },
    "cow ghee": {
        "product_class": "ghee",
        "categories": ["ghee", "cooking_fat", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "desi ghee": {
        "product_class": "ghee",
        "categories": ["ghee", "cooking_fat", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "a2 ghee": {
        "product_class": "ghee",
        "categories": ["ghee", "cooking_fat", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "bilona ghee": {
        "product_class": "ghee",
        "categories": ["ghee", "cooking_fat", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "amul butter": {
        "product_class": "butter",
        "categories": ["butter", "dairy", "cooking_fat"],
        "traits": ["perishable"],
        "healthiness": "medium", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults", "children"],
    },
    "oats milk": {
        "product_class": "milk",
        "categories": ["milk", "dairy", "beverage", "oats", "healthy"],
        "traits": ["high_fiber"],
        "healthiness": "high", "portability": "medium", "perishability": "medium",
        "audience_fit": ["adults", "family"],
    },
    "toned milk": {
        "product_class": "milk",
        "categories": ["milk", "dairy", "beverage"],
        "traits": ["perishable"],
        "healthiness": "medium", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults", "children"],
    },

    # ── GRAINS & STAPLES ──────────────────────────────────────────────────────
    "basmati rice": {
        "product_class": "basmati_rice",
        "categories": ["basmati_rice", "rice", "grain", "staple", "requires_cooking"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "daawat pulav": {
        "product_class": "basmati_rice",
        "categories": ["basmati_rice", "rice", "grain", "staple", "requires_cooking"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "steel cut oats": {
        "product_class": "oats",
        "categories": ["oats", "whole_grain", "high_fiber", "healthy", "breakfast"],
        "traits": ["high_fiber"],
        "healthiness": "high", "portability": "low", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "rolled oats": {
        "product_class": "oats",
        "categories": ["oats", "whole_grain", "high_fiber", "healthy", "breakfast"],
        "traits": ["high_fiber"],
        "healthiness": "high", "portability": "low", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "masala oats": {
        "product_class": "oats",
        "categories": ["oats", "whole_grain", "high_fiber", "healthy", "breakfast",
                       "cooking_ingredient", "spice"],
        "traits": ["high_fiber"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "granola chocolate": {
        "product_class": "granola_cereal",
        "categories": ["granola", "cereal", "whole_grain", "breakfast", "high_fiber"],
        "traits": ["high_fiber", "nuts_specific"],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "wheat flour": {
        "product_class": "atta_flour",
        "categories": ["flour", "grain", "staple", "requires_cooking"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "whole wheat atta": {
        "product_class": "atta_flour",
        "categories": ["flour", "grain", "staple", "requires_cooking"],
        "traits": ["whole_grain"],
        "healthiness": "high", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "brown rice": {
        "product_class": "white_rice",
        "categories": ["rice", "grain", "staple", "requires_cooking"],
        "traits": ["whole_grain", "high_fiber"],
        "healthiness": "high", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "quinoa": {
        "product_class": "quinoa",
        "categories": ["quinoa", "superfood", "whole_grain", "protein", "healthy"],
        "traits": ["high_protein", "high_fiber"],
        "healthiness": "high", "portability": "low", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "muesli": {
        "product_class": "muesli_cereal",
        "categories": ["granola", "cereal", "whole_grain", "breakfast", "high_fiber"],
        "traits": ["high_fiber"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },

    # ── COOKING OILS ──────────────────────────────────────────────────────────
    "sunflower oil": {
        "product_class": "edible_oil",
        "categories": ["sunflower_oil", "cooking_oil", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "fortune oil": {
        "product_class": "edible_oil",
        "categories": ["cooking_oil", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "refined oil": {
        "product_class": "edible_oil",
        "categories": ["cooking_oil", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "mustard oil": {
        "product_class": "mustard_oil",
        "categories": ["mustard_oil", "cooking_oil", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "olive oil": {
        "product_class": "olive_oil",
        "categories": ["olive_oil", "cooking_oil", "healthy_fat", "cooking_ingredient"],
        "traits": ["healthy_fat"],
        "healthiness": "high", "portability": "low", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "coconut oil": {
        "product_class": "coconut_oil",
        "categories": ["coconut_oil", "cooking_oil", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "edible oil": {
        "product_class": "edible_oil",
        "categories": ["cooking_oil", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },

    # ── SPICES & MASALAS ──────────────────────────────────────────────────────
    "biryani masala": {
        "product_class": "biryani_masala",
        "categories": ["biryani_masala", "spice_mix", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "garam masala": {
        "product_class": "garam_masala",
        "categories": ["garam_masala", "spice_mix", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "turmeric powder": {
        "product_class": "turmeric",
        "categories": ["turmeric", "spice", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "coriander powder": {
        "product_class": "coriander_spice",
        "categories": ["coriander_spice", "spice", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "aachi coriander": {
        "product_class": "coriander_spice",
        "categories": ["coriander_herb", "coriander_spice", "spice",
                       "cooking_ingredient", "fresh_produce", "herb"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "red chilli powder": {
        "product_class": "chilli_powder",
        "categories": ["chilli", "spice", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },

    # ── COOKING INGREDIENTS / FRESH ───────────────────────────────────────────
    "fresh onion": {
        "product_class": "fresh_onion",
        "categories": ["onion", "vegetable", "fresh_produce", "cooking_ingredient"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "fresh tomato": {
        "product_class": "fresh_tomato",
        "categories": ["tomato", "vegetable", "fresh_produce", "cooking_ingredient"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "fresh ginger": {
        "product_class": "fresh_ginger",
        "categories": ["ginger", "spice", "fresh_produce", "cooking_ingredient"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "ginger garlic paste": {
        "product_class": "ginger_garlic_paste",
        "categories": ["ginger_garlic_paste", "paste", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "medium",
        "audience_fit": ["family", "adults"],
    },
    "ginger-garlic paste": {
        "product_class": "ginger_garlic_paste",
        "categories": ["ginger_garlic_paste", "paste", "cooking_ingredient"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "medium",
        "audience_fit": ["family", "adults"],
    },
    "fresh mint": {
        "product_class": "fresh_mint",
        "categories": ["mint", "herb", "fresh_produce"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "fresh coriander": {
        "product_class": "fresh_coriander",
        "categories": ["coriander_herb", "herb", "fresh_produce"],
        "traits": ["perishable"],
        "healthiness": "high", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults"],
    },
    "saffron": {
        "product_class": "saffron_spice",
        "categories": ["saffron", "spice", "premium_spice", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "kesar": {
        "product_class": "saffron_spice",
        "categories": ["saffron", "spice", "premium_spice", "cooking_ingredient"],
        "traits": ["premium_ingredient"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },

    # ── NUTS & SEEDS ──────────────────────────────────────────────────────────
    "cashew nuts": {
        "product_class": "cashew_nuts",
        "categories": ["cashew", "nuts_specific", "nuts", "healthy_fat",
                       "healthy_snack", "portable", "ready_to_eat"],
        "traits": ["nuts_specific", "portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family", "children"],
    },
    "almond nuts": {
        "product_class": "almond_nuts",
        "categories": ["almond", "nuts_specific", "nuts", "healthy_fat",
                       "healthy_snack", "portable", "ready_to_eat"],
        "traits": ["nuts_specific", "portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "badam": {
        "product_class": "almond_nuts",
        "categories": ["almond", "nuts_specific", "nuts", "healthy_fat",
                       "healthy_snack", "portable", "ready_to_eat"],
        "traits": ["nuts_specific", "portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "peanut butter": {
        "product_class": "peanut_nuts",
        "categories": ["peanut", "nuts_specific", "nuts", "healthy_fat",
                       "protein", "portable"],
        "traits": ["nuts_specific", "high_protein", "healthy_fat"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "roasted peanut": {
        "product_class": "peanut_nuts",
        "categories": ["peanut", "nuts_specific", "nuts", "healthy_fat",
                       "protein", "portable", "ready_to_eat"],
        "traits": ["nuts_specific", "portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "makhana": {
        "product_class": "makhana_snack",
        "categories": ["lotus_seed", "nuts_specific", "superfood", "healthy_snack",
                       "portable", "ready_to_eat", "high_fiber"],
        "traits": ["nuts_specific", "portable", "high_fiber"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family", "children"],
    },
    "foxnut": {
        "product_class": "makhana_snack",
        "categories": ["lotus_seed", "nuts_specific", "superfood", "healthy_snack",
                       "portable", "ready_to_eat", "high_fiber"],
        "traits": ["nuts_specific", "portable", "high_fiber"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "dry fruits mix": {
        "product_class": "dry_fruits_mix",
        "categories": ["cashew", "almond", "nuts_specific", "nuts", "healthy_fat",
                       "healthy_snack", "portable", "dried_fruit"],
        "traits": ["nuts_specific", "portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "mixed dry fruits": {
        "product_class": "dry_fruits_mix",
        "categories": ["cashew", "almond", "nuts_specific", "nuts", "healthy_fat",
                       "healthy_snack", "portable", "dried_fruit"],
        "traits": ["nuts_specific", "portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "chia seed": {
        "product_class": "chia_seeds",
        "categories": ["chia", "seeds", "superfood", "high_fiber", "healthy_fat"],
        "traits": ["high_fiber", "portable"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },

    # ── SNACKS (PACKAGED) ─────────────────────────────────────────────────────
    "lays chips": {
        "product_class": "potato_chips",
        "categories": ["chips", "savory_snack", "party_food", "ready_to_eat", "portable"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "potato chips": {
        "product_class": "potato_chips",
        "categories": ["chips", "savory_snack", "party_food", "ready_to_eat", "portable"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "multigrain chips": {
        "product_class": "multigrain_chips",
        "categories": ["chips", "savory_snack", "party_food", "ready_to_eat", "portable"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "popcorn": {
        "product_class": "popcorn_snack",
        "categories": ["popcorn", "savory_snack", "party_food", "ready_to_eat", "portable"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "haldiram bhujia": {
        "product_class": "namkeen_bhujia",
        "categories": ["namkeen", "bhujia", "savory_snack", "party_food",
                       "ready_to_eat", "portable"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "haldiram namkeen": {
        "product_class": "namkeen_bhujia",
        "categories": ["namkeen", "savory_snack", "party_food", "ready_to_eat", "portable"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "marie biscuit": {
        "product_class": "biscuit_plain",
        "categories": ["biscuit", "snack", "portable", "ready_to_eat", "bakery"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "britannia biscuit": {
        "product_class": "biscuit_plain",
        "categories": ["biscuit", "snack", "portable", "ready_to_eat", "bakery"],
        "traits": ["portable", "ready_to_eat"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "milk bikis": {
        "product_class": "biscuit_plain",
        "categories": ["milk_bikis", "biscuit", "children_snack", "snack",
                       "portable", "ready_to_eat"],
        "traits": ["portable", "ready_to_eat", "children_snack"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["children", "family"],
    },
    "ragi chips": {
        "product_class": "multigrain_chips",
        "categories": ["chips", "savory_snack", "party_food", "ready_to_eat", "portable"],
        "traits": ["portable", "ready_to_eat", "high_fiber"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "ritebite protein bar": {
        "product_class": "protein_bar",
        "categories": ["protein_bar", "protein", "snack", "portable", "ready_to_eat",
                       "portable_food", "nuts_specific"],
        "traits": ["high_protein", "portable", "nuts_specific"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "yogabar": {
        "product_class": "protein_bar",
        "categories": ["protein_bar", "protein", "snack", "portable", "ready_to_eat",
                       "portable_food"],
        "traits": ["high_protein", "portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "energy bar": {
        "product_class": "energy_bar",
        "categories": ["snack_bar", "snack", "portable", "ready_to_eat", "portable_food"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["adults"],
    },
    "maggi noodle": {
        "product_class": "instant_noodle",
        "categories": ["instant_noodle", "ready_to_eat", "snack", "portable_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "instant noodle": {
        "product_class": "instant_noodle",
        "categories": ["instant_noodle", "ready_to_eat", "snack", "portable_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },

    # ── BEVERAGES ─────────────────────────────────────────────────────────────
    "coconut water tetrapak": {
        "product_class": "coconut_water",
        "categories": ["coconut_water", "hydration", "beverage", "healthy",
                       "portable", "electrolyte"],
        "traits": ["portable", "electrolyte"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "coconut water": {
        "product_class": "coconut_water",
        "categories": ["coconut_water", "hydration", "beverage", "healthy",
                       "portable", "electrolyte"],
        "traits": ["portable"],
        "healthiness": "high", "portability": "medium", "perishability": "medium",
        "audience_fit": ["family", "adults", "children"],
    },
    "mineral water": {
        "product_class": "bottled_water",
        "categories": ["water", "hydration", "beverage", "portable"],
        "traits": ["portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "kinley water": {
        "product_class": "bottled_water",
        "categories": ["water", "hydration", "beverage", "portable"],
        "traits": ["portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "bisleri": {
        "product_class": "bottled_water",
        "categories": ["water", "hydration", "beverage", "portable"],
        "traits": ["portable"],
        "healthiness": "high", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "electrolyte drink": {
        "product_class": "electrolyte_drink",
        "categories": ["electrolyte_drink", "hydration", "beverage", "portable"],
        "traits": ["portable", "electrolyte"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "fruit juice": {
        "product_class": "fruit_juice",
        "categories": ["juice", "beverage", "hydration", "portable", "party_beverage"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "medium",
        "audience_fit": ["family", "adults", "children"],
    },
    "real fruit juice": {
        "product_class": "fruit_juice",
        "categories": ["juice", "beverage", "hydration", "portable",
                       "party_beverage", "party_food"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "aloevera juice": {
        "product_class": "fruit_juice",
        "categories": ["juice", "beverage", "hydration", "portable"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "pepsi": {
        "product_class": "soft_drink_cola",
        "categories": ["soft_drink", "beverage", "party_beverage", "party_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "coca cola": {
        "product_class": "soft_drink_cola",
        "categories": ["soft_drink", "beverage", "party_beverage", "party_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "sprite": {
        "product_class": "soft_drink_cola",
        "categories": ["soft_drink", "beverage", "party_beverage", "party_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "thumbs up": {
        "product_class": "soft_drink_cola",
        "categories": ["soft_drink", "beverage", "party_beverage", "party_food"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "green tea": {
        "product_class": "green_tea_bag",
        "categories": ["green_tea", "beverage", "healthy", "antioxidant"],
        "traits": ["antioxidant"],
        "healthiness": "high", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults", "fitness"],
    },
    "tata tea": {
        "product_class": "black_tea_leaf",
        "categories": ["tea", "black_tea", "beverage", "hot_beverage"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "nescafe coffee": {
        "product_class": "instant_coffee",
        "categories": ["coffee", "beverage", "hot_beverage"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults"],
    },
    "boost drink": {
        "product_class": "chocolate_drink_powder",
        "categories": ["chocolate_drink", "beverage", "dairy"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["children", "family"],
    },
    "horlicks": {
        "product_class": "chocolate_drink_powder",
        "categories": ["children_snack", "beverage", "dairy", "snack"],
        "traits": ["children_snack"],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["children", "family"],
    },
    "bournvita": {
        "product_class": "chocolate_drink_powder",
        "categories": ["children_snack", "beverage", "dairy", "snack"],
        "traits": ["children_snack"],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["children", "family"],
    },

    # ── PARTY / CELEBRATION ───────────────────────────────────────────────────
    "birthday cake": {
        "product_class": "birthday_cake_product",
        "categories": ["birthday_cake", "cake", "dessert", "sweet_snack", "party_food"],
        "traits": [],
        "healthiness": "low", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults", "children"],
    },
    "chocolate cake": {
        "product_class": "birthday_cake_product",
        "categories": ["birthday_cake", "cake", "dessert", "sweet_snack", "party_food"],
        "traits": [],
        "healthiness": "low", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults", "children"],
    },
    "cadbury dairy milk": {
        "product_class": "chocolate_bar_snack",
        "categories": ["chocolate_bar", "sweet_snack", "party_food",
                       "dessert", "portable"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },
    "dark chocolate": {
        "product_class": "chocolate_bar_snack",
        "categories": ["chocolate_bar", "sweet_snack", "party_food",
                       "dessert", "portable"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "ferrero rocher": {
        "product_class": "chocolate_bar_snack",
        "categories": ["chocolate_bar", "sweet_snack", "party_food",
                       "dessert", "portable"],
        "traits": ["portable"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["adults", "family"],
    },
    "ladoo": {
        "product_class": "indian_sweet_mithai",
        "categories": ["indian_sweet", "dessert", "sweet_snack", "party_food"],
        "traits": [],
        "healthiness": "low", "portability": "medium", "perishability": "medium",
        "audience_fit": ["family", "adults", "children"],
    },
    "kaju katli": {
        "product_class": "indian_sweet_mithai",
        "categories": ["indian_sweet", "dessert", "sweet_snack", "party_food"],
        "traits": [],
        "healthiness": "low", "portability": "medium", "perishability": "medium",
        "audience_fit": ["family", "adults"],
    },
    "ice cream": {
        "product_class": "ice_cream_tub",
        "categories": ["ice_cream", "dessert", "sweet_snack", "party_food"],
        "traits": [],
        "healthiness": "low", "portability": "low", "perishability": "high",
        "audience_fit": ["family", "adults", "children"],
    },
    "candy": {
        "product_class": "candy_lollipop",
        "categories": ["candy", "sweet_snack", "children_snack", "party_food"],
        "traits": ["portable", "children_snack"],
        "healthiness": "low", "portability": "high", "perishability": "low",
        "audience_fit": ["children", "family"],
    },
    "balloon": {
        "product_class": "party_balloon",
        "categories": ["balloon", "party_decoration", "party_supply"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["children", "family"],
    },
    "birthday candle": {
        "product_class": "party_candle",
        "categories": ["candle", "party_decoration", "party_supply"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "children"],
    },
    "paper plate": {
        "product_class": "disposable_plate_cup",
        "categories": ["disposable_tableware", "party_supply"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "paper cup": {
        "product_class": "disposable_plate_cup",
        "categories": ["disposable_tableware", "party_supply"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "disposable plate": {
        "product_class": "disposable_plate_cup",
        "categories": ["disposable_tableware", "party_supply"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "hot wheels": {
        "product_class": "return_gift_toy",
        "categories": ["gift", "party_supply"],
        "traits": [],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["children"],
    },

    # ── HYGIENE / PERSONAL CARE ───────────────────────────────────────────────
    "wet wipes": {
        "product_class": "wet_wipes_pack",
        "categories": ["wet_wipes", "hygiene", "personal_care", "portable"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "dettol handwash": {
        "product_class": "hand_sanitizer",
        "categories": ["soap", "personal_care", "hygiene", "portable"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "hand sanitizer": {
        "product_class": "hand_sanitizer",
        "categories": ["soap", "personal_care", "hygiene", "portable"],
        "traits": ["portable"],
        "healthiness": "medium", "portability": "high", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "colgate toothpaste": {
        "product_class": "toothpaste_brush",
        "categories": ["dental_care", "personal_care"],
        "traits": [],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["family", "adults", "children"],
    },

    # ── CLEANING ─────────────────────────────────────────────────────────────
    "surf excel": {
        "product_class": "detergent_powder",
        "categories": ["cleaning_supply", "detergent"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "ariel detergent": {
        "product_class": "detergent_powder",
        "categories": ["cleaning_supply", "detergent"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "vim dishwash": {
        "product_class": "dishwash_liquid",
        "categories": ["cleaning_supply", "detergent"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "floor cleaner": {
        "product_class": "floor_cleaner",
        "categories": ["cleaning_supply"],
        "traits": [],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },

    # ── NON-FOOD / SUPPRESS ───────────────────────────────────────────────────
    "baking soda": {
        "product_class": "non_food",
        "categories": ["non_food", "cooking_accessory"],
        "traits": ["non_food"],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": [],
    },
    "cocoa powder": {
        "product_class": "non_food",
        "categories": ["non_food", "baking_ingredient"],
        "traits": ["non_food"],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": [],
    },
    "laundry liquid": {
        "product_class": "detergent_powder",
        "categories": ["cleaning_supply", "detergent"],
        "traits": ["non_food"],
        "healthiness": "medium", "portability": "low", "perishability": "low",
        "audience_fit": ["family", "adults"],
    },
    "detox tea": {
        "product_class": "detox_tea",
        "categories": ["detox", "supplement", "health", "tea", "beverage"],
        "traits": ["detox"],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults"],
    },
    "slim tea": {
        "product_class": "detox_tea",
        "categories": ["detox", "supplement", "health", "tea", "beverage"],
        "traits": ["detox"],
        "healthiness": "medium", "portability": "medium", "perishability": "low",
        "audience_fit": ["adults"],
    },
}


# Pre-compile word-boundary regexes for each gold key
_GOLD_REGEXES = {
    key: re.compile(r'\b' + re.escape(key) + r'\b')
    for key in GOLD_KNOWLEDGE.keys()
}

# Pre-sorted keys: longest first for most-specific match
_SORTED_GOLD_KEYS = sorted(GOLD_KNOWLEDGE.keys(), key=len, reverse=True)


def lookup_gold_knowledge(title: str) -> Optional[Dict[str, Any]]:
    """
    Returns gold knowledge dict if the title matches any gold key (case-insensitive) on word boundaries.
    Returns None if:
      - The title contains any non-food signal (cosmetics, pet food, etc.), OR
      - No gold key matches the title.
    Caller falls back to rule-based inference on None.
    """
    t_lower = title.lower()

    # Guard: reject cosmetics / pet food / cleaning products before gold matching.
    if any(sig in t_lower for sig in _NON_FOOD_GUARD):
        return None

    for key in _SORTED_GOLD_KEYS:
        if _GOLD_REGEXES[key].search(t_lower):
            entry = GOLD_KNOWLEDGE[key]
            # Guard: cake mixes/powders should not match ready-to-eat cake/pastry classes
            if entry["product_class"] in ["birthday_cake_product", "pastry_muffin"]:
                if any(x in t_lower for x in ["mix", "powder", "premix", "baking"]):
                    continue
            # Guard: protein bar class should not match cereals or shakes
            if entry["product_class"] == "protein_bar":
                if any(x in t_lower for x in ["cereal", "muesli", "oats", "flakes", "chocos", "shake", "drink"]):
                    continue
            # Guard: chocolate bar/dessert should not match protein bars, cereals, or biscuits
            if entry["product_class"] in ["chocolate_bar_snack", "birthday_cake_product", "pastry_muffin", "indian_sweet_mithai", "candy_lollipop", "ice_cream_tub"]:
                if any(x in t_lower for x in ["protein", "energy bar", "snack bar", "muesli", "granola", "cereal", "biscuit", "cookie"]):
                    continue
            return {
                "product_class":      entry["product_class"],
                "human_categories":   list(entry["categories"]),
                "traits":             list(entry["traits"]),
                "healthiness":        entry.get("healthiness", "medium"),
                "portability":        entry.get("portability", "medium"),
                "preparation_effort": "none",
                "perishability":      entry.get("perishability", "low"),
                "audience_fit":       list(entry.get("audience_fit", ["family"])),
                "_source":            "GOLD",
            }
    return None
