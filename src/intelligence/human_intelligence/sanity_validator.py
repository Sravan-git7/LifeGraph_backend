"""
Sanity Validator

Validates capability balance before finalizing the cart.
Prevents extreme category skewing (e.g. 90% beverages for a monthly grocery).
Also enforces HARD human acceptance rules per mission — these are absolute gates.
"""

from typing import Dict, List, Any, Tuple


def validate_cart_sanity(mission_id: str, resolved_capabilities: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Checks if the resolved capabilities have a sensible distribution.
    Returns (is_sane, reason_for_failure)
    """
    total_resolved = len(resolved_capabilities)
    if total_resolved == 0:
        return True, ""

    resolved_caps = set(resolved_capabilities.keys())
    counts = {"beverage": 0, "staple": 0, "cleaning": 0, "snack": 0, "tea_coffee": 0}

    for cap, result in resolved_capabilities.items():
        if not result.get("primary_candidate"):
            continue
        c = cap.lower()
        if "beverage" in c or "hydration" in c: counts["beverage"] += 1
        if "staple" in c or "grain" in c: counts["staple"] += 1
        if "cleaning" in c or "personal_care" in c: counts["cleaning"] += 1
        if "snack" in c or "dessert" in c: counts["snack"] += 1
        if "tea" in c or "coffee" in c: counts["tea_coffee"] += 1

    # ── BIRTHDAY PARTY: HARD mandatory checks ──────────────────────────────
    if mission_id == "birthday_party":
        # Cake is absolutely non-negotiable
        if "cake" not in resolved_caps:
            return False, "HARD FAIL: Birthday party must have CAKE — no food colouring, decoration, or essence qualifies"
        # Party beverage (juice, soft drink, coconut water) is mandatory
        if "party_beverage" not in resolved_caps:
            return False, "HARD FAIL: Birthday party must have a real BEVERAGE (juice, soft drink, soda) — tea powder or coffee do not qualify"
        # Snack is expected
        if "party_snack" not in resolved_caps:
            return False, "HARD FAIL: Birthday party requires at minimum a SNACK"

    # ── TRAIN JOURNEY: HARD mandatory checks ───────────────────────────────
    if mission_id == "train_journey_essentials":
        if "hydration" not in resolved_caps:
            return False, "HARD FAIL: Train journey must include HYDRATION (water, coconut water, juice)"
        if "portable_snack" not in resolved_caps and "ready_to_eat_food" not in resolved_caps:
            return False, "HARD FAIL: Train journey must include portable/ready-to-eat food"

    # ── WEIGHT LOSS: HARD mandatory checks ─────────────────────────────────
    if mission_id == "weight_loss_journey":
        if "protein_source" not in resolved_caps:
            return False, "HARD FAIL: Weight loss plan must have a real PROTEIN SOURCE"
        if "fiber_source" not in resolved_caps:
            return False, "HARD FAIL: Weight loss plan must have a FIBER SOURCE (oats, vegetables, fruit)"

    # ── CHICKEN BIRYANI: HARD mandatory checks ──────────────────────────────
    if mission_id == "chicken_biryani":
        if "chicken" not in resolved_caps:
            return False, "HARD FAIL: Chicken Biryani must contain real CHICKEN — flavouring, noodles, and seasoning do not substitute"
        if "basmati_rice" not in resolved_caps:
            return False, "HARD FAIL: Chicken Biryani must contain RICE"

    # ── Monthly Grocery Skew ────────────────────────────────────────────────
    if mission_id == "monthly_grocery_refill":
        beverage_pct = counts["beverage"] / total_resolved
        if beverage_pct > 0.4:
            return False, f"Monthly grocery heavily skewed towards beverages ({int(beverage_pct*100)}%)"
        if counts["tea_coffee"] > 2 and counts["staple"] == 0:
            return False, "Monthly grocery dominated by tea/coffee with no staples"

    # ── Train Journey Skew ──────────────────────────────────────────────────
    if mission_id == "train_journey_essentials":
        snack_pct = counts["snack"] / total_resolved
        if snack_pct == 1.0 and total_resolved > 3:
            return False, "Train journey only contains snacks, missing hydration/essentials"

    # ── Weight Loss Skew ────────────────────────────────────────────────────
    if mission_id == "weight_loss_journey":
        tea_pct = counts["tea_coffee"] / total_resolved
        if tea_pct > 0.6:
            return False, "Weight loss cart dominated by teas"

    return True, "Sane capability distribution"


def get_missing_mandatory_capabilities(mission_id: str, resolved_caps: set) -> List[str]:
    """Returns list of missing mandatory capabilities for a mission — for evidence reporting."""
    MANDATORY_MAP = {
        "birthday_party":         ["cake", "party_snack", "party_beverage"],
        "train_journey_essentials": ["hydration", "portable_snack"],
        "weight_loss_journey":    ["protein_source", "fiber_source", "hydration"],
        "chicken_biryani":        ["chicken", "basmati_rice", "biryani_masala", "cooking_oil"],
        "house_party":            ["party_snack", "party_beverage"],
    }
    mandatory = MANDATORY_MAP.get(mission_id, [])
    return [m for m in mandatory if m not in resolved_caps]
