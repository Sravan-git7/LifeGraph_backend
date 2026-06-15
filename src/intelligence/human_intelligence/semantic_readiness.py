"""
Semantic Readiness Engine

Evaluates if the generated cart actually fulfills the semantic must-haves of the mission.
Replaces the graph-edge counting logic.
"""

def evaluate_readiness(mission_semantics: dict, cart_products: list, all_product_knowledge: dict) -> dict:
    """
    Returns the readiness score (0-100) and missing semantic categories.
    """
    if not mission_semantics:
        return {"score": 50, "missing_critical": [], "missing_important": []}
        
    must_haves = set(mission_semantics.get("must_have", []))
    importants = set(mission_semantics.get("important", []))
    
    fulfilled_categories = set()
    
    # Analyze cart
    for product_id in cart_products:
        knowledge = all_product_knowledge.get(product_id, {})
        traits = set(knowledge.get("traits", []))
        cats = set(knowledge.get("human_categories", []))
        fulfilled_categories.update(traits)
        fulfilled_categories.update(cats)
        
    missing_critical = []
    missing_important = []
    
    for mh in must_haves:
        if mh not in fulfilled_categories:
            missing_critical.append(mh)
            
    for imp in importants:
        if imp not in fulfilled_categories:
            missing_important.append(imp)
            
    # Calculate score
    total_critical = len(must_haves)
    total_important = len(importants)
    
    if total_critical == 0 and total_important == 0:
        score = 100
    else:
        # Critical items are worth 75% of the score, important 25%
        crit_weight = 75.0 if total_critical > 0 else 0
        imp_weight = 25.0 if total_important > 0 else 0
        
        crit_score = 0
        if total_critical > 0:
            crit_score = crit_weight * (1.0 - (len(missing_critical) / total_critical))
            
        imp_score = 0
        if total_important > 0:
            imp_score = imp_weight * (1.0 - (len(missing_important) / total_important))
            
        score = crit_score + imp_score
        
    # Apply severe penalty for missing criticals
    if missing_critical:
        # Subtract additional points per missing critical
        score -= (len(missing_critical) * 10)
        
    score = max(0, min(100, int(score)))
    
    return {
        "score": score,
        "missing_critical": missing_critical,
        "missing_important": missing_important,
        "fulfilled": list(fulfilled_categories)
    }
