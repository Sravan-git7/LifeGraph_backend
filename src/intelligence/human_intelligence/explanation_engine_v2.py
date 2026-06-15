"""
Explanation Engine V2

Generates rich, human-readable explanations for every selected product.
Returns all five required fields:
  - capability_fulfilled
  - goal_supported
  - why_selected
  - alternatives_considered
  - reason_preferred
"""

from typing import Dict, Any, List

# Human-readable descriptions for each capability
_CAPABILITY_DESCRIPTIONS: Dict[str, str] = {
    "protein_source":        "provides protein for muscle repair and satiety",
    "fiber_source":          "provides dietary fiber for digestion and fullness",
    "low_calorie_food":      "is low calorie to support fat loss",
    "lean_protein":          "is a lean protein source with minimal fat",
    "healthy_snack":         "is a healthy snack for between meals",
    "healthy_fat":           "provides healthy fats for sustained energy",
    "green_tea":             "provides antioxidants and metabolism support",
    "oats":                  "provides fiber-rich complex carbohydrates for breakfast",
    "fresh_produce":         "provides vitamins and minerals from fresh vegetables/fruits",
    "protein_bar":           "provides portable, convenient protein",
    "nuts_and_seeds":        "provides healthy fats, fiber, and micronutrients",
    "hydration":             "provides essential hydration",
    "cake":                  "is the centerpiece celebration item",
    "dessert":               "satisfies the sweet course requirement",
    "party_snack":           "provides savory snacking for guests",
    "party_beverage":        "provides drinks for guests",
    "savory_snack":          "satisfies savory snacking requirements",
    "sweet_snack":           "satisfies the sweet snack requirement",
    "decoration":            "provides party decorations",
    "candle":                "is required for the birthday cake celebration",
    "disposable_tableware":  "provides disposable plates/cups for easy cleanup",
    "portable_snack":        "is portable and easy to eat on the go",
    "ready_to_eat_food":     "requires no cooking and is ready to eat immediately",
    "portable_food":         "is packaged and portable for travel",
    "wet_wipes":             "provides hygiene on the go without water",
    "sanitizer":             "provides hand hygiene during travel",
    "biscuit":               "provides a convenient packaged snack",
    "bulk_staple":           "is a bulk staple for household stock",
    "cooking_oil":           "is the essential cooking medium",
    "grain_or_flour":        "provides grain staples for daily cooking",
    "cleaning_supply":       "maintains household hygiene",
    "personal_care_product": "provides personal care essentials",
    "spice":                 "provides essential spices and flavoring",
    "condiment":             "provides flavor base for cooking",
    "chicken":               "is the primary protein ingredient for biryani",
    "basmati_rice":          "is the essential long-grain rice for authentic biryani",
    "biryani_masala":        "provides the authentic spice blend for biryani",
    "ghee":                  "adds richness and authentic flavor to biryani",
    "onion":                 "forms the flavor base and provides texture",
    "tomato":                "adds acidity and body to the gravy",
    "ginger_garlic_paste":   "provides the essential aromatic base",
    "yogurt":                "tenderizes the chicken and adds creaminess",
    "mint":                  "provides fresh flavor and aroma",
    "coriander":             "provides fresh herb garnish",
    "saffron":               "provides authentic color and premium aroma",
    "cashew":                "provides richness and texture as garnish",
}

# Goal descriptions
_GOAL_DESCRIPTIONS: Dict[str, str] = {
    "fat_loss":              "fat loss",
    "calorie_control":       "calorie control",
    "protein_intake":        "protein intake",
    "satiety":               "satiety",
    "hydration":             "hydration",
    "celebration":           "celebration",
    "guest_satisfaction":    "guest satisfaction",
    "festive_atmosphere":    "festive atmosphere",
    "portable_nutrition":    "portable nutrition",
    "convenience":           "travel convenience",
    "cooking_recipe":        "authentic recipe completion",
    "flavorful_meal":        "flavorful meal",
    "general_fulfillment":   "mission fulfillment",
}


def _build_why_selected(capability: str, candidate: Dict[str, Any]) -> str:
    """Constructs a human-readable explanation from the preference reason."""
    pref_reason = candidate.get("preference_reason", "")
    cap_desc = _CAPABILITY_DESCRIPTIONS.get(capability, f"fulfills {capability}")

    # Extract the matched tag from the reason string
    matched_tag = ""
    if "via '" in pref_reason:
        try:
            matched_tag = pref_reason.split("via '")[1].split("'")[0]
        except Exception:
            matched_tag = ""

    # Build primary explanation
    title = candidate.get("title", "Product")[:40]
    score = candidate.get("preference_score", 0)

    parts = [f"Selected to {cap_desc}"]
    if matched_tag:
        parts.append(f"identified via '{matched_tag}' tag")
    if score >= 80:
        parts.append("strong primary match")
    elif score >= 60:
        parts.append("qualified match")

    return ". ".join(parts) + "."


def _build_reason_preferred(primary: Dict[str, Any], alternative: Dict[str, Any]) -> str:
    """Explains why primary was chosen over the alternative."""
    pri_score = primary.get("preference_score", 0)
    alt_score = alternative.get("preference_score", 0)
    score_diff = pri_score - alt_score

    pri_reason = primary.get("preference_reason", "")
    alt_title  = alternative.get("title", "alternative")[:35]

    if score_diff >= 20:
        return (f"Significantly higher relevance score ({pri_score} vs {alt_score}). "
                f"'{alt_title}' is a weaker match for this capability.")
    elif score_diff > 0:
        return (f"Slightly higher relevance ({pri_score} vs {alt_score}). "
                f"'{alt_title}' is a secondary option.")
    elif score_diff == 0:
        return f"Equal score; selected first alphabetically over '{alt_title}'."
    else:
        return f"'{alt_title}' considered but {pri_reason.split(',')[0]} drove selection."


def generate_explanation_v2(
    mission_id: str,
    capability: str,
    goal: str,
    primary_candidate: Dict[str, Any],
    alternative_candidates: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Returns a rich explanation dictionary with all 5 required fields:
      - capability_fulfilled
      - goal_supported
      - why_selected
      - alternatives_considered  (list of alternative titles)
      - reason_preferred
    """
    goal_desc = _GOAL_DESCRIPTIONS.get(goal, goal.replace("_", " "))
    why_selected = _build_why_selected(capability, primary_candidate)

    # Build alternatives list
    alt_titles = [a.get("title", "unknown")[:50] for a in alternative_candidates[:3]]
    alternatives_considered = alt_titles if alt_titles else ["None"]

    # Build reason_preferred
    if alternative_candidates:
        reason_preferred = _build_reason_preferred(
            primary_candidate, alternative_candidates[0]
        )
    else:
        reason_preferred = "No alternatives found for this capability in the catalog."

    return {
        "capability_fulfilled":    capability,
        "goal_supported":          goal_desc,
        "why_selected":            why_selected,
        "alternatives_considered": alternatives_considered,
        "reason_preferred":        reason_preferred,
    }
