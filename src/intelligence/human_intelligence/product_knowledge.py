"""
Product Knowledge Engine

Provides semantic understanding of products by inspecting title keywords.
Tags must be specific — "tea" does NOT satisfy "protein_source".
"""

import re
from intelligence.human_intelligence.product_knowledge_gold import lookup_gold_knowledge

# ── Pre-emptive NON-FOOD title signals ────────────────────────────────────────
# If ANY of these appear in the title, ALL food/beverage rules are suppressed.
# Prevents dog food scoring for healthy_snack, cosmetics scoring for green_tea.
_NON_FOOD_TITLE_SIGNALS = {
    "dog food", "cat food", "pet food", "dog treat", "cat treat", "puppy food",
    "dawg", "everydawg", "pedigree", "whiskas", "drools", "doggo",
    "skin care", "skincare", "skin care gift", "beauty gift", "gift set",
    "face wash", "face cream", "face mask", "body wash",
    "body lotion", "hair mask", "hair oil", "serum",
    "sunscreen", "moisturizer", "moisturiser", "toner", "exfoliant", "lip balm",
    "nail polish", "mascara", "foundation cream", "bb cream", "cc cream",
    "face pack", "face serum", "eye cream", "nappy cream", "baby cream",
    "diaper", "nappy", "toilet paper", "sanitary pad", "sanitary napkin",
    "paint", "varnish", "adhesive", "glue stick",
    # Toys & games
    "toy", "toys", "soft toy", "plush", "unicorn", "game", "board game", "playset", "doll", "dolls",
    "soft toys", "plush toys",
    # Baking chemicals and cooking accessories (not edible standalone products)
    "baking soda", "baking powder", "food colour", "food color", "food dye",
    "laundry detergent", "laundry liquid", "fabric softener",
    "dish soap", "dishwash liquid", "cleaner", "cleaners", "detergent", "detergents", "dishwasher tablets",
    "cosmetics", "makeup", "camphor", "pooja products", "pooja product", "pooja", "agarbatti", "dhoop", "incense",
    # Non-food oils and personal care/hygiene items
    "essential oil", "massage oil", "baby oil", "kesh kanti", "keshkanti", "jasmine oil", 
    "hair oil", "oil for hair", "almond hair oil", "amla hair oil", "mustard hair oil", 
    "bhringraj oil", "castor oil", "eucalyptus oil", "lavender oil"
}

# ── Negation prefixes: if title says "no onion", don't tag it as onion ────────
# Maps keyword → negation phrases that suppress the keyword's rule.
_NEGATION_SUPPRESSED: dict = {
    "onion":  ["no onion", "without onion", "onion free", "jain"],
    "garlic": ["no garlic", "without garlic", "garlic free", "jain"],
    "tomato": ["no tomato", "without tomato"],
    "curd":   ["curd flavor", "curd flavour", "dahi flavour", "dahi flavor",
               "dahi papdi", "curd chaat", "dahi chaat"],
    "dahi":   ["dahi flavour", "dahi flavor", "dahi papdi", "dahi chaat"],
    "ginger": ["ginger flavour", "ginger flavor", "ginger ale", "ginger beer",
               "ginger extract", "ginger tea", "ginger candy"],
    "adrak":  [],
}

