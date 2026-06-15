"""
Mission Memory Layer

Tracks user selections to personalize future capability resolutions.
"""

from typing import Dict, List, Any

# In-memory store for demonstration. In production, this would be a DB table mapping UserID -> Capability -> ProductID
_MEMORY_STORE: Dict[str, Dict[str, Dict[str, Any]]] = {}

def store_mission_outcome(user_id: str, mission_id: str, resolved_capabilities: Dict[str, Any], outcome: str):
    """
    Store the outcome of a mission to bias future capability resolution.
    outcome: SUCCESS, PARTIAL, FAILED, ABORTED, etc.
    """
    if outcome != "SUCCESS":
        return
        
    if user_id not in _MEMORY_STORE:
        _MEMORY_STORE[user_id] = {}
        
    for cap, data in resolved_capabilities.items():
        primary = data.get("primary_candidate")
        if primary:
            pid = primary["product_id"]
            if cap not in _MEMORY_STORE[user_id]:
                _MEMORY_STORE[user_id][cap] = {}
                
            # Increment successful usage of this product for this capability
            _MEMORY_STORE[user_id][cap][pid] = _MEMORY_STORE[user_id][cap].get(pid, 0) + 1


def get_memory_boost(user_id: str, capability: str, product_id: str) -> int:
    """
    Returns a score boost for a product if the user has successfully used it for this capability before.
    """
    if user_id not in _MEMORY_STORE:
        return 0
        
    cap_memory = _MEMORY_STORE[user_id].get(capability, {})
    usage_count = cap_memory.get(product_id, 0)
    
    # +10 points per previous successful use, capped at +30
    return min(30, usage_count * 10)
