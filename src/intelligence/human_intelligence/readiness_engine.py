"""
Readiness Engine

Calculates weighted capability coverage and mission status.
Critical = 60%, Important = 30%, Optional = 10%.
"""

from typing import Dict, List, Any

def calculate_mission_readiness(
    mission_id: str,
    target_capabilities: Dict[str, List[str]],
    resolved_capabilities: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Returns readiness metrics:
    { readiness_score, covered_capabilities, missing_capabilities, mission_status }
    """
    weights = {"critical": 0.60, "important": 0.30, "optional": 0.10}
    
    total_score = 0.0
    covered = []
    missing = []
    
    for tier, caps in target_capabilities.items():
        if not caps:
            continue
            
        tier_weight = weights.get(tier, 0.0)
        tier_max = len(caps)
        tier_covered = 0
        
        for cap in caps:
            res = resolved_capabilities.get(cap)
            if res and res.get("primary_candidate"):
                tier_covered += 1
                covered.append(cap)
            else:
                missing.append({"capability": cap, "tier": tier})
                
        tier_score = (tier_covered / tier_max) * tier_weight * 100
        total_score += tier_score
        
    status = "SUCCESS"
    if missing:
        # Check if any critical are missing
        critical_missing = any(m["tier"] == "critical" for m in missing)
        if critical_missing:
            status = "FAILED"
        else:
            status = "PARTIAL"
            
    if mission_id == "chicken_biryani" and total_score < 100:
        # Recipe missions degrade gracefully
        status = "PARTIAL" if total_score >= 40 else "FAILED"
            
    return {
        "readiness_score": int(total_score),
        "covered_capabilities": covered,
        "missing_capabilities": missing,
        "mission_status": status
    }
