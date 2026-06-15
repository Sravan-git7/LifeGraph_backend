"""
Human Plan Engine

Defines and generates structured plans with stages, descriptions, and objectives (capabilities)
before product resolution begins.
"""

from typing import Dict, List, Any

# Structured human plans for all 10 missions
MISSION_PLANS: Dict[str, Dict[str, Any]] = {
    "weight_loss_journey": {
        "goal": "lose_weight",
        "plan": [
            {
                "stage": "breakfast",
                "description": "High-protein and fiber-rich breakfast options to maintain morning satiety.",
                "objectives": ["protein_source", "fiber_source", "oats"]
            },
            {
                "stage": "lunch",
                "description": "A balanced, calorie-controlled midday meal.",
                "objectives": ["lean_protein", "fresh_produce"]
            },
            {
                "stage": "snacking",
                "description": "Healthy, calorie-controlled snacks to avoid cravings.",
                "objectives": ["healthy_snack", "healthy_fat", "protein_bar", "nuts_and_seeds"]
            },
            {
                "stage": "hydration",
                "description": "Sufficient calorie-free hydration and wellness supplements.",
                "objectives": ["hydration", "green_tea", "superfood", "probiotic", "multivitamin", "low_calorie_food"]
            }
        ]
    },
    "birthday_party": {
        "goal": "host_party",
        "plan": [
            {
                "stage": "main_attraction",
                "description": "The centerpieces of the party: cake, candles, and decorations.",
                "objectives": ["cake", "candle", "decoration"]
            },
            {
                "stage": "snacks",
                "description": "Kid-friendly snacks and treats.",
                "objectives": ["party_snack", "savory_snack", "sweet_snack"]
            },
            {
                "stage": "drinks",
                "description": "Refreshing party beverages and ice creams.",
                "objectives": ["party_beverage", "ice_cream", "dessert"]
            },
            {
                "stage": "tableware_and_gifts",
                "description": "Disposable tableware and return gifts for the young guests.",
                "objectives": ["disposable_tableware", "return_gift"]
            }
        ]
    },
    "train_journey_essentials": {
        "goal": "comfortable_travel",
        "plan": [
            {
                "stage": "travel_food",
                "description": "Convenient, portable, and ready-to-eat travel meals and snacks.",
                "objectives": ["portable_snack", "ready_to_eat_food", "biscuit", "portable_food"]
            },
            {
                "stage": "travel_hydration",
                "description": "Sufficient bottled or packed hydration.",
                "objectives": ["hydration"]
            },
            {
                "stage": "travel_hygiene",
                "description": "Hygiene and sanitization essentials for the journey.",
                "objectives": ["wet_wipes", "sanitizer", "mints"]
            }
        ]
    },
    "monthly_grocery_refill": {
        "goal": "household_replenishment",
        "plan": [
            {
                "stage": "pantry_staples",
                "description": "Bulk staples, grains, flours, and cooking oils.",
                "objectives": ["bulk_staple", "cooking_oil", "grain_or_flour"]
            },
            {
                "stage": "dairy_and_fresh",
                "description": "Dairy essentials, curd, and fresh produce fallbacks.",
                "objectives": ["dairy_or_alternative", "fresh_produce_grocery"]
            },
            {
                "stage": "herbs_and_spices",
                "description": "Cooking spices, condiments, and other key ingredients.",
                "objectives": ["spice", "condiment", "cooking_ingredient"]
            },
            {
                "stage": "beverages_and_snacks",
                "description": "Daily beverages (tea/coffee) and shelf-stable snacks.",
                "objectives": ["beverage", "snack"]
            },
            {
                "stage": "household_and_personal",
                "description": "Household cleaners, detergents, and personal care products.",
                "objectives": ["cleaning_supply", "personal_care_product", "household_essential"]
            }
        ]
    },
    "weekly_grocery_shopping": {
        "goal": "short_term_replenishment",
        "plan": [
            {
                "stage": "fresh_pantry",
                "description": "Fresh vegetables, fruits, dairy, and bakery items.",
                "objectives": ["fresh_produce", "dairy_or_alternative", "bakery_item"]
            },
            {
                "stage": "cooking_needs",
                "description": "Spices and other cooking ingredients.",
                "objectives": ["cooking_ingredient"]
            },
            {
                "stage": "beverages_and_snacks",
                "description": "Snacks, ready-to-eat foods, and drinks.",
                "objectives": ["snack", "beverage", "ready_to_eat_food", "dessert"]
            }
        ]
    },
    "healthy_lifestyle_start": {
        "goal": "nutrition_improvement",
        "plan": [
            {
                "stage": "nutrition_foundation",
                "description": "Whole grains, fresh produce, and baseline healthy foods.",
                "objectives": ["healthy_food", "fresh_produce", "whole_grain"]
            },
            {
                "stage": "proteins_and_fats",
                "description": "Lean proteins, healthy fats, oats, and legumes.",
                "objectives": ["lean_protein", "healthy_fat", "oats", "dal_or_legume"]
            },
            {
                "stage": "daily_wellness",
                "description": "Green tea, wellness seeds, probiotics, and multivitamins.",
                "objectives": ["green_tea", "superfood", "nuts_and_seeds", "probiotic", "multivitamin"]
            }
        ]
    },
    "house_party": {
        "goal": "entertaining_guests",
        "plan": [
            {
                "stage": "snacks_and_food",
                "description": "A variety of party snacks, chips, popcorn, finger foods, and dips.",
                "objectives": ["party_snack", "savory_snack", "sweet_snack", "finger_food", "dip"]
            },
            {
                "stage": "beverages_and_desserts",
                "description": "Refreshing party beverages and sweet desserts.",
                "objectives": ["party_beverage", "dessert"]
            },
            {
                "stage": "tableware",
                "description": "Disposable plates, cups, and napkins.",
                "objectives": ["disposable_tableware"]
            }
        ]
    },
    "chicken_biryani": {
        "goal": "cooking_recipe",
        "plan": [
            {
                "stage": "base_ingredients",
                "description": "The primary ingredients: fresh chicken and premium basmati rice.",
                "objectives": ["chicken", "basmati_rice"]
            },
            {
                "stage": "cooking_fats",
                "description": "Desi ghee and cooking oils for authentic flavor.",
                "objectives": ["cooking_oil", "ghee", "oil_or_ghee"]
            },
            {
                "stage": "spices_and_masalas",
                "description": "Biryani masala, spices, and premium saffron.",
                "objectives": ["biryani_masala", "spice", "cooking_ingredient", "saffron"]
            },
            {
                "stage": "aromatics_and_herbs",
                "description": "Ginger garlic paste, fresh onions, tomatoes, mint, and coriander.",
                "objectives": ["ginger_garlic_paste", "onion", "tomato", "mint", "coriander", "kewra_water"]
            },
            {
                "stage": "dairy_and_garnish",
                "description": "Yogurt for marination, and premium cashews/raisins for garnish.",
                "objectives": ["yogurt", "cashew", "raisin"]
            }
        ]
    },
    "road_trip": {
        "goal": "comfortable_travel",
        "plan": [
            {
                "stage": "road_hydration",
                "description": "Sufficient hydration for long durations.",
                "objectives": ["hydration"]
            },
            {
                "stage": "road_snacks",
                "description": "Ready-to-eat biscuits, chips, protein bars, and nuts.",
                "objectives": ["portable_snack", "ready_to_eat_food", "biscuit", "portable_food", "healthy_snack", "nuts_and_seeds"]
            },
            {
                "stage": "travel_hygiene",
                "description": "Hygiene wipes, hand sanitizers, and mouth freshening mints.",
                "objectives": ["wet_wipes", "sanitizer", "mints"]
            }
        ]
    },
    "office_lunch": {
        "goal": "midday_nutrition",
        "plan": [
            {
                "stage": "midday_meal",
                "description": "Satiating, high-protein meal options suitable for work.",
                "objectives": ["protein_source", "whole_grain", "sandwich_ingredient", "portable_meal"]
            },
            {
                "stage": "lunch_beverage",
                "description": "Office beverages and teas.",
                "objectives": ["beverage", "morning_beverage"]
            },
            {
                "stage": "office_snacks",
                "description": "Healthy snacks, nuts, and seed mixes for the desk.",
                "objectives": ["desk_snack", "healthy_snack", "nuts_and_seeds", "fruit_bowl"]
            },
            {
                "stage": "dairy_or_fresh",
                "description": "Dairy and fresh produce supplements.",
                "objectives": ["fresh_produce", "dairy_or_alternative"]
            }
        ]
    },
    "family_breakfast": {
        "goal": "morning_energy",
        "plan": [
            {
                "stage": "breakfast_main",
                "description": "Cereals, breads, proteins, and breakfast spreads.",
                "objectives": ["breakfast_cereal", "bakery_item", "protein_source", "sandwich_ingredient"]
            },
            {
                "stage": "breakfast_beverage",
                "description": "Teas, coffees, and morning juices.",
                "objectives": ["beverage", "morning_beverage"]
            },
            {
                "stage": "fresh_garnish",
                "description": "Fruits and fresh produce.",
                "objectives": ["fresh_produce", "fruit_bowl"]
            },
            {
                "stage": "healthy_snack",
                "description": "Nutritious snacking options.",
                "objectives": ["healthy_snack"]
            },
            {
                "stage": "dairy",
                "description": "Milk, cheese, and yogurt.",
                "objectives": ["dairy_or_alternative"]
            }
        ]
    }
}


