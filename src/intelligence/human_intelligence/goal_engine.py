"""
Goal Engine

Mission -> Goals -> Capabilities (critical / important / optional).
Capabilities here MUST exactly match keys in CAPABILITY_ALLOWED_TRAITS in human_relevance.py.
"""

from typing import Dict, List, Any

MISSION_GOALS: Dict[str, Dict[str, Any]] = {
    "weight_loss_journey": {
        "goals": ["fat_loss", "calorie_control", "protein_intake", "satiety", "hydration"],
        "capabilities": {
            "critical":  ["protein_source", "fiber_source", "hydration", "low_calorie_food"],
            "important": ["lean_protein", "oats", "fresh_produce", "healthy_fat"],
            "optional":  ["green_tea", "healthy_snack", "protein_bar", "superfood", "nuts_and_seeds"]
        }
    },
    "birthday_party": {
        "goals": ["celebration", "guest_satisfaction", "festive_atmosphere"],
        "capabilities": {
            # cake MANDATORY — simulation FAILS if unresolved
            "critical":  ["cake", "party_snack", "party_beverage"],
            "important": ["dessert", "savory_snack", "disposable_tableware"],
            "optional":  ["candle", "decoration", "ice_cream", "return_gift", "sweet_snack"]
        }
    },
    "train_journey_essentials": {
        "goals": ["portable_nutrition", "hydration", "convenience", "no_cooking", "no_refrigeration"],
        "capabilities": {
            "critical":  ["hydration", "portable_snack", "ready_to_eat_food"],
            "important": ["biscuit", "wet_wipes"],
            "optional":  ["mints", "sanitizer"]
        }
    },
    "monthly_grocery_refill": {
        "goals": ["household_replenishment", "staple_inventory", "cleaning_maintenance", "personal_care"],
        "capabilities": {
            "critical":  ["bulk_staple", "cooking_oil", "grain_or_flour",
                          "cleaning_supply", "personal_care_product"],
            "important": ["spice", "condiment", "dairy_or_alternative"],
            "optional":  ["beverage", "snack"]
        }
    },
    "weekly_grocery_shopping": {
        "goals": ["short_term_replenishment", "fresh_food_supply", "meal_prep"],
        "capabilities": {
            "critical":  ["fresh_produce", "dairy_or_alternative", "cooking_ingredient"],
            "important": ["snack", "beverage", "bakery_item"],
            "optional":  ["ready_to_eat_food", "dessert"]
        }
    },
    "healthy_lifestyle_start": {
        "goals": ["nutrition_improvement", "vitality", "clean_eating", "wellness"],
        "capabilities": {
            "critical":  ["healthy_food", "fresh_produce", "whole_grain"],
            "important": ["lean_protein", "healthy_fat", "oats"],
            "optional":  ["green_tea", "superfood", "nuts_and_seeds", "probiotic", "multivitamin"]
        }
    },
    "house_party": {
        "goals": ["entertaining_guests", "social_gathering", "snacking", "refreshments"],
        "capabilities": {
            "critical":  ["party_snack", "party_beverage", "savory_snack"],
            "important": ["sweet_snack", "disposable_tableware"],
            "optional":  ["dessert", "dip", "finger_food"]
        }
    },
    "chicken_biryani": {
        "goals": ["cooking_recipe", "flavorful_meal", "authentic_dish"],
        "capabilities": {
            # ALL critical must resolve — no fish, no substitution
            "critical":  ["chicken", "basmati_rice", "biryani_masala", "cooking_oil", "ghee"],
            "important": ["onion", "tomato", "ginger_garlic_paste", "yogurt", "mint", "coriander"],
            "optional":  ["saffron", "cashew"]
        }
    },
    # ── NEW MISSIONS ──────────────────────────────────────────────────────────
    "road_trip": {
        "goals": ["portable_nutrition", "hydration", "convenience",
                  "no_cooking", "long_duration_energy"],
        "capabilities": {
            "critical":  ["hydration", "portable_snack", "ready_to_eat_food"],
            "important": ["biscuit", "portable_food", "wet_wipes"],
            "optional":  ["mints", "sanitizer", "nuts_and_seeds", "healthy_snack"]
        }
    },
    "office_lunch": {
        "goals": ["work_productivity", "midday_nutrition", "convenience", "satiety"],
        "capabilities": {
            "critical":  ["protein_source", "whole_grain"],
            "important": ["fresh_produce", "dairy_or_alternative", "beverage"],
            "optional":  ["desk_snack", "healthy_snack", "morning_beverage", "nuts_and_seeds"]
        }
    },
    "family_breakfast": {
        "goals": ["morning_energy", "family_nutrition", "variety", "convenience"],
        "capabilities": {
            "critical":  ["breakfast_cereal", "dairy_or_alternative", "beverage"],
            "important": ["fresh_produce", "bakery_item", "protein_source"],
            "optional":  ["healthy_snack", "morning_beverage", "fruit_bowl"]
        }
    },
}