_CATEGORY_TO_CLASS = {
    "chicken": "raw_chicken",
    "mutton": "raw_mutton",
    "fish": "raw_fish",
    "egg": "egg",
    "paneer": "paneer",
    "tofu": "tofu",
    "greek_yogurt": "greek_yogurt",
    "protein_powder": "protein_powder",
    "protein_bar": "protein_bar",
    "lentil": "lentil",
    "legume": "legume",
    "milk": "milk",
    "curd": "plain_curd",
    "ghee": "ghee",
    "butter": "butter",
    "cheese": "cheese",
    "cream": "cream",
    "basmati_rice": "basmati_rice",
    "rice": "white_rice",
    "flour": "atta_flour",
    "oats": "oats",
    "bread": "bread_loaf",
    "pasta": "pasta",
    "poha": "poha",
    "quinoa": "quinoa",
    "millet": "millet_grain",
    "biryani_masala": "biryani_masala",
    "garam_masala": "garam_masala",
    "meat_masala": "meat_masala",
    "turmeric": "turmeric",
    "cumin": "cumin",
    "coriander_spice": "coriander_spice",
    "chilli": "chilli_powder",
    "spice": "spice_mix",
    "sunflower_oil": "edible_oil",
    "mustard_oil": "mustard_oil",
    "olive_oil": "olive_oil",
    "coconut_oil": "coconut_oil",
    "cooking_oil": "edible_oil",
    "onion": "fresh_onion",
    "tomato": "fresh_tomato",
    "mint": "fresh_mint",
    "coriander_herb": "fresh_coriander",
    "potato": "potato_chips",
    "ginger": "fresh_ginger",
    "garlic": "fresh_garlic",
    "ginger_garlic_paste": "ginger_garlic_paste",
    "cashew": "cashew_nuts",
    "walnut": "walnut_nuts",
    "almond": "almond_nuts",
    "pistachio": "pistachio_nuts",
    "peanut": "peanut_nuts",
    "lotus_seed": "makhana_snack",
    "raisin": "dry_fruits_mix",
    "seeds": "chia_seeds",
    "nuts": "dry_fruits_mix",
    "fruit": "dry_fruits_mix",
    "granola": "granola_cereal",
    "cereal": "muesli_cereal",
    "snack_bar": "energy_bar",
    "instant_noodle": "instant_noodle",
    "birthday_cake": "birthday_cake_product",
    "cake": "birthday_cake_product",
    "pastry": "pastry_muffin",
    "ice_cream": "ice_cream_tub",
    "chocolate_bar": "chocolate_bar_snack",
    "candy": "candy_lollipop",
    "indian_sweet": "indian_sweet_mithai",
    "chips": "potato_chips",
    "popcorn": "popcorn_snack",
    "namkeen": "namkeen_bhujia",
    "biscuit": "biscuit_plain",
    "cookie": "cookie_snack",
    "dessert": "pastry_muffin",
    "sweet_snack": "cookie_snack",
    "savory_snack": "namkeen_bhujia",
    "snack": "cookie_snack",
    "party_food": "pastry_muffin",
    "saffron": "saffron_spice",
    "water": "bottled_water",
    "coconut_water": "coconut_water",
    "electrolyte_drink": "electrolyte_drink",
    "juice": "fruit_juice",
    "soft_drink": "soft_drink_cola",
    "energy_drink": "energy_drink",
    "green_tea": "green_tea_bag",
    "black_tea": "black_tea_leaf",
    "tea": "black_tea_leaf",
    "coffee": "instant_coffee",
    "candle": "party_candle",
    "balloon": "party_balloon",
    "party_supply": "return_gift_toy",
    "disposable_tableware": "disposable_plate_cup",
    "gift": "return_gift_toy",
    "soap": "soap_bar",
    "shampoo": "shampoo_bottle",
    "dental_care": "toothpaste_brush",
    "wet_wipes": "wet_wipes_pack",
    "personal_care": "soap_bar",
    "hygiene": "soap_bar",
    "cleaning_supply": "floor_cleaner",
    "multivitamin": "multivitamin_tab",
    "supplement": "multivitamin_tab",
    "detox": "detox_tea",
    "probiotic": "plain_curd",
    # New custom mappings
    "mints": "mints",
    "herbal_juice": "herbal_juice",
    "ready_to_eat_meal": "ready_to_eat_meal",
    "papad": "papad",
    "baby_food": "baby_food",
    "detergent": "detergent_powder",
    "dishwash": "dishwash_liquid",
    "dishwasher": "dishwash_liquid",
}