def generate_human_plan(mission_id: str, target_capabilities: List[str]) -> Dict[str, Any]:
    """
    Generates a structured plan template for a mission,
    retaining only the active target capabilities.
    """
    default_plan = {
        "goal": "fulfillment",
        "plan": [
            {
                "stage": "essentials",
                "description": "General requirement fulfillment.",
                "objectives": list(target_capabilities)
            }
        ]
    }
    
    plan_template = MISSION_PLANS.get(mission_id)
    if not plan_template:
        return default_plan
        
    active_target_set = set(target_capabilities)
    filtered_stages = []
    
    for stage in plan_template["plan"]:
        filtered_objectives = [obj for obj in stage["objectives"] if obj in active_target_set]
        if filtered_objectives:
            filtered_stages.append({
                "stage": stage["stage"],
                "description": stage["description"],
                "objectives": filtered_objectives
            })
            
    # Include any remaining target capabilities that were not mapped explicitly in target stages
    mapped_objectives = {obj for stage in filtered_stages for obj in stage["objectives"]}
    unmapped_objectives = [obj for obj in target_capabilities if obj not in mapped_objectives]
    
    if unmapped_objectives:
        filtered_stages.append({
            "stage": "other_essentials",
            "description": "Additional required items.",
            "objectives": unmapped_objectives
        })
        
    return {
        "goal": plan_template["goal"],
        "plan": filtered_stages
    }
