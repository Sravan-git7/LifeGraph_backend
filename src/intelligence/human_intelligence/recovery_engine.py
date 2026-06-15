"""
Capability Recovery Engine

Attempts to recover missing capabilities by finding acceptable fallback capabilities.
Only recoveries within the same semantic domain are allowed — no cross-domain substitutions.
"""

from typing import Dict, Any, List
from intelligence.human_intelligence.capability_resolver import resolve_capability

# Recovery Map: capability -> ordered list of fallback capability keys to try
# The fallback capabilities are looked up in CAPABILITY_ALLOWED_TRAITS, so they
# must exist there. Only semantically valid substitutions allowed.
RECOVERY_MAP: Dict[str, List[str]] = {
    # Recipe ingredients
    "chicken":           ["chicken"],             # No cross-domain fallback; cannot use fish
    "basmati_rice":      ["basmati_rice", "grain_or_flour"],   # long grain rice is acceptable
    "biryani_masala":    ["biryani_masala", "garam_masala", "spice"],   # spice mix fallback
    "cooking_oil":       ["cooking_oil"],
    "ghee":              ["ghee", "cooking_oil"],  # ghee and oil are interchangeable for recipe
    "ginger_garlic_paste": ["ginger_garlic_paste", "condiment"],
    "yogurt":            ["yogurt", "dairy_or_alternative"],
    "mint":              ["mint", "fresh_produce"],
    "coriander":         ["coriander", "fresh_produce"],
    "onion":             ["onion", "fresh_produce"],
    "tomato":            ["tomato", "fresh_produce"],

    # Hydration / Party
    "hydration":         ["hydration", "electrolyte_drink", "juice"],
    "party_beverage":    ["party_beverage", "juice", "beverage"],
    "party_snack":       ["party_snack", "savory_snack", "snack"],
    "dessert":           ["dessert", "cake", "ice_cream"],
    "cake":              ["cake", "dessert", "ice_cream"],     # cake is ideal; dessert/ice cream acceptable

    # Weight loss
    "protein_source":    ["protein_source", "lean_protein"],
    "fiber_source":      ["fiber_source", "oats", "healthy_food"],
    "low_calorie_food":  ["low_calorie_food", "healthy_food", "fresh_produce"],
    "healthy_snack":     ["healthy_snack", "nuts_and_seeds"],

    # Train journey
    "portable_snack":    ["portable_snack", "biscuit", "snack"],
    "ready_to_eat_food": ["ready_to_eat_food", "portable_snack", "biscuit"],
    "portable_food":     ["portable_food", "portable_snack", "biscuit"],
    "wet_wipes":         ["wet_wipes", "sanitizer", "personal_care_product"],
    "sanitizer":         ["sanitizer", "soap"],
    "biscuit":           ["biscuit", "portable_snack"],

    # Grocery
    "bulk_staple":       ["bulk_staple", "grain_or_flour"],
    "grain_or_flour":    ["grain_or_flour", "bulk_staple"],
    "cleaning_supply":   ["cleaning_supply"],
    "personal_care_product": ["personal_care_product"],
    "spice":             ["spice", "biryani_masala", "garam_masala"],
    "dairy_or_alternative": ["dairy_or_alternative"],

    # Lifestyle
    "healthy_food":      ["healthy_food", "fresh_produce", "oats"],
    "fresh_produce":     ["fresh_produce", "healthy_food"],
    "whole_grain":       ["whole_grain", "oats"],
    "lean_protein":      ["lean_protein", "protein_source"],
}


def recover_capabilities(
    mission_id: str,
    target_capabilities: List[str],
    all_products: dict,
    audience: List[str],
    planning_mode: str = "standard"
) -> Dict[str, Any]:
    """
    Attempts to resolve all target capabilities.
    If a capability fails, tries fallbacks from RECOVERY_MAP.
    Returns:
    {
        "resolved_capabilities": dict,  # cap -> resolution result
        "recovered_capabilities": dict,  # cap -> resolution result (via fallback)
        "unrecoverable_capabilities": list
    }
    """
    resolved_capabilities   = {}
    recovered_capabilities  = {}
    unrecoverable_capabilities = []

    for cap in target_capabilities:
        # Primary attempt
        res = resolve_capability(mission_id, cap, all_products, audience, planning_mode)
        if res["primary_candidate"] is not None:
            resolved_capabilities[cap] = res
            continue

        # Fallback attempts
        fallbacks = RECOVERY_MAP.get(cap, [])
        recovered = False
        for fallback_cap in fallbacks:
            if fallback_cap == cap:
                continue  # skip — already failed the primary
            fallback_res = resolve_capability(mission_id, fallback_cap, all_products, audience, planning_mode)
            if fallback_res["primary_candidate"] is not None:
                fallback_res["original_capability"] = cap
                fallback_res["recovery_path"]       = f"{cap} -> {fallback_cap}"
                recovered_capabilities[cap]          = fallback_res
                recovered = True
                break

        if not recovered:
            unrecoverable_capabilities.append(cap)

    return {
        "resolved_capabilities":    resolved_capabilities,
        "recovered_capabilities":   recovered_capabilities,
        "unrecoverable_capabilities": unrecoverable_capabilities,
    }
