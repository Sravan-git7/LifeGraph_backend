"""
Outcome-Based Simulation Engine

Checks absolute mandatory milestones per mission.
Uses capability names that exactly match goal_engine.py.
"""

from typing import Dict, Any, List


def simulate_mission_outcome(
    mission_id: str,
    resolved_capabilities: Dict[str, Any],
    recovered_capabilities: Dict[str, Any],
    cart_products: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Returns:
      { "status": "SUCCESS"|"FAILED", "missing_mandatory": list,
        "contradictions_found": list, "simulation_trace": list }
    """
    all_resolved = set(resolved_capabilities.keys()) | set(recovered_capabilities.keys())

    missing_mandatory  = []
    contradictions_found = []
    trace = []

    # ── Per-mission mandatory milestones ─────────────────────────────
    if mission_id == "weight_loss_journey":
        # Must have real protein + real fiber + hydration
        mandatory = ["protein_source", "fiber_source", "hydration"]

    elif mission_id == "birthday_party":
        # cake is NON-NEGOTIABLE; party_snack and party_beverage also required
        mandatory = ["cake", "party_snack", "party_beverage"]

    elif mission_id == "train_journey_essentials":
        mandatory = ["hydration", "portable_snack", "ready_to_eat_food"]
        # Hard contraband check — items that cannot go on a train
        forbidden_traits = {"raw_meat", "requires_cooking", "cooking_ingredient",
                            "flammable", "fish", "seafood", "mutton"}
        for prod in cart_products:
            all_tags = set(prod.get("knowledge", {}).get("human_categories", [])) | \
                       set(prod.get("knowledge", {}).get("traits", []))
            bad = forbidden_traits & all_tags
            if bad:
                contradictions_found.append(
                    f"'{prod['title']}' has forbidden trait(s) {bad} — rejected for train journey."
                )

    elif mission_id in ("chicken_biryani", "paneer_butter_masala", "fried_rice"):
        from intelligence.human_intelligence.goal_engine import get_mission_goals
        mandatory = get_mission_goals(mission_id)["capabilities"]["critical"]

    elif mission_id == "monthly_grocery_refill":
        mandatory = ["bulk_staple", "cleaning_supply", "personal_care_product"]

    else:
        from intelligence.human_intelligence.goal_engine import get_mission_goals
        mandatory = get_mission_goals(mission_id)["capabilities"].get("critical", [])

    # ── Check mandatory ───────────────────────────────────────────────
    for req in mandatory:
        if req not in all_resolved:
            missing_mandatory.append(req)

    # ── Status ────────────────────────────────────────────────────────
    if contradictions_found:
        status = "FAILED"
        trace.append(f"Contradictions found: {'; '.join(contradictions_found)}")
    elif missing_mandatory:
        status = "FAILED"
        trace.append(f"Missing mandatory capabilities: {', '.join(missing_mandatory)}.")
    else:
        status = "SUCCESS"
        trace.append("All mandatory milestones met.")

    return {
        "status": status,
        "missing_mandatory": missing_mandatory,
        "contradictions_found": contradictions_found,
        "simulation_trace": trace
    }
