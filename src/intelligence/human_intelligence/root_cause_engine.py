"""
Root Cause Failure Analysis Engine

Analyzes a failed simulation and returns actionable repair instructions.
"""

from typing import Dict, Any, List

def analyze_root_cause(
    mission_id: str,
    simulation_result: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Translates simulation failures into repair actions for the planner.
    Returns:
    {
        "failure_reason": str,
        "failure_capabilities": list,
        "repair_actions": list
    }
    """
    reason = []
    actions = []
    fail_caps = simulation_result.get("missing_mandatory", [])
    contradictions = simulation_result.get("contradictions_found", [])

    if contradictions:
        reason.append(f"Mission contains contradictions: {'; '.join(contradictions)}")
        # Repair action for contradiction: drop offensive capabilities or products
        actions.append("Drop products with offending traits.")

    if fail_caps:
        reason.append(f"Missing critical capabilities: {', '.join(fail_caps)}")
        for cap in fail_caps:
            actions.append(f"Force add capabilities to resolution queue: {cap}")

    final_reason = " | ".join(reason) if reason else "Unknown failure"
    
    return {
        "failure_reason": final_reason,
        "failure_capabilities": fail_caps,
        "repair_actions": actions
    }
