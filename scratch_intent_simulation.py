import json
import os
import sys

def infer_traits(title):
    t = title.lower()
    traits = set()
    
    # portable
    if any(w in t for w in ["chips", "snack", "bar", "biscuit", "water", "juice", "drink"]):
        if "jar" not in t and "1kg" not in t and "1 kg" not in t and "1l" not in t and "1 l" not in t:
            traits.add("portable")
            
    # perishable
    if any(w in t for w in ["milk", "fish", "meat", "curd", "paneer", "cheese"]):
        traits.add("perishable")
        
    # requires_cooking
    if any(w in t for w in ["papad", "cake mix", "flour", "maida", "rice", "dal", "oil", "ghee", "masala"]):
        traits.add("requires_cooking")
        
    # dessert
    if any(w in t for w in ["chocolate", "cake", "syrup", "rabdi", "sweet"]):
        traits.add("dessert")
        
    # healthy
    if any(w in t for w in ["oats", "chia", "green tea", "honey", "millet", "olive oil", "sunflower seeds", "almonds", "detox"]):
        traits.add("healthy")
        
    # party_food
    if any(w in t for w in ["chips", "chocolate", "cake mix", "syrup", "rabdi", "drink", "biscuit", "nankatai"]):
        traits.add("party_food")
        
    # travel_food
    if any(w in t for w in ["chips", "bar", "biscuit", "water", "juice", "drink"]):
        if "jar" not in t and "1kg" not in t and "1 l" not in t and "1l" not in t:
            traits.add("travel_food")
            
    # raw
    if any(w in t for w in ["fish", "meat", "raw chia"]):
        traits.add("raw")
        
    # bulk_item
    if any(w in t for w in ["1kg", "1 kg", "1l", "1 ltr", "2.27 kg", "1 l"]):
        traits.add("bulk_item")
        
    # beverage
    if any(w in t for w in ["tea", "coffee", "juice", "water", "drink", "milk"]):
        traits.add("beverage")
        
    # snack
    if any(w in t for w in ["chips", "biscuit", "popz", "bar", "rusk", "cashew", "nuts"]):
        traits.add("snack")
        
    # cooking_ingredient
    if any(w in t for w in ["oil", "ghee", "salt", "masala", "rice", "dal", "flour", "maida", "baking powder", "saffron"]):
        traits.add("cooking_ingredient")
        
    # Flammable / Refrigerated specific checks based on user prompt
    if "camphor" in t:
        traits.add("flammable")
        
    return list(traits)

def run():
    with open('simulation_results.json', 'r') as f:
        old_results = json.load(f)
        
    # Product trait catalog
    product_catalog = {}
    for mission, products in old_results.items():
        for p in products:
            if p['title'] not in product_catalog:
                product_catalog[p['title']] = infer_traits(p['title'])

    # Mission Intent Profiles
    intent_profiles = {
        "monthly_grocery_refill": {
            "required": ["bulk_item", "cooking_ingredient"],
            "preferred": ["healthy", "snack", "beverage"],
            "forbidden": ["travel_food", "party_food"]
        },
        "weekly_grocery_shopping": {
            "required": ["perishable", "cooking_ingredient"],
            "preferred": ["healthy", "snack", "beverage"],
            "forbidden": ["bulk_item"]
        },
        "weight_loss_journey": {
            "required": ["healthy"],
            "preferred": ["snack", "beverage"],
            "forbidden": ["dessert", "party_food"]
        },
        "healthy_lifestyle_start": {
            "required": ["healthy"],
            "preferred": ["snack", "beverage", "cooking_ingredient"],
            "forbidden": ["dessert", "party_food"]
        },
        "birthday_party": {
            "required": ["party_food", "dessert"],
            "preferred": ["snack", "beverage"],
            "forbidden": ["raw", "healthy", "bulk_item", "cooking_ingredient"]
        },
        "house_party": {
            "required": ["party_food", "snack"],
            "preferred": ["beverage", "dessert"],
            "forbidden": ["raw", "bulk_item", "healthy", "cooking_ingredient"]
        },
        "train_journey_essentials": {
            "required": ["portable", "travel_food"],
            "preferred": ["snack", "beverage"],
            "forbidden": ["raw", "requires_cooking", "flammable", "perishable", "cooking_ingredient"]
        },
        "chicken_biryani": {
            "required": ["cooking_ingredient"],
            "preferred": ["raw"],
            "forbidden": ["travel_food", "dessert", "party_food"]
        }
    }
    
    # Rescore
    new_results = {}
    for mission, products in old_results.items():
        profile = intent_profiles[mission]
        new_results[mission] = []
        for p in products:
            traits = set(product_catalog[p['title']])
            
            old_score = p['score']
            bonus = 0
            penalty = 0
            
            # Bonus
            if any(t in traits for t in profile["required"]):
                bonus += 20
            if any(t in traits for t in profile["preferred"]):
                bonus += 10
                
            # Penalty
            # Multiply penalty by number of forbidden traits hit
            forbidden_hits = [t for t in traits if t in profile["forbidden"]]
            if forbidden_hits:
                penalty += 50 * len(forbidden_hits)
                
            # Special case for Dog Food in weekly shopping to penalize
            if "Dog Food" in p['title'] and mission == "weekly_grocery_shopping":
                penalty += 50
                
            # Recalculate
            new_score = old_score + bonus - penalty
            new_score = max(0, min(100, new_score))
            
            new_results[mission].append({
                "title": p['title'],
                "traits": list(traits),
                "old_score": old_score,
                "bonus": bonus,
                "penalty": penalty,
                "forbidden_hits": forbidden_hits,
                "new_score": new_score
            })

    output_data = {
        "catalog": product_catalog,
        "profiles": intent_profiles,
        "results": new_results
    }
    
    with open('intent_simulation_output.json', 'w') as f:
        json.dump(output_data, f, indent=2)

if __name__ == '__main__':
    run()