_TITLE_RULES = [
    # ── PROTEIN SOURCES ──────────────────────────────────────────────
    # chicken tag ONLY when title is about actual chicken, not a flavour
    (["chicken", "murgi", "poultry"],                      ["chicken", "raw_meat", "protein", "requires_cooking"], ["fresh_food"]),
    (["mutton", "lamb", "goat meat"],                      ["mutton", "raw_meat", "protein", "requires_cooking"], ["fresh_food"]),
    (["fish", "salmon", "rohu", "tuna", "prawn", "shrimp"],["fish", "seafood", "raw_meat", "protein", "requires_cooking"], ["fresh_food"]),
    (["egg", "eggs"],                                      ["egg", "protein", "ready_to_eat"], []),
    (["paneer"],                                           ["paneer", "dairy", "protein", "ready_to_eat"], []),
    (["tofu"],                                             ["tofu", "protein", "vegan"], []),
    (["greek yogurt", "greek yoghurt"],                    ["greek_yogurt", "protein", "probiotic", "dairy"], []),
    (["whey", "protein powder", "protein shake"],          ["protein_powder", "protein", "supplement", "high_protein"], []),
    (["protein bar"],                                      ["protein_bar", "protein", "snack", "portable", "ready_to_eat", "portable_food"], []),
    (["lentil", "dal", "masoor", "moong", "chana dal"],    ["lentil", "protein", "staple", "requires_cooking"], []),
    (["chickpea", "chana", "rajma", "kidney bean"],        ["legume", "protein", "staple", "requires_cooking"], []),

    # ── DAIRY ────────────────────────────────────────────────────────
    (["milk", "skim milk", "toned milk"],                  ["milk", "dairy", "beverage"], ["fresh_food"]),
    # curd/dahi/yogurt — suppressed when it's just a flavour (see _NEGATION_SUPPRESSED)
    (["curd", "dahi", "yogurt", "yoghurt"],                ["curd", "dairy", "probiotic"], ["fresh_food"]),
    (["butter"],                                           ["butter", "dairy", "cooking_fat"], []),
    (["ghee", "clarified butter"],                         ["ghee", "cooking_fat", "cooking_ingredient"], []),
    (["cheese"],                                           ["cheese", "dairy"], []),
    (["cream"],                                            ["cream", "dairy", "cooking_ingredient"], []),

    # ── GRAINS & STAPLES ─────────────────────────────────────────────
    (["basmati rice", "basmati"],                          ["basmati_rice", "rice", "grain", "staple", "requires_cooking"], []),
    (["rice", "chawal"],                                   ["rice", "grain", "staple", "requires_cooking"], []),
    (["wheat flour", "atta", "maida", "flour", "suji", "sooji", "semolina"],                     ["flour", "grain", "staple", "requires_cooking"], []),
    (["oats", "oatmeal", "rolled oats"],                   ["oats", "whole_grain", "high_fiber", "healthy", "breakfast"], []),
    (["bread", "loaf"],                                    ["bread", "grain", "bakery", "ready_to_eat"], []),
    (["pasta", "noodle", "spaghetti"],                     ["pasta", "grain", "requires_cooking"], []),
    (["poha", "flattened rice"],                           ["poha", "grain", "staple", "requires_cooking"], []),
    (["quinoa"],                                           ["quinoa", "superfood", "whole_grain", "protein", "healthy"], []),
    (["millet", "jowar", "bajra", "ragi"],                 ["millet", "whole_grain", "healthy", "staple", "requires_cooking"], []),

    # ── SPICES & MASALAS ─────────────────────────────────────────────
    (["biryani masala"],                                   ["biryani_masala", "spice_mix", "cooking_ingredient"], []),
    (["garam masala"],                                     ["garam_masala", "spice_mix", "cooking_ingredient"], []),
    (["meat masala", "chicken masala"],                    ["meat_masala", "spice_mix", "cooking_ingredient"], []),
    (["turmeric", "haldi"],                                ["turmeric", "spice", "cooking_ingredient"], []),
    (["cumin", "jeera"],                                   ["cumin", "spice", "cooking_ingredient"], []),
    (["coriander powder", "dhaniya"],                      ["coriander_spice", "spice", "cooking_ingredient"], []),
    (["chilli powder", "red chilli"],                      ["chilli", "spice", "cooking_ingredient"], []),
    (["masala", "spice"],                                  ["spice", "cooking_ingredient"], []),

    # ── COOKING OILS ─────────────────────────────────────────────────
    (["sunflower oil"],                                    ["sunflower_oil", "cooking_oil", "cooking_ingredient"], []),
    (["mustard oil"],                                      ["mustard_oil", "cooking_oil", "cooking_ingredient"], []),
    (["olive oil"],                                        ["olive_oil", "cooking_oil", "healthy_fat", "cooking_ingredient"], []),
    (["coconut oil"],                                      ["coconut_oil", "cooking_oil", "cooking_ingredient"], []),
    (["refined oil", "vegetable oil", "edible oil", "canola oil"],
                                                           ["cooking_oil", "cooking_ingredient"], []),
    (["oil"],                                              ["cooking_oil", "cooking_ingredient"], []),

    # ── VEGETABLES & FRUITS ──────────────────────────────────────────
    # onion/garlic/tomato/ginger are negation-suppressed (see _NEGATION_SUPPRESSED)
    (["onion", "pyaz"],                                    ["onion", "vegetable", "fresh_produce", "cooking_ingredient"], []),
    (["tomato", "tamatar"],                                ["tomato", "vegetable", "fresh_produce", "cooking_ingredient"], []),
    (["mint", "pudina"],                                   ["mint", "herb", "fresh_produce"], []),
    (["coriander", "cilantro", "dhania"],                  ["coriander_herb", "herb", "fresh_produce"], []),
    (["potato", "aloo"],                                   ["potato", "vegetable", "fresh_produce"], []),
    (["spinach", "palak"],                                 ["spinach", "vegetable", "fresh_produce", "healthy", "high_fiber"], []),
    (["carrot", "gajar"],                                  ["carrot", "vegetable", "fresh_produce", "healthy"], []),
    (["banana", "apple", "mango", "orange", "fruit"],      ["fruit", "fresh_produce", "healthy", "high_fiber"], []),
    (["salad", "lettuce"],                                 ["salad", "fresh_produce", "healthy", "low_calorie"], []),
    (["mushroom"],                                         ["mushroom", "vegetable", "fresh_produce"], []),
    # ginger: negation-suppressed so Ginger Tea / Ginger Candy don't get ginger tag
    (["ginger", "adrak"],                                  ["ginger", "spice", "fresh_produce", "cooking_ingredient"], []),
    (["garlic", "lehsun"],                                 ["garlic", "spice", "fresh_produce", "cooking_ingredient"], []),
    # MUST appear before generic ginger/garlic to get paste tag (multi-word match wins)
    (["ginger garlic paste", "ginger-garlic paste"],       ["ginger_garlic_paste", "paste", "cooking_ingredient"], []),

    # ── NUTS — specific-first so exact nuts dominate ───────────────────────────
    # nuts_specific = product IS a nut; nuts = product contains nuts (broader)
    (["cashew", "kaju"],                                   ["cashew", "nuts_specific", "nuts", "healthy_fat",
                                                            "healthy_snack", "portable", "ready_to_eat"], []),
    (["walnut", "akhrot"],                                 ["walnut", "nuts_specific", "nuts", "healthy_fat",
                                                            "healthy_snack", "portable", "ready_to_eat"], []),
    (["almond", "badam"],                                  ["almond", "nuts_specific", "nuts", "healthy_fat",
                                                            "healthy_snack", "portable", "ready_to_eat"], []),
    (["pistachio", "pista"],                               ["pistachio", "nuts_specific", "nuts", "healthy_fat",
                                                            "portable", "ready_to_eat"], []),
    (["peanut", "groundnut", "moongfali"],                 ["peanut", "nuts_specific", "nuts", "healthy_fat",
                                                            "protein", "portable", "ready_to_eat"], []),
    (["lotus seed", "fox nut", "foxnut", "makhana"],       ["lotus_seed", "nuts_specific", "superfood",
                                                            "healthy_snack", "portable", "ready_to_eat", "high_fiber"], []),
    (["raisin", "kishmish"],                               ["raisin", "dried_fruit", "healthy_snack", "portable"], []),
    # generic nut/nuts (e.g. "nut mix", "trail mix") — lower specificity
    (["nut"],                                              ["nuts", "healthy_fat", "healthy_snack",
                                                            "portable", "ready_to_eat"], []),

    # ── SEEDS ────────────────────────────────────────────────────────
    (["chia seed", "chia"],                                ["chia", "seeds", "superfood", "high_fiber",
                                                            "healthy_fat", "portable"], []),
    (["flax seed", "flaxseed", "alsi"],                    ["flax_seed", "seeds", "superfood", "high_fiber",
                                                            "healthy_fat"], []),
    (["sunflower seed"],                                   ["sunflower_seed", "seeds", "healthy_fat",
                                                            "portable", "ready_to_eat"], []),
    (["seeds"],                                            ["seeds", "superfood", "healthy_fat", "high_fiber",
                                                            "portable"], []),

    # ── CEREALS / BARS ───────────────────────────────────────────────
    (["granola", "muesli"],                                ["granola", "cereal", "whole_grain", "breakfast",
                                                            "high_fiber"], []),
    (["cereal"],                                           ["cereal", "whole_grain", "breakfast", "high_fiber"], []),
    (["corn flakes", "cornflake", "cornflakes", "chocos"], ["cereal", "breakfast"], []),
    (["energy bar", "snack bar", "nutrition bar"],         ["snack_bar", "portable", "ready_to_eat",
                                                            "snack", "portable_food"], []),
    (["instant noodle", "cup noodle", "maggi"],            ["instant_noodle", "ready_to_eat",
                                                            "snack", "portable_food"], []),

    # ── CAKES & DESSERTS ─────────────────────────────────────────────
    (["birthday cake", "celebration cake"],                ["birthday_cake", "cake", "dessert",
                                                            "sweet_snack", "party_food"], []),
    (["cake"],                                             ["cake", "dessert", "sweet_snack", "party_food"], []),
    (["pastry", "muffin", "brownie", "doughnut"],          ["pastry", "dessert", "sweet_snack", "party_food"], []),
    (["ice cream", "gelato"],                              ["ice_cream", "dessert", "sweet_snack", "party_food"], []),
    (["chocolate bar", "chocolate box", "dark chocolate",
       "milk chocolate", "white chocolate"],               ["chocolate_bar", "sweet_snack",
                                                            "party_food", "dessert", "portable"], []),
    (["chocolate syrup", "chocolate sauce"],               ["chocolate_syrup", "sweet_snack",
                                                            "dessert"], []),
    (["candy", "toffee", "lollipop"],                      ["candy", "sweet_snack",
                                                            "children_snack", "party_food"], []),
    (["sweets", "mithai", "ladoo", "barfi", "halwa", "rasgulla", "gulab jamun", "peda", "petha", "burfi", "kaju katli"], ["indian_sweet", "dessert",
                                                            "sweet_snack", "party_food"], []),

    # ── READY-TO-EAT SNACKS ──────────────────────────────────────────
    (["chips", "crisps"],                                  ["chips", "savory_snack", "party_food",
                                                            "ready_to_eat", "portable"], []),
    (["popcorn"],                                          ["popcorn", "savory_snack", "party_food",
                                                            "ready_to_eat", "portable"], []),
    (["namkeen", "bhujia", "mixture"],                     ["namkeen", "savory_snack", "party_food",
                                                            "ready_to_eat", "portable"], []),
    (["biscuit", "biscuits", "cracker", "britannia", "parle", "unibic", "sunfeast", "oreo", "bourbon", "hide & seek", "hide and seek", "mom's magic"],
                                                           ["biscuit", "snack", "portable",
                                                            "ready_to_eat", "bakery"], []),
    (["cookie", "cookies"],                                ["cookie", "sweet_snack", "snack", "ready_to_eat"], []),

    # ── SAFFRON / PREMIUM SPICES ─────────────────────────────────────
    (["saffron", "kesar"],                                 ["saffron", "spice", "premium_spice",
                                                            "cooking_ingredient"], []),

    # ── BEVERAGES ────────────────────────────────────────────────────
    (["water", "mineral water"],                           ["water", "hydration", "beverage", "portable"], []),
    (["coconut water"],                                    ["coconut_water", "hydration", "beverage",
                                                            "healthy", "portable", "electrolyte"], []),
    (["electrolyte", "sports drink", "ors"],               ["electrolyte_drink", "hydration",
                                                            "beverage", "portable"], []),
    (["fruit juice", "nimbu pani", "lemon water"],         ["juice", "beverage", "hydration", "portable"], []),
    (["juice"],                                            ["juice", "beverage", "hydration", "portable"], []),
    (["soft drink", "cola", "soda", "pepsi", "sprite", "7up"],
                                                           ["soft_drink", "beverage",
                                                            "party_beverage", "party_food"], []),
    (["energy drink", "red bull"],                         ["energy_drink", "beverage", "party_beverage"], []),
    # green_tea MUST appear before generic "tea" to get green_tea tag
    (["green tea"],                                        ["green_tea", "beverage", "healthy", "antioxidant"], []),
    (["black tea"],                                        ["black_tea", "tea", "beverage", "hot_beverage"], []),
    # generic tea — does NOT get green_tea tag
    (["tea"],                                              ["tea", "beverage", "hot_beverage"], []),
    (["coffee"],                                           ["coffee", "beverage", "hot_beverage"], []),
    (["milk bikis"],                                       ["milk_bikis", "children_snack", "biscuit", "snack"], []),

    # ── PARTY SPECIFIC ───────────────────────────────────────────────
    (["candle"],                                           ["candle", "party_decoration", "party_supply"], []),
    (["balloon"],                                          ["balloon", "party_decoration", "party_supply"], []),
    (["party hat", "party supply"],                        ["party_supply", "party_decoration"], []),
    (["disposable plate", "paper plate", "plastic cup", "paper cup",
       "plastic plate", "disposable"],                     ["disposable_tableware", "party_supply"], []),
    (["return gift", "gift"],                              ["gift", "party_supply"], []),

    # ── HYGIENE / PERSONAL CARE ──────────────────────────────────────
    (["soap", "handwash", "hand sanitizer", "sanitizer"],  ["soap", "personal_care",
                                                            "hygiene", "portable"], []),
    (["shampoo", "conditioner"],                           ["shampoo", "personal_care"], []),
    (["toothpaste", "toothbrush"],                         ["dental_care", "personal_care"], []),
    (["wet wipe", "tissue", "face wipe"],                  ["wet_wipes", "hygiene",
                                                            "personal_care", "portable"], []),
    (["deodorant", "perfume"],                             ["personal_care"], []),
    (["dishwash", "dishwasher", "detergent", "surf", "ariel", "rin"],
                                                           ["cleaning_supply", "detergent"], []),
    (["floor cleaner", "toilet cleaner", "bathroom cleaner"],
                                                           ["cleaning_supply"], []),
    (["cloth", "garbage bag", "dustbin"],                  ["household_item"], []),

    # ── SUPPLEMENTS / HEALTH ─────────────────────────────────────────
    (["multivitamin", "vitamin c", "vitamin d", "zinc tablet"],
                                                           ["multivitamin", "supplement", "health"], []),
    (["protein supplement", "bcaa", "creatine"],           ["supplement", "protein", "health"], []),
    (["detox", "slim tea", "weight loss tea"],             ["detox", "supplement", "health"], ["dietary_supplement"]),
    (["probiotic", "prebiotic"],                           ["probiotic", "supplement", "health"], []),

    # ── FORBIDDEN / SPECIAL ──────────────────────────────────────────
    (["camphor", "kapoor", "agarbatti", "incense"],        ["non_food", "flammable", "religious_item"], []),
    (["dog food", "cat food", "pet food"],                 ["pet_food", "non_food"], []),
    (["papad", "fryum", "kurdai", "wafer", "kachari"],     ["papad", "cooking_ingredient", "requires_cooking"], []),
    (["baby food", "baby porridge", "baby cereal", "tots and moms", "cerelac", "infant", "for babies", "sprouted ragi"], ["baby_food"], ["requires_cooking"]),
    (["aloe vera", "aloevera", "giloy", "tulsi", "karela", "jamun", "amla juice", "wheatgrass", "wheat-grass", "diabic care juice", "parijat juice"], ["herbal_juice", "beverage"], ["health_supplement"]),
    (["areca nut", "betel nut", "supari", "paan", "mukhwas"], ["mints", "sweet_snack"], []),
]


