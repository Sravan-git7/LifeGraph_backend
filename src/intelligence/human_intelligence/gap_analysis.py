"""
Capability Gap Analysis Engine

Generates missing item upsells and recommendations purely from the missing capabilities
identified by the Readiness Engine, rather than graph similarity.
"""

from typing import List, Dict, Any

from intelligence.human_intelligence.capability_resolver import resolve_capability

def generate_recommendations_from_gaps(
    mission_id: str,
    missing_capabilities: List[Dict[str, str]],
    all_products: dict,
    audience: List[str]
) -> List[Dict[str, Any]]:
    """
    Takes the missing capabilities, runs them through the resolver (with a looser constraint if needed),
    and returns recommendations.
    """
    recommendations = []
    
    for missing in missing_capabilities:
        cap = missing["capability"]
        tier = missing["tier"]
        
        # Try to resolve it (maybe it failed originally due to strict contradictions or lack of exact match,
        # but we can try to find the "next best thing" or maybe it just wasn't processed).
        # We use the standard resolver for now. If it returns candidates, we suggest them.
        res = resolve_capability(mission_id, cap, all_products, audience)
        
        candidates = []
        if res["primary_candidate"]:
            candidates.append(res["primary_candidate"])
        candidates.extend(res.get("alternative_candidates", []))
        
        for cand in candidates:
            # We add a recommendation reason specific to gap filling
            cand["recommendation_reason"] = f"Fills missing {tier} capability: {cap}. {cand['preference_reason']}"
            cand["target_capability"] = cap
            recommendations.append(cand)
            
    return recommendations
