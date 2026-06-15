"""
Mission Semantics Engine

Defines the core semantic reality of missions, regardless of what the graph says.
These are deep intent profiles that dictate what a mission intrinsically requires.
"""

MISSION_SEMANTICS = {
    "birthday_party": {
        "must_have": ["cake", "snack", "beverage", "dessert", "party_food"],
        "important": ["candle", "decoration", "disposable_tableware", "savory_snack", "sweet_snack"],
        "nice_to_have": ["return_gift", "ice_cream", "chocolate", "party_hat"],
        "avoid": ["raw", "requires_cooking", "healthy_snack", "cooking_ingredient"],
        "hard_negative": ["detox", "cooking_oil", "dog_food", "camphor", "raw_meat", "fish"]
    },
    "house_party": {
        "must_have": ["snack", "beverage", "party_food", "savory_snack"],
        "important": ["disposable_tableware", "sweet_snack", "ice", "dip"],
        "nice_to_have": ["dessert", "music_accessory", "finger_food"],
        "avoid": ["raw", "requires_cooking", "breakfast", "cooking_ingredient"],
        "hard_negative": ["detox", "cooking_oil", "dog_food", "camphor", "raw_meat", "fish", "milk_bikis", "children_snack"]
    },
    "train_journey_essentials": {
        "must_have": ["hydration", "ready_to_eat", "portable", "travel_food"],
        "important": ["portable_snack", "wet_wipes", "sanitizer", "disposable_bag"],
        "nice_to_have": ["mints", "gum", "biscuit", "newspaper", "magazine"],
        "avoid": ["requires_cooking", "perishable", "refrigerated", "glass_container", "heavy"],
        "hard_negative": ["raw_meat", "fish", "flammable", "cooking_oil", "cooking_ingredient"]
    },
    "weight_loss_journey": {
        "must_have": ["healthy", "low_calorie", "high_protein", "fiber_source", "weight_loss_fit"],
        "important": ["fresh_produce", "lean_protein", "green_tea", "oats"],
        "nice_to_have": ["protein_bar", "sugar_substitute", "detox_tea"],
        "avoid": ["high_sugar", "high_fat", "fried", "junk_food", "dessert"],
        "hard_negative": ["sugary_children_snack", "milk_bikis", "chocolate_syrup", "heavy_dessert"]
    },
    "healthy_lifestyle_start": {
        "must_have": ["healthy", "nutritious", "fresh_produce", "whole_grain"],
        "important": ["lean_protein", "healthy_fat", "green_tea", "multivitamin"],
        "nice_to_have": ["probiotic", "superfood", "nuts", "seeds"],
        "avoid": ["high_sugar", "processed_food", "junk_food"],
        "hard_negative": ["sugary_children_snack", "milk_bikis", "chocolate_syrup"]
    },
    "weekly_grocery_shopping": {
        "must_have": ["fresh_produce", "dairy", "bakery", "staple", "cooking_ingredient"],
        "important": ["snack", "beverage", "cleaning_supply", "personal_care"],
        "nice_to_have": ["dessert", "ready_to_eat", "frozen_food"],
        "avoid": ["bulk_item", "party_decoration", "travel_accessory"],
        "hard_negative": ["dog_food"] # Assuming user doesn't have a dog unless explicitly added
    },
    "monthly_grocery_refill": {
        "must_have": ["bulk_item", "staple", "cooking_oil", "grain", "cleaning_supply", "personal_care"],
        "important": ["frozen_food", "canned_good", "spice", "condiment"],
        "nice_to_have": ["snack", "beverage", "premium_ingredient"],
        "avoid": ["highly_perishable", "travel_accessory"],
        "hard_negative": ["dog_food"]
    },
    "chicken_biryani": {
        "must_have": ["chicken", "basmati_rice", "biryani_masala", "cooking_oil", "ghee"],
        "important": ["onion", "tomato", "ginger_garlic_paste", "yogurt", "mint", "coriander"],
        "nice_to_have": ["saffron", "cashew", "raisin", "rose_water", "kewra_water"],
        "avoid": ["ready_to_eat", "dessert", "snack"],
        "hard_negative": ["detox", "camphor", "dog_food", "cleaning_supply"]
    },
    "movie_night": {
        "must_have": ["popcorn", "beverage", "snack"],
        "important": ["sweet_snack", "savory_snack", "chocolate"],
        "nice_to_have": ["pizza", "ice_cream", "dip"],
        "avoid": ["requires_cooking", "raw", "healthy_snack"],
        "hard_negative": ["detox", "cooking_oil", "cleaning_supply"]
    },
    "new_semester_setup": {
        "must_have": ["stationery", "notebook", "pen", "backpack", "organizer"],
        "important": ["laptop_accessory", "water_bottle", "lunch_box"],
        "nice_to_have": ["desk_lamp", "planner", "sticky_note"],
        "avoid": ["perishable", "heavy_grocery"],
        "hard_negative": ["raw_meat", "detox", "party_decoration"]
    },
    "hostel_essentials_refill": {
        "must_have": ["ready_to_eat", "instant_noodle", "biscuit", "beverage", "personal_care", "laundry_detergent"],
        "important": ["snack", "coffee", "tea", "milk_powder", "sugar"],
        "nice_to_have": ["chocolate", "chips", "cup_soup"],
        "avoid": ["raw", "requires_cooking", "heavy_grocery", "perishable"],
        "hard_negative": ["raw_meat", "cooking_oil", "fresh_vegetable"]
    },
    "housewarming": {
        "must_have": ["gift", "flower", "sweet", "dessert"],
        "important": ["beverage", "snack", "greeting_card"],
        "nice_to_have": ["home_decor", "plant", "scented_candle"],
        "avoid": ["raw", "everyday_grocery"],
        "hard_negative": ["detox", "raw_meat", "cleaning_supply"]
    }
}