# Short single-words that need strict whole-word matching to avoid false matches
_WORD_BOUNDARY_KWS = {
    "nut", "nuts", "egg", "eggs", "oil", "tea", "cake", "rice", "fish",
    "mint", "mix", "bar", "cream", "bread", "salt", "soap", "gum",
    "cat", "dog", "dal", "ghee", "curd", "dahi", "cola", "soda", "water",
    "onion", "garlic", "tomato", "ginger", "juice",
    "rin", "atta", "maida", "suji", "sooji", "ragi", "poha", "flour", "chana",
}


def _is_negation_suppressed(keyword: str, title_lower: str) -> bool:
    """
    Returns True if the keyword should be suppressed because it appears
    in a negation context, e.g. "No Onion No Garlic" or "Dahi Flavor".
    """
    negations = _NEGATION_SUPPRESSED.get(keyword, [])
    return any(neg in title_lower for neg in negations)


def infer_product_knowledge(product_id: str, title: str) -> dict:
    title_lower = title.lower()

    # ── GOLD lookup: explicit curated dataset takes priority ──────────────────
    gold = lookup_gold_knowledge(title)
    if gold is not None:
        gold["title"] = title
        return gold

    knowledge = {
        "product_class": "",
        "human_categories": [],
        "traits": set(),
        "healthiness": "medium",
        "portability": "medium",
        "preparation_effort": "none",
        "perishability": "low",
        "audience_fit": ["family", "adults"],
    }

    # ── Fast-path: suppress ALL food rules for non-food products ──────────────
    # Prevents dog food getting 'oats' trait, cosmetics getting 'green_tea', etc.
    if any(signal in title_lower for signal in _NON_FOOD_TITLE_SIGNALS):
        knowledge["product_class"] = "non_food"
        knowledge["human_categories"] = ["non_food"]
        knowledge["traits"] = ["non_food"]
        return knowledge

    for keywords, categories, extra_traits in _TITLE_RULES:
        rule_matched = False
        matched_kw = None

        for kw in keywords:
            # Multi-word phrases: simple substring match
            if len(kw.split()) > 1:
                if kw in title_lower:
                    rule_matched = True
                    matched_kw = kw
                    break
            # Single short words: whole-word boundary to avoid brand-name false hits
            elif kw in _WORD_BOUNDARY_KWS:
                if re.search(r'\b' + re.escape(kw) + r'\b', title_lower):
                    rule_matched = True
                    matched_kw = kw
                    break
            else:
                if kw in title_lower:
                    rule_matched = True
                    matched_kw = kw
                    break

        if not rule_matched:
            continue

        # ── Negation suppression ───────────────────────────────────────────────
        if matched_kw and _is_negation_suppressed(matched_kw, title_lower):
            continue

        negated_cat = False
        for cat_check in categories:
            if cat_check in _NEGATION_SUPPRESSED and _is_negation_suppressed(cat_check, title_lower):
                negated_cat = True
                break
        if negated_cat:
            continue

        for cat in categories:
            if cat not in knowledge["human_categories"]:
                knowledge["human_categories"].append(cat)
        for et in extra_traits:
            knowledge["traits"].add(et)

    # ── Post-loop Exclusions and Clean-ups ────────────────────────────────────

    # 1. Meat/fish/seafood/poultry exclusion: ONLY real meat/fish, not flavour/seasoning
    if any(c in knowledge["human_categories"] for c in ("chicken", "mutton", "fish")):
        if any(x in title_lower for x in [
            "flavour", "flavor", "noodle", "ramen", "raman",
            "instant", "soup", "cup", "masala", "seasoning", "powder",
            "stock", "broth", "bouillon", "extract", "concentrate",
            "spread", "pickle", "spice", "cube", "cubes",
        ]):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("chicken", "mutton", "fish", "raw_meat", "seafood")]

    # 2. Cake exclusion: baking aids are NOT cake
    if "cake" in knowledge["human_categories"] or "birthday_cake" in knowledge["human_categories"]:
        if any(x in title_lower for x in [
            "powder", "mix", "batter", "flour",
            "sprinkle", "decoration", "topping",
            "syrup", "sauce", "cocoa",
            "essence", "flavour", "flavor", "flavoring", "flavouring",
            "baking", "for baking", "bake",
            "colour", "color", "colouring", "coloring",
            "food colour", "food color", "food dye",
            "fondant", "icing", "glaze", "coating",
            "candle", "mould", "mold", "tin",
            "gel", "improver", "emulsifier", "stabilizer", "yeast",
        ]):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("cake", "birthday_cake", "dessert")]

    # 3. Curd/dairy exclusion: flavoured chips/snacks are NOT dairy
    if "curd" in knowledge["human_categories"] or "dairy" in knowledge["human_categories"]:
        if any(x in title_lower for x in [
            "chips", "crisps", "namkeen", "bhujia", "popcorn", "cracker",
            "flavour chips", "flavor chips", "chaat flavour", "masala chips",
        ]):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("curd", "dairy", "probiotic")]

    # 4. Ginger exclusion: ginger-flavoured tea/candy is NOT a cooking ingredient
    if "ginger" in knowledge["human_categories"] and "cooking_ingredient" in knowledge["human_categories"]:
        if any(x in title_lower for x in [
            "tea", "chai", "ale", "beer", "candy", "toffee",
            "flavor", "flavour", "extract", "syrup", "powder tea",
            "squash", "crush", "cordial", "juice", "drink", "beverage",
            "mix", "powder",
        ]):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("ginger", "cooking_ingredient", "fresh_produce")]

    # 5. Ghee/butter/oil exclusion: upma mixes, chips, flavored items are NOT fat
    if any(c in knowledge["human_categories"] for c in ("ghee", "butter", "cooking_oil")):
        if any(x in title_lower for x in [
            "mix", "upma", "chips", "crisps", "popcorn", "cookie", "biscuit",
            "flavour", "flavor", "flavoured", "flavored", "seasoning",
            "powder", "aroma", "scented", "noodle", "ramen",
        ]):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("ghee", "butter", "cooking_oil")]

    # 6. Biscuit/cookie/snack exclusion: biscuits and cookies are NOT fresh fruits, nuts, or seeds
    if any(c in knowledge["human_categories"] for c in ("biscuit", "cookie", "chips", "popcorn", "namkeen")):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("fruit", "nuts", "seeds", "nuts_specific", "dry_fruits_mix", "fresh_produce", "cashew", "almond", "walnut", "peanut", "pistachio", "lotus_seed", "raisin")]

    # 7. Flour exclusion: bread flour, cake flour etc. are NOT ready bread/cake
    if "flour" in knowledge["human_categories"]:
        knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                         if c not in ("bread", "bakery", "ready_to_eat", "cake", "birthday_cake")]

    # 8. Papad/fryum exclusion: papads/fryums are NOT raw grains, rice, or lentils
    if "papad" in knowledge["human_categories"]:
        knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                         if c not in ("lentil", "rice", "grain", "staple", "protein", "bulk_staple", "legume")]

    # 9. Seasoning/powder exclusion: seasoning powders are NOT ready-to-eat snacks
    if any(c in knowledge["human_categories"] for c in ("popcorn", "chips", "namkeen", "biscuit", "cookie")):
        if any(x in title_lower for x in ("seasoning", "powder", "spice", "mix", "dust", "masala powder")):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("popcorn", "chips", "namkeen", "biscuit", "cookie", "savory_snack", "party_food", "ready_to_eat", "portable")]
            knowledge["human_categories"].extend(["spice", "cooking_ingredient"])
            knowledge["traits"].add("requires_cooking")
            knowledge["traits"].discard("ready_to_eat")
            knowledge["traits"].discard("portable")

    # 10. Chocolate flavor leakage exclusion: protein bars, cereals, and biscuits are NOT pure chocolate bars or desserts
    if any(c in knowledge["human_categories"] for c in ("chocolate_bar", "dessert", "sweet_snack")):
        if any(x in title_lower for x in ("protein", "energy bar", "snack bar", "muesli", "granola", "cereal", "biscuit", "cookie")):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("chocolate_bar", "dessert", "sweet_snack", "party_food")]

    # 11. Paan/mukhwas/supari exclusion: mouth fresheners are NOT raw nuts/seeds
    if any(c in knowledge["human_categories"] for c in ("mints", "sweet_snack")) and any(x in title_lower for x in ("paan", "mukhwas", "supari", "betel nut", "areca nut")):
        knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                         if c not in ("nuts", "nuts_specific", "seeds", "healthy_fat", "healthy_snack", "protein")]

    # 12. Spice/condiment exclusion: instant noodles, pasta, and snacks are NOT spices/condiments
    if any(c in knowledge["human_categories"] for c in ("spice", "condiment", "cooking_ingredient")):
        if any(x in title_lower for x in ("noodle", "ramen", "pasta", "chips", "namkeen", "biscuit", "cookie")):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("spice", "condiment", "cooking_ingredient")]

    # 13. Baby food exclusion: baby food is NOT general adult staples, grains, or cereals
    if "baby_food" in knowledge["human_categories"]:
        knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                         if c not in ("millet", "grain", "staple", "cereal", "breakfast", "bulk_staple", "legume", "lentil", "protein")]
        if "baby_food" not in knowledge["human_categories"]:
            knowledge["human_categories"].append("baby_food")

    # 14. Oats exclusion: cookies, biscuits, and snack bars are NOT raw oats/grains
    if "oats" in knowledge["human_categories"] or "whole_grain" in knowledge["human_categories"]:
        if any(x in title_lower for x in ("bar", "cookie", "biscuit", "shake", "drink")):
            knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                             if c not in ("oats", "whole_grain", "breakfast", "bulk_staple")]

    # 15. Poppy seeds / khus khus exclusion: treat purely as cooking ingredient, never as healthy snack or ready-to-eat
    if any(x in title_lower for x in ("poppy seed", "poppy seeds", "khus khus", "posta dhana")):
        knowledge["human_categories"] = ["spice", "cooking_ingredient"]
        knowledge["traits"] = ["requires_cooking"]
        knowledge["product_class"] = "spice_mix"

    # 16. Masala chips exclusion: ready-to-eat chips/namkeen never satisfy spice/masala capabilities
    if any(c in knowledge["human_categories"] for c in ("chips", "popcorn", "namkeen", "biscuit", "cookie", "savory_snack", "sweet_snack", "snack")):
        knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                         if c not in ("spice", "spice_mix", "masala", "cooking_ingredient", "biryani_masala", "garam_masala", "meat_masala")]

    # 17. Processed powders/pastes/ketchups from fresh produce
    if any(x in title_lower for x in ("powder", "paste", "puree", "ketchup")):
        if "onion" in title_lower:
            knowledge["human_categories"] = [c for c in knowledge["human_categories"] if c not in ("onion", "fresh_onion", "fresh_produce")]
        if "garlic" in title_lower:
            knowledge["human_categories"] = [c for c in knowledge["human_categories"] if c not in ("garlic", "fresh_garlic", "fresh_produce", "ginger_garlic_paste")]
        if "tomato" in title_lower:
            knowledge["human_categories"] = [c for c in knowledge["human_categories"] if c not in ("tomato", "fresh_tomato", "fresh_produce")]
        if "ginger" in title_lower:
            knowledge["human_categories"] = [c for c in knowledge["human_categories"] if c not in ("ginger", "fresh_ginger", "fresh_produce")]

    # 18. Herbal / medicinal juice exclusion: they are not general fruit juices, beverages, or hydration sources
    if "herbal_juice" in knowledge["human_categories"] or any(x in title_lower for x in ("aloe vera", "aloevera", "giloy", "amla", "karela", "jamun", "wheatgrass", "tulsi", "parijat")):
        knowledge["human_categories"] = [c for c in knowledge["human_categories"]
                                         if c not in ("juice", "hydration", "portable", "party_beverage", "party_food")]
        if "herbal_juice" not in knowledge["human_categories"]:
            knowledge["human_categories"].append("herbal_juice")

    # ── Tag requires_cooking for frozen/ready-to-cook snacks ──────────────────
    if any(k in title_lower for k in ["tikki", "kebab", "kabab", "patty", "patties", "nugget", "nuggets", "frozen", "ready to cook", "ready-to-cook", "paratha", "french fries", "raw", "to cook", "to-cook", "cooking paste", "curry paste", "cooking mix", "instant mix"]):
        knowledge["traits"].add("requires_cooking")
        if "ready_to_eat" in knowledge["traits"]:
            knowledge["traits"].discard("ready_to_eat")
        if "ready_to_eat" in knowledge["human_categories"]:
            knowledge["human_categories"].remove("ready_to_eat")

    # Dynamically tag high sugar and processed foods
    if any(k in title_lower for k in ["sugar", "candy", "cola", "soda", "cookie", "cake", "chocos", "sweet", "sweetener"]):
        knowledge["traits"].add("high_sugar")
    if any(k in title_lower for k in ["chips", "crisps", "namkeen", "bhujia", "instant noodle", "processed", "fryum"]):
        knowledge["traits"].add("processed_food")

    # ── Healthiness ───────────────────────────────────────────────────────────
    unhealthy_kw = ["sugar", "candy", "cola", "soda", "fried", "chips",
                    "bhujia", "namkeen", "cookie", "cake"]
    healthy_kw   = ["oats", "green tea", "protein", "fruit", "veg",
                    "spinach", "quinoa", "millet"]
    if any(k in title_lower for k in unhealthy_kw):
        knowledge["healthiness"] = "low"
    elif any(k in title_lower for k in healthy_kw):
        knowledge["healthiness"] = "high"

    # ── Portability ───────────────────────────────────────────────────────────
    high_port_kw = ["chips", "biscuit", "tetra", "can", "pouch", "sachet",
                    "chocolate bar", "protein bar"]
    low_port_kw  = ["5kg", "10kg", "20l", "bulk", "5 litre", "5 liter"]
    if any(k in title_lower for k in high_port_kw):
        knowledge["portability"] = "high"
        knowledge["traits"].add("portable")
    elif any(k in title_lower for k in low_port_kw):
        knowledge["portability"] = "low"

    # ── Perishability ─────────────────────────────────────────────────────────
    perishable_kw = ["fresh", "milk", "curd", "yogurt", "meat", "chicken",
                     "fish", "veg", "fruit", "bread", "paneer"]
    if any(k in title_lower for k in perishable_kw):
        knowledge["perishability"] = "high"
        knowledge["traits"].add("perishable")

    # ── Children ─────────────────────────────────────────────────────────────
    children_kw = ["kinder", "gems", "lollipop", "milk bikis",
                   "horlicks", "bournvita"]
    if any(k in title_lower for k in children_kw):
        knowledge["human_categories"].append("children_snack")
        knowledge["audience_fit"].append("children")
        knowledge["traits"].add("children_snack")

    # ── High-protein explicit boost ───────────────────────────────────────────
    high_protein_kw = ["20g protein", "25g protein", "30g protein", "high protein",
                       "protein rich", "protein packed"]
    if any(k in title_lower for k in high_protein_kw):
        knowledge["traits"].add("high_protein")

    # ── ready_to_eat trait ────────────────────────────────────────────────────
    no_cook_cats = {
        "sweet_snack", "savory_snack", "beverage", "hydration", "party_food",
        "children_snack", "snack", "ready_to_eat", "portable_food", "biscuit",
        "chips", "namkeen", "nuts", "juice", "water", "protein_bar", "snack_bar",
        "cereal", "instant_noodle", "nuts_specific", "granola",
    }
    if no_cook_cats.intersection(set(knowledge["human_categories"])):
        if "requires_cooking" not in knowledge["human_categories"]:
            knowledge["traits"].add("ready_to_eat")

    # ── 1. Find the first matched category that has a class mapping ──
    inferred_class = ""
    for cat in knowledge["human_categories"]:
        if cat in _CATEGORY_TO_CLASS:
            inferred_class = _CATEGORY_TO_CLASS[cat]
            break
    knowledge["product_class"] = inferred_class

    knowledge["traits"] = list(knowledge["traits"])
    knowledge["title"] = title
    return knowledge
