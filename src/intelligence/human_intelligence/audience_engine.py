"""
Audience Engine

Adapts capabilities to different audiences (adults, children, families, fitness users, corporate users).
"""

from typing import Dict, List, Any

def adapt_capabilities_for_audience(
    mission_id: str, 
    capabilities: Dict[str, List[str]], 
    audience: List[str]
) -> Dict[str, List[str]]:
    """
    Modifies the required/important/optional capabilities based on the audience.
    """
    adapted = {
        "critical": list(capabilities.get("critical", [])),
        "important": list(capabilities.get("important", [])),
        "optional": list(capabilities.get("optional", []))
    }
    
    # Audience specific adaptations
    if "children" in audience:
        if "healthy_snack" in adapted["optional"]:
            adapted["optional"].remove("healthy_snack")
            adapted["important"].append("healthy_snack")
            
        # Children usually want sweet snacks
        if "sweet_snack" not in adapted["important"] and "sweet_snack" not in adapted["critical"]:
            adapted["optional"].append("sweet_snack")

    if "fitness_enthusiasts" in audience or "adults" in audience and mission_id == "weight_loss_journey":
        if "protein_source" not in adapted["critical"]:
            adapted["important"].append("protein_source")
        if "hydration" not in adapted["critical"]:
            adapted["important"].append("hydration")

    if "corporate" in audience:
        if "party_beverage" in adapted["critical"]:
            adapted["important"].append("premium_beverage")
        if "snack" in adapted["important"]:
            adapted["important"].append("premium_snack")

    # Remove duplicates
    for tier in ["critical", "important", "optional"]:
        adapted[tier] = list(dict.fromkeys(adapted[tier]))
        
    return adapted
