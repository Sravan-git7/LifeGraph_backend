"""
Contradiction Engine

Detects fundamental conflicts between the mission/audience context and the product.
A contradiction means score = 0 regardless of tag matching.
"""

from typing import Tuple


def detect_contradiction(
    mission_id: str,
    capability: str,
    product_knowledge: dict
) -> Tuple[bool, str]:
    """
    Returns (is_contradiction, reason).
    Contradictions are hard blocks — the product is rejected entirely.
    """

    human_categories = product_knowledge.get("human_categories", [])
    traits           = product_knowledge.get("traits", [])
    all_attributes   = set(human_categories + list(traits))
    product_class    = product_knowledge.get("product_class", "")

    # ── 1. Non-food products never satisfy any food capability ─────────────────
    if "non_food" in all_attributes or "pet_food" in all_attributes:
        return True, "Non-food / pet product cannot satisfy any food capability"

    # ── Non-Food Keyword / Class Block ───────────────────────────────────────
    # Non-food products must never satisfy food capabilities.
    non_food_kws = [
        "pet food", "dog food", "cat food", "dog treat", "cat treat", "puppy food",
        "toy", "toys", "soft toy", "soft toys", "plush", "plush toys", "unicorn", "doll", "dolls",
        "cosmetics", "makeup", "cleaner", "cleaners", "detergent", "detergents", "dishwasher tablets",
        "camphor", "pooja products", "pooja product", "pooja", "agarbatti", "dhoop", "incense"
    ]
    is_non_food_item = (
        "non_food" in all_attributes or 
        "pet_food" in all_attributes or
        any(x in all_attributes for x in ("toy", "return_gift_toy", "cosmetics", "makeup", "cleaner", "cleaning_supply", "detergent", "camphor", "pooja_item", "personal_care")) or
        any(kw in product_knowledge.get("title", "").lower() for kw in non_food_kws)
    )
    if is_non_food_item:
        food_capabilities = {"sanitizer", "wet_wipes", "personal_care_product", "cleaning_supply", "return_gift", "return_gift_toy", "toy", "disposable_tableware", "candle", "balloon", "party_supply"}
        if capability not in food_capabilities:
            return True, "Non-food / pet / cleaning / toy / pooja product cannot satisfy food or beverage capability"
 
    # ── Party Beverage Block ──────────────────────────────────────────────────
    if capability in ("party_beverage", "party_drink", "birthday_drink", "hydration", "travel_hydration", "portable_hydration", "juice", "dessert"):
        title_lower = product_knowledge.get("title", "").lower()
        party_pollution_kws = [
            "horlicks", "bournvita", "complan", "pediasure", 
            "protein shakes", "protein shake", "meal shakes", "meal shake", 
            "weight loss drinks", "weight loss drink", "diet drinks", "diet drink", 
            "diet shake", "supplement shake", "protein powder", "ensure", "slim shake"
        ]
        if any(k in title_lower for k in party_pollution_kws):
            return True, "Health supplements, meal/protein shakes, and milk additives like Horlicks/Bournvita do not belong in party drinks or hydration"

    # ── Hydration Exclusions (Herbal / Medicinal) ───────────────────────────
    if capability in ("hydration", "travel_hydration", "portable_hydration"):
        title_lower = product_knowledge.get("title", "").lower()
        medicinal_kws = ["herbal juice", "giloy", "amla", "wheatgrass", "wheat grass", "aloe vera", "aloevera", "karela", "jamun", "parijat", "supplement", "medicinal", "immunity booster"]
        if any(k in title_lower for k in medicinal_kws) or "herbal_juice" in all_attributes:
            return True, "Herbal, medicinal, or supplement drinks cannot satisfy general hydration requirements"

    # ── Cake Decoration Block ────────────────────────────────────────────────
    if capability in ("cake", "birthday_cake", "dessert"):
        title_lower = product_knowledge.get("title", "").lower()
        cake_deco_kws = ["sprinkles", "cake decoration", "cake topper", "tutty fruity", "cake toppings", "sprinkle", "topping", "toppings", "choco chips combo", "tutty_fruity", "gel", "improver", "emulsifier", "stabilizer", "fondant"]
        if any(k in title_lower for k in cake_deco_kws):
            return True, "Cake decorations, sprinkles, gels, or toppings cannot satisfy the cake or dessert capability itself"

    # ── Healthy Snack Block ──────────────────────────────────────────────────
    if capability in ("healthy_snack", "diet_snack", "weight_loss_snack"):
        title_lower = product_knowledge.get("title", "").lower()
        pickle_kws = ["pickle", "achar", "achaar", "preserved food", "high sodium"]
        if any(k in title_lower for k in pickle_kws):
            return True, "High sodium pickles or preserved foods cannot satisfy healthy snack requirements"

    # ── Fresh Produce Block ──────────────────────────────────────────────────
    if capability in ("fresh_onion", "fresh_tomato", "fresh_produce", "onion", "tomato", "fresh_mint", "fresh_coriander", "fresh_ginger", "fresh_garlic", "ginger_garlic_paste"):
        title_lower = product_knowledge.get("title", "").lower()
        powder_kws = ["onion powder", "garlic powder", "seasoning mix", "seasoning", "masala powder", "masala", "powder", "ketchup", "sauces", "sauce", "paste", "puree"]
        if any(k in title_lower for k in powder_kws):
            return True, "Processed powders, seasonings, ketchups, or sauces cannot satisfy fresh produce or fresh paste capabilities"

    # ── Travel Block ─────────────────────────────────────────────────────────
    if mission_id in ("train_journey_essentials", "road_trip") or capability in ("portable_food", "travel_food", "ready_to_eat", "ready_to_eat_food", "portable_snack"):
        title_lower = product_knowledge.get("title", "").lower()
        # Block raw meats/poultry/fish
        if any(x in all_attributes for x in ("raw_meat", "chicken", "mutton", "fish", "seafood")) or "raw" in title_lower:
            if any(x in title_lower for x in ("chicken", "fish", "meat", "mutton", "egg", "raw fish", "raw chicken", "raw meat")):
                if "bar" not in title_lower and "chips" not in title_lower and "biscuit" not in title_lower:
                    return True, "Raw/fresh meat, chicken, or fish is not suitable for travel"
        # Block jars, spreads, syrups
        travel_blocked_kws = [
            "peanut butter jar", "peanut butter jars", "peanut butter", 
            "jam jar", "jam jars", "honey jar", "honey jars", 
            "spread", "spreads", "syrup", "syrups", "sauce", "pickle", "chutney"
        ]
        if any(k in title_lower for k in travel_blocked_kws):
            return True, "Spreads, syrups, and jars of honey/jam/peanut butter are not ready-to-eat travel foods"

    # ── Grocery Essentials Block ─────────────────────────────────────────────
    if capability in ("condiment", "essential_grocery", "bulk_staple", "cooking_ingredient", "staple", "cooking_oil", "grain_or_flour"):
        title_lower = product_knowledge.get("title", "").lower()
        grocery_nonsense_kws = ["chocolate syrup", "dessert syrup", "cake syrup", "hershey"]
        if any(k in title_lower for k in grocery_nonsense_kws):
            return True, "Chocolate or sweet dessert syrups are not basic grocery essentials or cooking ingredients/condiments"

    # ── Masala Chips Block ──
    if capability in ("spice", "cooking_spice", "masala", "cooking_ingredient", "biryani_masala", "garam_masala", "meat_masala"):
        if any(c in all_attributes for c in ("chips", "popcorn", "namkeen", "biscuit", "cookie", "savory_snack", "sweet_snack", "snack")):
            return True, "Ready-to-eat snack cannot satisfy spice or cooking ingredient capabilities"

    # ── 2. Mission-level contradictions ───────────────────────────────────────

    if mission_id == "weight_loss_journey":
        if "chocolate_bar" in all_attributes or "chocolate_syrup" in all_attributes:
            return True, "Chocolate dessert contradicts weight loss goal"
        if "junk_food" in all_attributes or "fried" in all_attributes:
            return True, "Junk/fried food contradicts weight loss goal"
        if "processed_food" in all_attributes or "high_sugar" in all_attributes or product_knowledge.get("healthiness") == "low":
            return True, "Unhealthy / processed / high sugar food contradicts weight loss goal"
        # Honey/sweetener block for nutrition capabilities
        if capability in ("protein_source", "fiber_source", "lean_protein", "low_calorie_food", "whole_grain"):
            if "honey" in product_knowledge.get("title", "").lower() or "honey" in all_attributes:
                return True, "Honey is a high-sugar sweetener and does not satisfy protein, fiber, or calorie control capabilities"
        # Detox tea is a common misleading product — not a real protein/fiber source
        if "detox" in all_attributes and capability in ("protein_source", "fiber_source",
                                                         "lean_protein", "low_calorie_food"):
            return True, "Detox tea does not satisfy a nutrition capability"

    if mission_id == "healthy_lifestyle_start":
        if "processed_food" in all_attributes or "high_sugar" in all_attributes or product_knowledge.get("healthiness") == "low":
            return True, "Directly contradicts healthy lifestyle (processed/high sugar/unhealthy)"

    if mission_id in ("train_journey_essentials", "road_trip"):
        if "requires_cooking" in all_attributes:
            return True, "Cannot cook on a journey"
        if "raw_meat" in all_attributes or "raw" in all_attributes:
            return True, "Raw/perishable food is unsafe on a journey"
        if "flammable" in all_attributes:
            return True, "Flammable item forbidden on a journey"
        # Block all meat, poultry, fish, seafood, curry mixes, pastes, and cooking ingredients
        if any(x in all_attributes for x in ("fish", "seafood", "raw_meat", "chicken", "mutton", "cooking_ingredient", "spice", "spice_mix")):
            return True, "Meat, fish, seafood, and cooking ingredients are not suitable for travel journeys"
        # Travel hygiene/wipe/sanitizer needs should not be fulfilled by toothpaste, toothbrush, shampoo, soap bars, etc.
        if capability in ("wet_wipes", "sanitizer", "personal_care_product") and \
           any(x in all_attributes for x in ("dental_care", "toothpaste_brush", "shampoo", "soap_bar", "soap", "cleaning_supply")):
            return True, "Product is not appropriate for on-the-go travel hygiene or sanitization"

    if mission_id in ("birthday_party", "house_party"):
        # Cooking ingredients & raw ingredients don't belong at a party
        if capability in ("cake", "dessert", "party_snack", "party_beverage",
                          "savory_snack", "sweet_snack"):
            if "cooking_ingredient" in all_attributes and \
               "party_food" not in all_attributes and \
               "dessert" not in all_attributes:
                return True, "A cooking ingredient is not a party food"
        if "flammable" in all_attributes or "religious_item" in all_attributes:
            return True, "Flammable/religious item inappropriate at a party"
        if "pet_food" in all_attributes or "cleaning_supply" in all_attributes:
            return True, "Irrelevant to a human party"
        # No health products, detox teas, or medicinal/electrolyte drinks at a party
        if any(x in all_attributes for x in ("detox", "health_supplement", "herbal_juice", "electrolyte_drink", "baby_food")):
            return True, "Health supplements, herbal juices, and baby foods do not belong at a party"

    if mission_id == "office_lunch":
        if "requires_cooking" in all_attributes:
            return True, "Cannot cook raw ingredients for office lunch"
        if "raw_meat" in all_attributes:
            return True, "Raw meat is inappropriate for office lunch"

    if mission_id in ("monthly_grocery_refill", "weekly_grocery_shopping"):
        if "flammable" in all_attributes or "religious_item" in all_attributes:
            return True, "Flammable/religious item not a grocery staple"

    # Breakfast context check: no heavy curries, gravies, noodles, or fried papads
    if mission_id in ("family_breakfast", "weight_loss_journey", "healthy_lifestyle_start") and capability in ("protein_source", "fiber_source", "lean_protein", "low_calorie_food", "oats", "breakfast_cereal", "dairy_or_alternative"):
        if any(x in all_attributes for x in ("ready_to_eat_meal", "curry", "gravy", "biryani", "noodle", "papad", "spices")):
            return True, "Curries, gravies, noodles, and fried papads are not breakfast foods"
        # Block cornflakes / Chocos for breakfast capabilities in health missions
        title_norm = product_knowledge.get("title", "").lower().replace(" ", "")
        if any(x in title_norm for x in ("cornflake", "cornflakes", "chocos")):
            return True, "Processed sweet cereals do not satisfy healthy breakfast capabilities"

    # ── 3. Capability-level contradictions ────────────────────────────────────

    if capability == "hydration":
        if "dehydrating" in all_attributes or "salty" in all_attributes:
            return True, "Opposite of hydration"
        # Tea/coffee are NOT hydration sources (they require brewing, not portable)
        if "hot_beverage" in all_attributes and \
           "hydration" not in all_attributes and \
           "water" not in all_attributes:
            return True, "Hot brewed beverages are not portable hydration sources"

    if capability in ("cooking_ingredient", "condiment", "bulk_staple"):
        # Chocolate syrup is a dessert topping, not a cooking condiment/ingredient
        if "chocolate_syrup" in all_attributes or "chocolate_bar" in all_attributes or "chocolate" in product_knowledge.get("title", "").lower():
            return True, "Chocolate products are not basic cooking ingredients, condiments, or staples"

    if capability in ("protein_source", "lean_protein"):
        if "detox" in all_attributes:
            return True, "Detox products do not provide meaningful protein"
        if "tea" in all_attributes and "protein" not in all_attributes:
            return True, "Tea does not satisfy protein_source capability"

    if capability == "fiber_source":
        if "tea" in all_attributes and "high_fiber" not in all_attributes:
            return True, "Tea does not satisfy fiber_source capability"
        if "detox" in all_attributes and "high_fiber" not in all_attributes:
            return True, "Detox supplement does not satisfy fiber_source capability"

    if capability in ("chicken", "raw_chicken", "biryani_chicken"):
        title_lower = product_knowledge.get("title", "").lower()
        processed_chicken_kws = ["patty", "patties", "nugget", "nuggets", "tikki", "kabab", "kebab", "frozen", "processed chicken"]
        if any(k in title_lower for k in processed_chicken_kws):
            return True, "Processed frozen snacks or patties cannot satisfy raw/cooking chicken requirements"
        # For chicken_biryani, ONLY actual chicken qualifies — not fish, not mutton
        if "fish" in all_attributes or "seafood" in all_attributes:
            return True, "Fish/seafood cannot substitute for chicken in biryani"
        if "mutton" in all_attributes:
            return True, "Mutton cannot substitute for chicken in biryani"
        # For chicken_biryani, we need actual chicken meat.
        # We strictly block products where chicken is only a flavor (like instant noodles) or seasonings.
        if mission_id == "chicken_biryani":
            if product_class not in ("raw_chicken", "cooked_chicken"):
                return True, "Product is not actual chicken meat suitable for Biryani"

    if capability == "fresh_produce":
        if mission_id == "chicken_biryani" and ("ginger" in all_attributes or "fresh_ginger" in all_attributes):
            return True, "Ginger is not an appropriate general fresh produce fallback in Biryani"

    if capability == "basmati_rice":
        # Only basmati qualifies, not generic rice for biryani
        if "basmati_rice" not in all_attributes and "rice" in all_attributes:
            return True, "Generic rice does not qualify as basmati for biryani"

    if capability == "yogurt":
        # Chips/snacks with 'dahi' in name are NOT actual yogurt for cooking
        if "chips" in all_attributes or "savory_snack" in all_attributes or \
           "namkeen" in all_attributes:
            return True, "Flavoured snack is not actual yogurt for cooking"
        # Ghee is made from curd but is NOT yogurt — different ingredient entirely
        if "ghee" in all_attributes or "cooking_fat" in all_attributes:
            return True, "Ghee is a clarified butter, not yogurt — different ingredient"

    if capability in ("ginger_garlic_paste", "onion", "tomato"):
        title_lower = product_knowledge.get("title", "").lower()
        if "powder" in title_lower or "ketchup" in title_lower:
            return True, "Processed powder or ketchup cannot satisfy fresh produce or fresh paste capabilities"
        # Spice mixes / masala powders claiming these flavours are NOT the fresh ingredient
        if "detox" in all_attributes:
            return True, "Detox product is not a cooking ingredient"
        # 'No Onion No Garlic' products must not satisfy onion/garlic capabilities
        if capability == "onion" and "onion" not in all_attributes:
            return True, "Product does not contain actual onion (may be onion-free)"
        if capability == "tomato" and "tomato" not in all_attributes:
            return True, "Product does not contain actual tomato"

    if capability == "condiment":
        # Chocolate syrup is a dessert topping, not a cooking condiment
        if "chocolate_syrup" in all_attributes or "chocolate_bar" in all_attributes:
            return True, "Chocolate products are not cooking condiments"
        # Snacks/beverages are not condiments
        if "soft_drink" in all_attributes or "candy" in all_attributes:
            return True, "Beverage/sweet is not a cooking condiment"

    if capability == "cooking_oil":
        # Millet mixes, oats, and meal preparations are not cooking oil
        if "cooking_oil" not in all_attributes:
            return True, "Not a cooking oil product"

    if capability == "bulk_staple":
        # Papads, fryums, wafers — fried snacks — are not bulk staples
        if "papad" in all_attributes or "cooking_ingredient" in all_attributes:
            if "staple" not in all_attributes and "grain" not in all_attributes \
               and "lentil" not in all_attributes and "legume" not in all_attributes:
                return True, "Papad/fryum is not a household bulk staple"

    if capability == "portable_food":
        if "requires_cooking" in all_attributes or "raw_meat" in all_attributes:
            return True, "Requires cooking — not portable food"

    if capability == "cake":
        # Cake mix, cake powder, fondant, candles etc. are NOT actual cake
        if "cooking_ingredient" in all_attributes and \
           "cake" not in all_attributes and \
           "birthday_cake" not in all_attributes:
            return True, "Cake ingredient/accessory is not an actual cake"

    return False, ""