# ── HARD MISSION CONSTRAINTS ──────────────────────────────────────────────────
# These are enforced by the planner after capability resolution.
# MUST_HAVE: if ANY listed capability is unresolved → final_status = FAILED/PARTIAL
# MUST_NOT_HAVE: products with these tags/classes in cart → cart is invalid
MISSION_HARD_CONSTRAINTS: Dict[str, Dict[str, Any]] = {
    "birthday_party": {
        "must_have":     ["cake", "party_snack", "party_beverage"],
        "must_not_have_tags": ["raw_meat", "requires_cooking", "non_food",
                               "detox", "supplement", "pet_food"],
    },
    "train_journey_essentials": {
        "must_have":     ["hydration", "portable_snack"],
        "must_not_have_tags": ["raw_meat", "requires_cooking", "non_food",
                               "flammable", "pet_food"],
    },
    "road_trip": {
        "must_have":     ["hydration", "portable_snack"],
        "must_not_have_tags": ["raw_meat", "requires_cooking", "non_food",
                               "flammable", "pet_food"],
    },
    "weight_loss_journey": {
        "must_have":     ["protein_source", "fiber_source"],
        "must_not_have_tags": ["non_food", "pet_food"],
    },
    "healthy_lifestyle_start": {
        "must_have":     ["healthy_food", "whole_grain"],
        "must_not_have_tags": ["non_food", "pet_food"],
    },
    "monthly_grocery_refill": {
        "must_have":     ["bulk_staple", "cooking_oil"],
        "must_not_have_tags": ["non_food", "pet_food"],
    },
    "chicken_biryani": {
        "must_have":     ["chicken", "basmati_rice"],
        "must_not_have_tags": ["non_food", "pet_food", "fish", "seafood"],
    },
    "house_party": {
        "must_have":     ["party_snack", "party_beverage"],
        "must_not_have_tags": ["non_food", "pet_food"],
    },
    "office_lunch": {
        "must_have":     ["protein_source"],
        "must_not_have_tags": ["non_food", "pet_food"],
    },
    "family_breakfast": {
        "must_have":     ["breakfast_cereal", "beverage"],
        "must_not_have_tags": ["non_food", "pet_food"],
    },
}


def get_mission_goals(mission_id: str) -> Dict[str, Any]:
    """Returns goals + capabilities, or empty defaults."""
    return MISSION_GOALS.get(mission_id, {
        "goals": ["general_fulfillment"],
        "capabilities": {"critical": [], "important": [], "optional": []}
    })


def get_hard_constraints(mission_id: str) -> Dict[str, Any]:
    """Returns hard constraints for the mission, or empty defaults."""
    return MISSION_HARD_CONSTRAINTS.get(mission_id, {
        "must_have": [],
        "must_not_have_tags": [],
    })
