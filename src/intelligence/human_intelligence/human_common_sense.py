"""
Human Common-Sense Engine

Implements hard exclusions during candidate scoring (e.g. no cookies on weight loss),
and mandatory checks on the built cart (e.g. Biryani must contain rice, chicken, and masala).
"""

from typing import Dict, List, Tuple, Any

# Exclusions mapping
def check_common_sense_exclusion(mission_id: str, capability: str, product_knowledge: dict) -> Tuple[bool, str]:
    """
    Checks if a product violates hard common-sense exclusions for a given mission.
    Returns (is_excluded, reason).
    """
    title_lower = product_knowledge.get("title", "").lower()
    pclass = product_knowledge.get("product_class", "")
    all_tags = set(product_knowledge.get("human_categories", [])) | set(product_knowledge.get("traits", []))
    
    # --- Non-food capability vs food product check
    non_food_caps = {"decoration", "candle", "disposable_tableware", "wet_wipes", "sanitizer"}
    if capability in non_food_caps:
        food_tags = {"chicken", "rice", "curd", "dairy", "snack", "beverage", "chocolate_bar", "sweet_snack", "savory_snack", "indian_sweet", "nuts", "seeds", "oats", "cereal", "fruit", "vegetable", "dessert"}
        if all_tags & food_tags:
            return True, f"Food product cannot be used for non-food capability '{capability}'."

    # --- Weight Loss / Healthy Lifestyle
    if mission_id in ["weight_loss_journey", "healthy_lifestyle_start"]:
        # No cookies
        if pclass == "cookie_snack" or "cookie" in title_lower or "oreo" in title_lower:
            return True, "Cookies are not allowed in weight loss or healthy lifestyle plans."
        # No candy
        if pclass in ["candy_lollipop", "indian_sweet_mithai"] or any(k in title_lower for k in ["candy", "lollipop", "toffee", "gummy", "petha", "gujia", "gujiya", "ladoo", "laddoo", "ladoos", "laddoos", "halwa", "barfi", "peda", "modak", "rasgulla", "gulab jamun", "jalebi"]):
            return True, "Sweets and candies are not allowed in weight loss or healthy lifestyle plans."
        # No sugary biscuits
        if pclass == "biscuit_cream" or any(k in title_lower for k in ["cream biscuit", "creme biscuit", "bourbon"]):
            return True, "Sugary cream biscuits are not allowed in weight loss plans."
        # No instant iced tea or sugary drink mixes
        if "iced tea" in title_lower or "instant tea" in title_lower or "nestea" in title_lower:
            return True, "Instant iced tea/sugary tea mixes are not allowed in weight loss or healthy lifestyle plans."
            
    # --- Train Journey / Road Trip
    if mission_id in ["train_journey_essentials", "road_trip"]:
        # No raw meat
        if pclass in ["raw_chicken", "raw_mutton", "raw_fish"] or "raw_meat" in all_tags or "raw chicken" in title_lower:
            return True, "Raw meat is not allowed on a travel journey."
        # No cooking oil
        if pclass in ["edible_oil", "olive_oil", "mustard_oil", "coconut_oil"] or "cooking_oil" in all_tags or "cooking oil" in title_lower:
            return True, "Cooking oil is not allowed on a travel journey."
        # No flour
        if pclass in ["atta_flour", "maida_flour"] or "flour" in all_tags or "atta" in title_lower:
            return True, "Raw flour is not allowed on a travel journey."
        # No cake mix
        if "cake mix" in title_lower or "baking mix" in title_lower:
            return True, "Cake mixes and baking aids are not allowed on a travel journey."
        # No raw cooking required items
        if "requires_cooking" in all_tags:
            return True, "Items requiring raw cooking are not allowed on a travel journey."
        # No raw items or bulk items
        if "raw" in title_lower and "candy" not in title_lower and "sugar" not in title_lower:
            return True, "Raw ingredients are not allowed on a travel journey."
        if any(k in title_lower for k in ["1kg", "2kg", "5kg", "10kg", "1 kg", "2 kg", "5 kg", "10 kg", "bulk"]):
            return True, "Bulk packaging is not suitable for a travel journey."

    # --- Chicken Biryani
    if mission_id == "chicken_biryani":
        # No ketchup or chili sauce as tomato
        if any(k in title_lower for k in ["ketchup", "sauce", "chili", "chilly"]):
            return True, "Ketchup or sauce cannot be used as tomato in Chicken Biryani."
        # Yogurt must not be sweet/flavored
        if any(k in title_lower for k in ["yogurt", "yoghurt", "curd", "dahi"]):
            if any(flavor in title_lower for flavor in ["strawberry", "mango", "blueberry", "vanilla", "fruit", "pineapple", "chocolate", "sweet"]):
                return True, "Flavored yogurt/curd is not allowed in Chicken Biryani."
        # No candy or mouth fresheners for mint
        if any(k in title_lower for k in ["mint candy", "mints", "mouth freshener", "lozenges", "chewing gum", "sugar free mint"]):
            return True, "Candies and mouth fresheners cannot be used as mint in Chicken Biryani."
        # No snacks, biscuits, cookies, chips, noodles, popcorn, namkeen in Chicken Biryani
        if pclass in ["biscuit_plain", "biscuit_cream", "cookie_snack", "potato_chips", "multigrain_chips", "popcorn_snack", "namkeen_bhujia", "instant_noodle"] or any(k in title_lower for k in ["biscuit", "cookie", "chips", "popcorn", "namkeen", "noodle"]):
            return True, "Snacks, biscuits, and chips are not allowed in Chicken Biryani."
            
    return False, ""


def verify_cart_common_sense(mission_id: str, cart_products: List[dict]) -> Tuple[bool, List[str]]:
    """
    Checks if the finalized cart contains all mandatory common-sense items.
    Returns (passed, list_of_errors).
    """
    errors = []
    
    # Track classes present in cart
    classes_in_cart = {cp.get("knowledge", {}).get("product_class", "") for cp in cart_products}
    
    # --- Birthday Party
    if mission_id == "birthday_party":
        # Must contain dessert
        has_dessert = any(c in classes_in_cart for c in ["birthday_cake_product", "pastry_muffin", "ice_cream_tub", "indian_sweet_mithai"])
        if not has_dessert:
            errors.append("Birthday party cart must contain a dessert or cake.")
            
        # Must contain snacks
        has_snacks = any(c in classes_in_cart for c in ["potato_chips", "multigrain_chips", "popcorn_snack", "namkeen_bhujia", "biscuit_plain", "biscuit_cream"])
        if not has_snacks:
            errors.append("Birthday party cart must contain party snacks.")
            
        # Must contain drinks
        has_drinks = any(c in classes_in_cart for c in ["soft_drink_cola", "fruit_juice", "electrolyte_drink"])
        if not has_drinks:
            errors.append("Birthday party cart must contain drinks/beverages.")
            
    # --- Chicken Biryani
    elif mission_id == "chicken_biryani":
        # Must contain rice
        has_rice = "basmati_rice" in classes_in_cart
        if not has_rice:
            errors.append("Chicken Biryani recipe must contain basmati rice.")
            
        # Must contain chicken
        has_chicken = any(c in classes_in_cart for c in ["raw_chicken", "cooked_chicken"])
        if not has_chicken:
            errors.append("Chicken Biryani recipe must contain chicken.")
            
        # Must contain masala/spices
        has_masala = any(c in classes_in_cart for c in ["biryani_masala", "garam_masala", "spice_mix"])
        if not has_masala:
            errors.append("Chicken Biryani recipe must contain biryani masala/spices.")
            
    return len(errors) == 0, errors
