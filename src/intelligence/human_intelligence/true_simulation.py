"""
True Simulation Engine

Evaluates mission success probabilities using semantic logic rather than math.
Evaluates: Can guests eat? Can event happen?
"""

def simulate_mission_success(mission_id: str, cart_products: list, missing_critical: list, missing_important: list, all_product_knowledge: dict) -> dict:
    """
    Returns true semantic simulation metrics.
    """
    success_probability = 100
    failure_reasons = []
    improvement_actions = []
    
    cats_in_cart = set()
    for p in cart_products:
        kn = all_product_knowledge.get(p, {})
        cats_in_cart.update(kn.get("human_categories", []))
        cats_in_cart.update(kn.get("traits", []))
        
    # 1. Base Logic checks
    if "snack" not in cats_in_cart and "savory_snack" not in cats_in_cart and "sweet_snack" not in cats_in_cart and "meal" not in cats_in_cart and "ready_to_eat" not in cats_in_cart and "cooking_ingredient" not in cats_in_cart:
        success_probability -= 30
        failure_reasons.append("No food items available.")
        improvement_actions.append("Add snacks or meals.")
        
    if "beverage" not in cats_in_cart and "hydration" not in cats_in_cart:
        # Not all missions need beverages, but most social/travel do
        if mission_id in ["birthday_party", "house_party", "train_journey_essentials", "movie_night", "family_breakfast_setup"]:
            success_probability -= 20
            failure_reasons.append("Guests have nothing to drink.")
            improvement_actions.append("Add beverages or water.")
            
    # 2. Mission specific hard checks
    if mission_id == "birthday_party" and "cake" not in cats_in_cart and "dessert" not in cats_in_cart:
        success_probability -= 40
        failure_reasons.append("A birthday party cannot happen without a cake or dessert.")
        improvement_actions.append("Add a birthday cake.")
        
    if mission_id == "chicken_biryani" and ("chicken" not in cats_in_cart or "raw_meat" not in cats_in_cart):
        success_probability -= 50
        failure_reasons.append("Cannot cook Chicken Biryani without chicken.")
        improvement_actions.append("Add raw chicken.")
        
    if mission_id == "train_journey_essentials" and "requires_cooking" in cats_in_cart and "ready_to_eat" not in cats_in_cart:
        success_probability -= 40
        failure_reasons.append("Raw ingredients cannot be cooked on a train.")
        improvement_actions.append("Replace raw ingredients with ready-to-eat travel food.")
        
    # 3. Penalize based on semantic readiness engine outputs
    for mc in missing_critical:
        success_probability -= 15
        failure_reasons.append(f"Missing critical requirement: {mc.replace('_', ' ')}.")
        improvement_actions.append(f"Add items that provide {mc.replace('_', ' ')}.")
        
    for imp in missing_important:
        success_probability -= 5
        failure_reasons.append(f"Missing important feature: {imp.replace('_', ' ')}.")
        improvement_actions.append(f"Consider adding {imp.replace('_', ' ')}.")
        
    # Formatting
    success_probability = max(0, min(100, success_probability))
    
    # Deduplicate lists
    failure_reasons = list(set(failure_reasons))
    improvement_actions = list(set(improvement_actions))
    
    if success_probability > 90 and not failure_reasons:
        failure_reasons.append("No major issues detected.")
        improvement_actions.append("Cart is well optimized.")
        
    return {
        "success_probability": success_probability,
        "failure_reasons": failure_reasons,
        "improvement_actions": improvement_actions
    }
