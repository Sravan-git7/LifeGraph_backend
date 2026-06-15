import json

def get_utility_score(mission, title, traits):
    t = title.lower()
    score = 50
    reasons = []

    # Immediate usability & Consumption convenience
    if any(x in t for x in ["chips", "popz", "biscuit", "water", "juice", "drink", "chocolate", "bars", "rusk", "energy bars"]):
        if not any(x in t for x in ["syrup", "mix", "powder", "leaf", "jar"]):
            score += 20
            reasons.append("High immediate usability (+20)")

    if any(x in t for x in ["syrup", "mix", "powder", "papad", "flour", "oil", "rice", "masala", "dal", "atta", "maida", "seed", "tea jar"]):
        score -= 20
        reasons.append("Requires preparation/mixing (-20)")

    # Preparation effort
    if any(x in t for x in ["papad", "cake mix", "baking powder", "flour", "rice", "dal", "oil", "ghee", "masala"]):
        score -= 20
        reasons.append("Heavy preparation effort (-20)")

    # Mission usefulness
    if mission == "train_journey_essentials":
        if any(x in t for x in ["syrup", "drink, 300 g", "mix", "powder"]):
            score -= 30
            reasons.append("Low mission usefulness (requires milk/mixing) (-30)")
    elif mission == "birthday_party":
        if "papad" in t:
            score -= 30
            reasons.append("Mismatch for birthday party food (-30)")
    elif mission == "house_party":
        if "milk bikis" in t:
            score -= 20
            reasons.append("Kids biscuit, poor fit for general house party (-20)")
        if "papad" in t:
            score -= 10
            reasons.append("Requires frying during party (-10)")
            
    # Storage/Serving
    if "bulk_item" in traits:
        score -= 10
        reasons.append("Bulk item, difficult to store/serve (-10)")

    if "snack" in traits or "party_food" in traits:
        if "requires_cooking" not in traits:
            score += 10
            reasons.append("Easy serving suitability (+10)")

    return max(0, min(100, score)), reasons

def run():
    with open('intent_simulation_output.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    results = data['results']
    
    utility_results = {}
    for mission, items in results.items():
        utility_results[mission] = []
        for item in items:
            title = item['title']
            old_score = item['old_score']
            intent_score = item['new_score']
            traits = item['traits']
            
            # We only evaluate utility for items that passed intent filtering (score >= 60)
            # But the instructions say "For every retained product after intent filtering"
            # We'll calculate it for all just to be safe, but focus reports on retained
            is_retained = intent_score >= 60
            
            utility_score, reasons = get_utility_score(mission, title, traits)
            
            final_score = old_score + intent_score + utility_score
            
            utility_results[mission].append({
                "title": title,
                "traits": traits,
                "graph_score": old_score,
                "intent_score": intent_score,
                "utility_score": utility_score,
                "utility_reasons": reasons,
                "final_score": final_score,
                "is_retained_intent": is_retained
            })

    with open('utility_simulation_output.json', 'w', encoding='utf-8') as f:
        json.dump(utility_results, f, indent=2)

if __name__ == '__main__':
    run()
