"""
Recommendation Intelligence Engine

Replaces graph-edge driven recommendations with semantic candidate generation.
"""
from typing import List

def generate_semantic_recommendations(missing_critical: list, missing_important: list, all_catalog_knowledge: dict) -> list:
    """
    Given the missing semantic traits/categories, scans the catalog knowledge
    and recommends the top products that fulfill those needs.
    Returns a list of product_ids.
    """
    recommendations = []
    
    # Priority needs
    needs = missing_critical + missing_important
    
    if not needs:
        return []
        
    candidate_scores = {}
    
    for product_id, knowledge in all_catalog_knowledge.items():
        score = 0
        cats = set(knowledge.get("human_categories", []))
        traits = set(knowledge.get("traits", []))
        attributes = cats.union(traits)
        
        # Check if product fulfills any need
        for need in needs:
            if need in attributes:
                if need in missing_critical:
                    score += 50
                else:
                    score += 20
                    
        if score > 0:
            # Boost for health/portability/etc if applicable (generic utility boost)
            if knowledge.get("healthiness") == "high": score += 5
            if knowledge.get("portability") == "high": score += 5
            if knowledge.get("preparation_effort") == "none": score += 10
            candidate_scores[product_id] = score
            
    # Sort by score descending
    sorted_candidates = sorted(candidate_scores.items(), key=lambda x: x[1], reverse=True)
    
    # Take top 5 unique recommendations
    for product_id, score in sorted_candidates:
        if len(recommendations) >= 5:
            break
        recommendations.append(product_id)
        
    return recommendations
