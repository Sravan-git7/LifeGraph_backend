"""
Capability Resolver Engine

Resolves a semantic capability to concrete product candidates.
Returns:
  - primary_candidate
  - alternative_candidates (top 4)
  - rejected_candidates (top 5 with rejection reason — for capability_audit)
"""

from typing import Dict, Any, List

from intelligence.human_intelligence.contradiction_engine import detect_contradiction
from intelligence.human_intelligence.human_relevance import evaluate_human_preference
from intelligence.human_intelligence.product_knowledge import infer_product_knowledge


def resolve_capability(
    mission_id: str,
    capability: str,
    all_products: dict,
    audience: List[str],
    planning_mode: str = "standard"
) -> Dict[str, Any]:
    """
    Returns {
        "capability": str,
        "primary_candidate": dict | None,
        "alternative_candidates": list[dict],   # top 4 after primary
        "rejected_candidates": list[dict],       # top 5 zero-scorers with reasons
    }
    """

    candidates = []
    rejected   = []   # products that scored 0 or were contradicted

    for pid, prod_info in all_products.items():
        title = prod_info.get("title", "")
        knowledge = infer_product_knowledge(pid, title)

        # 1. Contradiction check
        is_contradiction, contra_reason = detect_contradiction(mission_id, capability, knowledge)
        if is_contradiction:
            rejected.append({
                "product_id":      pid,
                "title":           title,
                "rejection_reason": f"CONTRADICTION: {contra_reason}",
                "preference_score": 0,
            })
            continue

        # 2. Human preference scoring
        price = float(prod_info.get("price", 0.0))
        pref  = evaluate_human_preference(mission_id, capability, knowledge, audience, price, planning_mode)
        score = pref["preference_score"]
        reason = pref["preference_reason"]

        if score > 0:
            candidates.append({
                "product_id":       pid,
                "title":            title,
                "prod_info":        prod_info,
                "knowledge":        knowledge,
                "preference_score": score,
                "preference_reason": reason,
            })
        else:
            rejected.append({
                "product_id":       pid,
                "title":            title,
                "rejection_reason": reason,
                "preference_score": 0,
            })

    # Sort candidates by score desc
    candidates.sort(key=lambda x: x["preference_score"], reverse=True)

    # Keep only top 5 most-informative rejections (non-trivial reasons)
    # Sort rejections so near-misses (those with real product_class) come first
    rejected_nontrivial = [r for r in rejected
                           if "CONTRADICTION" in r["rejection_reason"]
                           or "GOLD" in r["rejection_reason"]
                           or "Does not satisfy" in r["rejection_reason"]]
    top_rejected = rejected_nontrivial[:5]

    if not candidates:
        return {
            "capability":           capability,
            "primary_candidate":    None,
            "alternative_candidates": [],
            "rejected_candidates":  top_rejected,
        }

    return {
        "capability":             capability,
        "primary_candidate":      candidates[0],
        "alternative_candidates": candidates[1:15],   # return up to 14 alternatives for bundle resolution
        "rejected_candidates":    top_rejected,
    }
