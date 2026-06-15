"""
Mission Explanation Engine

Formats the final human-readable reasoning for why a product was selected
for a specific capability to fulfill a mission goal.
"""

from typing import Dict, Any, List

def generate_product_explanation(
    mission_id: str,
    capability: str,
    primary_candidate: Dict[str, Any],
    alternative_candidates: List[Dict[str, Any]]
) -> str:
    """
    Generates a structured string explaining the selection.
    """
    if not primary_candidate:
        return f"Failed to resolve capability: {capability}"
        
    pref_reason = primary_candidate.get("preference_reason", "general relevance")
    
    explanation = f"Fulfills capability: {capability}. "
    explanation += f"Why selected: {pref_reason}. "
    
    if alternative_candidates:
        alt_titles = [alt["title"] for alt in alternative_candidates]
        explanation += f"Preferred over alternatives ({', '.join(alt_titles)}) due to higher human relevance and mission coherence."
    else:
        explanation += "Selected as the best unique match for this capability."
        
    return explanation
